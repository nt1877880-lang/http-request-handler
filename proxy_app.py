from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import urllib.error
from urllib.parse import parse_qs, urlparse
import urllib.request

LISTEN_HOST = "127.0.0.1"
LISTEN_PORT = 8080
TARGET_BASE = "http://127.0.0.1:9000"
LOG_FILE = "http_proxy.log"
SUSPICIOUS_PATTERNS = ["../", "..\\", "<script>", "union select", "cmd="]


def write_log(line: str):
  ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  formatted = f"[{ts}] {line}"
  print(formatted, flush=True)
  with open(LOG_FILE, "a", encoding="utf-8") as f:
    f.write(formatted + "\n")


class HttpRequestProcessor(BaseHTTPRequestHandler):
  protocol_version = "HTTP/1.1"

  def log_message(self, format, *args):
    return

  def _handle_request(self):
    length = int(self.headers.get("Content-Length", 0))
    body_bytes = self.rfile.read(length) if length > 0 else b""
    body_text = body_bytes.decode("utf-8", errors="replace")
    parsed_url = urlparse(self.path)
    query_params = parse_qs(parsed_url.query)
    client_ip = self.client_address[0]
    check_blob = f"{self.path} {body_text}".lower()
    matched = [p for p in SUSPICIOUS_PATTERNS if p in check_blob]
    write_log(
        f"IN  | {client_ip} | {self.command} {self.path} | query={query_params}"
        f" | len={length}"
    )
    if matched:
      write_log(
          f"BLOCK | {client_ip} | {self.command} {self.path} | reason=matched"
          f" {matched}"
      )
      err_payload = json.dumps(
          {
              "status": "blocked",
              "reason": "Phat hien dau hieu bat thuong trong request",
              "matched_patterns": matched,
          },
          indent=2,
          ensure_ascii=False,
      ).encode("utf-8")
      self.send_response(403)
      self.send_header("Content-Type", "application/json; charset=utf-8")
      self.send_header("Content-Length", str(len(err_payload)))
      self.send_header("Connection", "close")
      self.end_headers()
      self.wfile.write(err_payload)
      return
    forward_url = f"{TARGET_BASE}{self.path}"
    req = urllib.request.Request(
        url=forward_url,
        data=body_bytes if self.command in ("POST", "PUT", "PATCH") else None,
        method=self.command,
    )
    skip_headers = {"host", "content-length", "connection"}
    for k, v in self.headers.items():
      if k.lower() not in skip_headers:
        req.add_header(k, v)
    req.add_header("X-Processed-By", "HttpRequestHandler")
    try:
      with urllib.request.urlopen(req, timeout=5) as resp:
        resp_body = resp.read()
        resp_status = resp.status
        resp_ctype = resp.headers.get(
            "Content-Type", "application/json; charset=utf-8"
        )
      write_log(
          f"FWD | {self.command} {self.path} -> {forward_url} | status="
          f"{resp_status}"
      )
      self.send_response(resp_status)
      self.send_header("Content-Type", resp_ctype)
      self.send_header("Content-Length", str(len(resp_body)))
      self.send_header("X-Proxy-Status", "Processed-And-Forwarded")
      self.send_header("Connection", "close")
      self.end_headers()
      self.wfile.write(resp_body)
    except urllib.error.HTTPError as e:
      err_body = e.read()
      write_log(
          f"ERR_HTTP | {self.command} {self.path} | code={e.code} | reason={e.reason}"
      )
      self.send_response(e.code)
      self.send_header("Content-Type", "text/plain; charset=utf-8")
      self.send_header("Content-Length", str(len(err_body)))
      self.send_header("Connection", "close")
      self.end_headers()
      self.wfile.write(err_body)
    except Exception as e:
      msg = json.dumps(
          {"status": "error", "detail": str(e)}, ensure_ascii=False
      ).encode("utf-8")
      write_log(f"ERR_FWD | {self.command} {self.path} | detail={e}")
      self.send_response(502)
      self.send_header("Content-Type", "application/json; charset=utf-8")
      self.send_header("Content-Length", str(len(msg)))
      self.send_header("Connection", "close")
      self.end_headers()
      self.wfile.write(msg)

  def do_GET(self):
    self._handle_request()

  def do_POST(self):
    self._handle_request()

  def do_PUT(self):
    self._handle_request()

  def do_DELETE(self):
    self._handle_request()


if __name__ == "__main__":
  server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), HttpRequestProcessor)
  write_log(f"Proxy app dang chay tai http://{LISTEN_HOST}:{LISTEN_PORT}")
  try:
    server.serve_forever()
  except KeyboardInterrupt:
    write_log("Proxy app da dung.")
