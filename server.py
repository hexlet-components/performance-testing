"""Учебный магазин. Запуск: python3 server.py."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

CATALOG = {
    "book": {"id": 1, "name": "Атлас"},
    "lamp": {"id": 2, "name": "Лампа"},
}
PAGE = Path(__file__).with_name("catalog.html").read_bytes()


class CatalogHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ("/before/", "/after/"):
            self.reply(200, "text/html; charset=utf-8", PAGE)
            return
        if url.path == "/api/search":
            query = parse_qs(url.query).get("q", [""])[0]
            items = [CATALOG[query]] if query in CATALOG else []
            self.send_json(200, {"items": items})
            return
        for item in CATALOG.values():
            if url.path == f"/api/products/{item['id']}":
                self.send_json(200, item)
                return
        self.send_json(404, {"error": "Страница не найдена"})

    def send_json(self, status, value):
        data = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.reply(status, "application/json; charset=utf-8", data)

    def reply(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 18765), CatalogHandler) as server:
        print("Каталог открыт на http://127.0.0.1:18765/before/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
