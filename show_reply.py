"""pytest plugin: print how each Qt network reply ended."""
import time
from PyQt6.QtNetwork import QNetworkAccessManager
_get = QNetworkAccessManager.get
def get(self, request):
    t0 = time.monotonic()
    reply = _get(self, request)
    url = request.url().toString()
    reply.finished.connect(lambda: print(
        f"REPLY {url} {(time.monotonic()-t0)*1000:.0f} ms {reply.error().name}: {reply.errorString()}", flush=True))
    return reply
QNetworkAccessManager.get = get
