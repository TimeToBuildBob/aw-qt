import json, socket, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PyQt6 import QtCore, QtNetwork
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkProxy, QNetworkProxyFactory, QNetworkProxyQuery

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.seen = time.monotonic()
        self.send_response(200); self.end_headers(); self.wfile.write(b"true")
    def log_message(self, *a): pass

app = QtCore.QCoreApplication(sys.argv)
print("Qt", QtCore.qVersion(), "python", sys.version.split()[0], flush=True)

def ms(f, *a):
    t = time.monotonic(); r = f(*a); return f"{(time.monotonic()-t)*1000:8.1f} ms", r

def get(nam, url, limit):
    req = QtNetwork.QNetworkRequest(QtCore.QUrl(url)); req.setTransferTimeout(limit)
    srv.seen = None; loop = QtCore.QEventLoop(); t = time.monotonic()
    r = nam.get(req); r.finished.connect(loop.quit); loop.exec()
    seen = "never" if srv.seen is None else f"{(srv.seen-t)*1000:.1f} ms"
    print(f"  {url.split('/api')[0]:28} limit={limit:5} total={(time.monotonic()-t)*1000:8.1f} ms server_saw_it={seen:10} {r.error().name}: {r.errorString()}", flush=True)

print("HTTPServer() on 127.0.0.1 took", end=" "); d, srv = ms(lambda: ThreadingHTTPServer(("127.0.0.1", 0), H)); print(d)
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_port
print("python getaddrinfo(localhost)", ms(lambda: [a[4][0] for a in socket.getaddrinfo("localhost", port, type=socket.SOCK_STREAM)]))
for i in range(3):
    print("QHostInfo.fromName(localhost)", ms(lambda: [a.toString() for a in QtNetwork.QHostInfo.fromName("localhost").addresses()]), flush=True)
def c(h):
    try: socket.create_connection((h, port), 5).close(); return "ok"
    except OSError as e: return repr(e)
for h in ("127.0.0.1", "::1", "localhost"): print("raw connect", h, ms(c, h), flush=True)
for h in ("localhost", "127.0.0.1"):
    q = QNetworkProxyQuery(QtCore.QUrl(f"http://{h}:{port}/"))
    print("system proxy", h, ms(lambda: [(p.type().name, p.hostName()) for p in QNetworkProxyFactory.systemProxyForQuery(q)]), flush=True)
for label, noproxy in (("default proxy", False), ("NoProxy", True)):
    for limit in (500, 15000):
        for h in ("localhost", "127.0.0.1"):
            print(f"{label}, new manager per 1st request, then reused:")
            nam = QNetworkAccessManager()
            if noproxy: nam.setProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
            for i in range(3): get(nam, f"http://{h}:{port}/api/0/x", limit)
