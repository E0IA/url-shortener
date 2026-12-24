import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import json
import logging
import os
import secrets
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STUDENT = os.getenv("STUDENT", "Ilias Evloev 20222022786")
links = {}     
requests = {} 
durations = {}  

logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")


def log(level, message, **fields):
    entry = {"level": level, "message": message, "student": STUDENT, **fields}
    getattr(logging, level)(json.dumps(entry))


def metrics():
    lines = ["# TYPE http_requests_total counter"]
    for (method, route, status), count in list(requests.items()):
        lines.append(f'http_requests_total{{method="{method}",route="{route}",status="{status}"}} {count}')
    lines.append("# TYPE http_request_duration_seconds summary")
    for route, (count, total) in list(durations.items()):
        lines.append(f'http_request_duration_seconds_count{{route="{route}"}} {count}')
        lines.append(f'http_request_duration_seconds_sum{{route="{route}"}} {total}')
    return "\n".join(lines) + "\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.process("GET")

    def do_POST(self):
        self.process("POST")

    def log_message(self, *args):
        pass  

    def send(self, status, body, headers=None):
        text = body if isinstance(body, str) else json.dumps(body)
        self.send_response(status)
        self.send_header("Content-Type", "text/plain" if isinstance(body, str) else "application/json")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(text.encode())
        return status

    def process(self, method):
        start = time.time()
        route = "unknown"
        if method == "GET" and self.path == "/health":
            route = "/health"
            status = self.send(200, {"status": "ok"})
        elif method == "GET" and self.path == "/metrics":
            route = "/metrics"
            status = self.send(200, metrics())
        elif method == "POST" and self.path == "/shorten":
            route = "/shorten"
            status = self.shorten()
        elif method == "GET" and self.path.startswith("/r/"):
            route = "/r"
            url = links.get(self.path[3:])
            if url:
                status = self.send(302, {"url": url}, {"Location": url})
            else:
                status = self.send(404, {"error": "not found"})
        elif method == "GET" and self.path == "/slow":
            route = "/slow"
            time.sleep(1)
            status = self.send(200, {"result": "slow"})
        elif method == "GET" and self.path == "/fail":
            route = "/fail"
            status = self.send(500, {"error": "test failure"})
        else:
            status = self.send(404, {"error": "not found"})

        seconds = time.time() - start
        key = (method, route, status)
        requests[key] = requests.get(key, 0) + 1
        item = durations.setdefault(route, [0, 0.0])
        item[0] += 1
        item[1] += seconds
        level = "error" if status >= 500 else "warning" if status >= 400 else "info"
        log(level, "request", method=method, path=self.path, status=status)

    def shorten(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            url = json.loads(self.rfile.read(length))["url"]
            if not url.startswith(("http://", "https://")) or not url.isascii() or not url.isprintable():
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.send(400, {"error": "invalid url"})
        code = secrets.token_urlsafe(4)
        links[code] = url
        return self.send(201, {"code": code})


if __name__ == "__main__":
    log("info", "Server started on port 8000")
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()

