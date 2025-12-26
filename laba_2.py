import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

FILE = "Posts.json"


def load():
    if os.path.exists(FILE):
        with open(FILE, "r", encoding="utf-8") as f:
            return {int(k): v for k, v in json.load(f).items()}
    return {}


def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


Posts = load()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()

        if self.path == "/":
            html = "<h1>Блог</h1><ul>"
            for id, info in Posts.items():
                html += f'<li><a href="/post/{id}">{info[0]}</a></li>'
            html += '</ul><hr><form method="post">Заголовок:<br><input name="t"><br>Текст:<br><textarea name="c"></textarea><br><button>Опубликовать</button></form>'
            self.wfile.write(html.encode())

        elif self.path.startswith("/post/"):
            pid = int(self.path.split("/")[-1])
            if pid in Posts:
                html = f"<h2>{Posts[pid][0]}</h2><p>{Posts[pid][1]}</p><a href='/'>Назад</a>"
                self.wfile.write(html.encode())

    def do_POST(self):
        size = int(self.headers["Content-Length"])
        body = self.rfile.read(size).decode()
        params = urllib.parse.parse_qs(body)

        new_id = max(Posts.keys() or [0]) + 1
        Posts[new_id] = [params["t"][0], params["c"][0]]

        save(Posts)

        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


HTTPServer(("", 8000), Handler).serve_forever()
