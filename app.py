"""Small standard-library web server for the Rosé calculator."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from calculator import evaluate_expression

STATIC_DIR = Path(__file__).parent / "static"
MAX_REQUEST_BYTES = 2048
MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
}


class CalculatorHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        relative = unquote(self.path.split("?", 1)[0]).lstrip("/") or "index.html"
        path = (STATIC_DIR / relative).resolve()
        if not path.is_relative_to(STATIC_DIR.resolve()) or not path.is_file():
            self._json(404, {"error": "Not found."})
            return
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME_TYPES.get(path.suffix, "application/octet-stream"))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if self.path.split("?", 1)[0] != "/api/calculate":
            self._json(404, {"error": "Not found."})
            return
        content_type = self.headers.get_content_type()
        if content_type != "application/json":
            self._json(415, {"error": "Content-Type must be application/json."})
            return
        try:
            length_header = self.headers.get("Content-Length")
            if length_header is None:
                self._json(411, {"error": "Content-Length is required."})
                return
            length = int(length_header)
            if length < 0 or length > MAX_REQUEST_BYTES:
                self._json(413, {"error": "Request is too large."})
                return
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict) or "expression" not in payload:
                self._json(400, {"error": "A string expression is required."})
                return
            result = evaluate_expression(payload["expression"])
            self._json(200, {"result": result})
        except ZeroDivisionError as error:
            self._json(400, {"error": str(error)})
        except (ValueError, TypeError, json.JSONDecodeError, OverflowError) as error:
            self._json(400, {"error": str(error) or "Invalid request."})
        except (ConnectionError, TimeoutError):
            return

    def do_PUT(self) -> None:
        self._json(405, {"error": "Method not allowed."})

    do_DELETE = do_PUT
    do_PATCH = do_PUT

    def _json(self, status: int, payload: dict[str, object]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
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
