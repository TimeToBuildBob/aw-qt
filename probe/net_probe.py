"""Where does a Qt GET to localhost go on this runner?"""
import os, socket, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6 import QtCore
from PyQt6.QtCore import QT_VERSION_STR
from PyQt6.QtNetwork import (QNetworkAccessManager, QNetworkProxyFactory,
                             QNetworkProxyQuery, QNetworkRequest, QHostInfo)
from PyQt6.QtWidgets import QApplication

app = QApplication([])
print("Qt", QT_VERSION_STR, "platform", app.platformName(), "py", sys.version.split()[0])
hits = []

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        hits.append(self.path); self.send_response(200); self.end_headers(); self.wfile.write(b"true")
    def log_message(self, *a): pass

class H6(ThreadingHTTPServer):
    address_family = socket.AF_INET6

srv4 = ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv4.server_port
threading.Thread(target=srv4.serve_forever, daemon=True).start()
print("getaddrinfo localhost:", sorted({a[4][0] for a in socket.getaddrinfo("localhost", port)}))
hi = QHostInfo.fromName("localhost")
print("QHostInfo localhost:", [a.toString() for a in hi.addresses()])
print("useSystemConfiguration:", QNetworkProxyFactory.usesSystemConfiguration())
q = QNetworkProxyQuery(QtCore.QUrl(f"http://localhost:{port}/"))
print("system proxy for localhost:", [(p.type(), p.hostName(), p.port()) for p in QNetworkProxyFactory.systemProxyForQuery(q)])

nam = QNetworkAccessManager()
def get(url, timeout):
    req = QNetworkRequest(QtCore.QUrl(url))
    if timeout: req.setTransferTimeout(timeout)
    before = len(hits); t0 = time.monotonic(); r = nam.get(req)
    deadline = QtCore.QDeadlineTimer(5000)
    while not r.isFinished() and not deadline.hasExpired():
        app.processEvents(); time.sleep(0.001)
    print(f"GET {url} timeout={timeout}: finished={r.isFinished()} err={r.error().name} "
          f"elapsed={time.monotonic()-t0:.3f}s server_hit={len(hits) > before} body={bytes(r.readAll().data())!r}")

for host in ("localhost", "127.0.0.1"):
    for timeout in (500, 0, 500):
        get(f"http://{host}:{port}/x", timeout)
