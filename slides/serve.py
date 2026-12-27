"""Chạy slide trên localhost và tự tải lại trang khi sửa file.

    python slides/serve.py            # mở http://127.0.0.1:8406
"""

from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # mặc định là 5, trang nhiều ảnh sẽ bị từ chối kết nối
    daemon_threads = True


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self) -> None:
        if self.path.split("?")[0] == "/__version":
            body = str(max(p.stat().st_mtime_ns for p in ROOT.rglob("*") if p.is_file())).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args: object) -> None:
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8406)
    port = parser.parse_args().port
    server = Server(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))
    print(f"Slide: http://127.0.0.1:{port}", flush=True)
    server.serve_forever()
