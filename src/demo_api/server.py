from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from typing import Any

from .allocation_simulation import simulate_allocation


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
ALLOCATION_SIMULATION_ROUTE = "/api/allocation/simulate"


class DemoApiRequestHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self) -> None:
        self._write_empty_response(204)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._write_json_response(
                200,
                {"status": "ok", "api_boundary": "local_demo_api"},
            )
            return
        self._write_json_response(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if self.path != ALLOCATION_SIMULATION_ROUTE:
            self._write_json_response(404, {"error": "not_found"})
            return
        try:
            payload = self._read_json_body()
            result = simulate_allocation(payload)
        except ValueError as exc:
            self._write_json_response(400, {"error": str(exc)})
            return
        self._write_json_response(200, result)

    def log_message(self, format: str, *args: object) -> None:
        return

    def _read_json_body(self) -> dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError("request body must be valid JSON.") from exc
        if not isinstance(payload, dict):
            raise ValueError("request body must be a JSON object.")
        return payload

    def _write_empty_response(self, status: int) -> None:
        self.send_response(status)
        self._write_headers()
        self.end_headers()

    def _write_json_response(self, status: int, payload: dict[str, Any]) -> None:
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self._write_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        try:
            self.wfile.write(encoded)
        except BrokenPipeError:
            return

    def _write_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1:3000")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")


def create_server(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), DemoApiRequestHandler)


def main() -> None:
    server = create_server()
    print(f"Local demo API listening on http://{DEFAULT_HOST}:{DEFAULT_PORT}")
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
