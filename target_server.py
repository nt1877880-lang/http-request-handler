import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class TargetHandler(BaseHTTPRequestHandler):

  def _handle(self):
    length = int(self.headers.get("Content-Length", 0))
    body = self.rfile.read(length).decode("utf-8", errors="replace")

    payload = {
        "message": "Target server da nhan request",
        "method": self.command,
        "path": self.path,
        "received_headers": dict(self.headers),
        "body": body,
    }
    raw = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")

    self.send_response(200)
    self.send_header("Content-Type", "application/json; charset=utf-8")
    self.send_header("Content-Length", str(len(raw)))
    self.end_headers()
    self.wfile.write(raw)

  def do_GET(self):
    self._handle()

  def do_POST(self):
    self._handle()

  def do_PUT(self):
    self._handle()

  def do_DELETE(self):
    self._handle()


if __name__ == "__main__":
  server = HTTPServer(("127.0.0.1", 9000), TargetHandler)
  print("Target server dang chay tai http://127.0.0.1:9000", flush=True)
  server.serve_forever()
