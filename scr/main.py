"""Chạy ứng dụng SpamMail LR cục bộ. Không gửi email và không cần Internet."""
import argparse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit
import webbrowser

from model import SpamClassifier

ROOT = Path(__file__).resolve().parent
MODEL = SpamClassifier()


class Handler(BaseHTTPRequestHandler):
    def respond(self, data, mime, status=200):
        if isinstance(data, str):
            data = data.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, data, status=200):
        self.respond(json.dumps(data, ensure_ascii=False, allow_nan=False), "application/json; charset=utf-8", status)

    def do_GET(self):
        path = urlsplit(self.path).path
        static = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
                  "/script.js": ("script.js", "application/javascript"), "/favicon.svg": ("favicon.svg", "image/svg+xml")}
        if path in static:
            filename, mime = static[path]
            self.respond((ROOT / "static" / filename).read_bytes(), mime + "; charset=utf-8")
        elif path == "/api/info":
            self.send_json(MODEL.info())
        else:
            self.send_json({"error": "Không tìm thấy trang."}, 404)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/predict":
            self.send_json({"error": "Không tìm thấy API."}, 404)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 180000:
                raise ValueError("Dữ liệu không hợp lệ hoặc quá dài.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Yêu cầu không hợp lệ.")
            self.send_json(MODEL.analyze(data.get("text"), data.get("threshold", 0.5)))
        except (ValueError, TypeError, UnicodeDecodeError) as e:
            self.send_json({"error": str(e)}, 400)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}"
    print("SpamMail LR dang chay tai " + url, flush=True)
    print("Nhan Ctrl+C de tat.", flush=True)
    if not args.no_browser:
        timer = threading.Timer(0.5, lambda: webbrowser.open(url))
        timer.daemon = True
        timer.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
