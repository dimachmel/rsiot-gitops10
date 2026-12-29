"""Сервис rules платформы «СмартДом» (вариант 10): проверка правил по температуре."""
import json
import os
import signal
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "8090"))
VERSION = os.environ.get("APP_VERSION", "dev")
THRESHOLD = float(os.environ.get("ALERT_THRESHOLD_C", "30"))


def evaluate(temp_c, threshold=THRESHOLD):
    """Правило: выше порога включаем охлаждение, иначе ничего не делаем."""
    alert = temp_c > threshold
    return {"temp_c": temp_c, "threshold_c": threshold, "alert": alert,
            "action": "cooling_on" if alert else "none"}


def route(path, query):
    """Возвращает (HTTP-код, тело ответа)."""
    if path == "/health/live":
        return 200, {"status": "alive"}
    if path == "/health/ready":
        return 200, {"status": "ready"}
    if path == "/":
        return 200, {"service": "rules", "release": 2, "version": VERSION,
                     "pod": socket.gethostname()}
    if path == "/api/evaluate":
        try:
            temp = float(parse_qs(query).get("temp_c", [""])[0])
        except ValueError:
            return 400, {"error": "temp_c must be a number"}
        return 200, evaluate(temp)
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    timeout = 5  # зависшее соединение не должно задерживать остановку

    def do_GET(self):
        url = urlparse(self.path)
        code, body = route(url.path, url.query)
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Server(ThreadingHTTPServer):
    daemon_threads = False  # server_close() дожидается начатых запросов


def main():
    server = Server(("0.0.0.0", PORT), Handler)

    def stop(signum, _frame):
        print("stopping: got signal", signum, flush=True)
        threading.Thread(target=server.shutdown).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print(f"start: rules version={VERSION} port={PORT} threshold={THRESHOLD}", flush=True)
    server.serve_forever()
    server.server_close()
    print("stopped", flush=True)


if __name__ == "__main__":
    main()
