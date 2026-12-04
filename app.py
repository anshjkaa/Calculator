"""Small standard-library web server for the Rosé calculator."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from calculator import evaluate_expression

STATIC_DIR = Path(__file__).parent / "static"
MIME_TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8"}


class CalculatorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        relative = unquote(self.path.split("?", 1)[0]).lstrip("/") or "index.html"
        path = (STATIC_DIR / relative).resolve()
        if not path.is_relative_to(STATIC_DIR.resolve()) or not path.is_file():
            self.send_error(404)
            return
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME_TYPES.get(path.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/calculate":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 2048:
                raise ValueError("Request is too large.")
            payload = json.loads(self.rfile.read(length))
            result = evaluate_expression(payload.get("expression"))
            self._json(200, {"result": result})
        except ZeroDivisionError as error:
            self._json(400, {"error": str(error)})
        except (ValueError, TypeError, json.JSONDecodeError, OverflowError) as error:
            self._json(400, {"error": str(error) or "Invalid request."})

    def _json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), CalculatorHandler)
    print("Rosé Calculator running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
