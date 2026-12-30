from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class RawHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        body = json.dumps({"method": "GET", "path": self.path}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", ""))
        except (TypeError, ValueError):
            self._send_json({"error": "Content-Length is required"}, status=411)
            return

        if length < 0 or length > 1_048_576:
            self._send_json({"error": "Invalid or oversized request body"}, status=413)
            return

        raw_body = self.rfile.read(length)
        payload = json.dumps(
            {
                "method": "POST",
                "received_bytes": len(raw_body),
                "raw": raw_body.decode("utf-8", errors="replace"),
            }
        ).encode("utf-8")
        self._send_json_bytes(payload)

    def _send_json_bytes(self, payload):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def _send_json(self, payload, status):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), RawHandler)
    print("Raw HTTP server running on http://127.0.0.1:8000")
    server.serve_forever()