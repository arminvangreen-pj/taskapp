#!/usr/bin/env python3
"""
Сервер задач (API).
Маршруты:
  GET  /api/health  — состояние сервера
  GET  /api/tasks   — список задач в JSON
  POST /api/tasks   — добавить задачу
Слушает 127.0.0.1:8000 (за nginx).
"""
import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 8000
DATA_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")


def load_tasks():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_tasks(tasks):
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)


class Handler(BaseHTTPRequestHandler):
    server_version = "TaskAPI/1.0"

    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length <= 0 or length > 1_000_000:
            return b""
        return self.rfile.read(length)

    def do_GET(self):
        path = self.path.split("?")[0].rstrip("/") or "/"

        if path == "/api/health":
            self._send_json(200, {
                "status": "ok",
                "service": "task-api",
                "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "tasks_count": len(load_tasks()),
            })
            return

        if path == "/api/tasks":
            self._send_json(200, {"tasks": load_tasks()})
            return

        self._send_json(404, {"error": "not found", "path": self.path})

    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/") or "/"

        if path != "/api/tasks":
            self._send_json(404, {"error": "not found", "path": self.path})
            return

        raw = self._read_body()
        if not raw:
            self._send_json(400, {"error": "empty body"})
            return

        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "invalid JSON"})
            return

        title = str(data.get("title", "")).strip()
        if not title:
            self._send_json(400, {"error": "field 'title' is required"})
            return

        tasks = load_tasks()
        task = {
            "id": (max((t.get("id", 0) for t in tasks), default=0) + 1),
            "title": title,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        tasks.append(task)
        save_tasks(tasks)
        self._send_json(201, {"task": task, "tasks_count": len(tasks)})

    def log_message(self, fmt, *args):
        print("[%s] %s" % (datetime.now().strftime("%H:%M:%S"), fmt % args), flush=True)


if __name__ == "__main__":
    print(f"TaskAPI listening on http://{HOST}:{PORT}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()