# HTTP Request Processing Application (Topic 1)

Ứng dụng xử lý HTTP request trung gian bằng Python (`proxy_app.py` lắng nghe tại `http://127.0.0.1:8080`, chuyển tiếp tới `target_server.py` tại `http://127.0.0.1:9000`), hỗ trợ ghi log (`http_proxy.log`), kiểm tra dấu hiệu bất thường (`../`, `..\\`, `<script>`, `union select`, `cmd=`) và trả về mã `403 Forbidden` khi phát hiện request nghi vấn.

## Cách chạy trên máy ảo Ubuntu (`python3`)

1. **Tab 1 — Khởi chạy máy chủ đích (cổng `9000`):**
   ```bash
   python3 target_server.py
2. **Tab 2 — Khởi chạy ứng dụng xử lý HTTP (cổng 8080):**
   ```bash
   python3 proxy_app.py
3. **Tab 3 — Gửi request kiểm thử bằng python3:**
   
 3.1. **Kịch bản 1 — Request GET có tham số query (200 OK):**
   ```bash
    python3 -c 'import urllib.request; r = urllib.request.urlopen"http://127.0.0.1:8080/items?id=10&role=student" print("HTTP:", r.status, r.reason); print("\n".join(f"{k}: {v}" for k, v in r.headers.items())); print("\n" + r.read().decode("utf-8"))'
```
 3.2. **Kịch bản 2 — Request POST gửi JSON body (200 OK):**
   ```bash
    python3 - << 'EOF'
import urllib.request

url = url = "http://127.0.0.1:8080/api/login"
data = b'{"user":"admin1","action":"test_post"}'
req = urllib.request.Request(
    url,
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req) as resp:
    print("HTTP:", resp.status, resp.reason)
    for k, v in resp.headers.items():
        print(f"{k}: {v}")
    print()
    print(resp.read().decode("utf-8", errors="replace"))
EOF
```
3.3. **Kịch bản 3 — Request bất thường chứa ../ bị chặn (403 Forbidden):**
```bash
  python3 - << 'EOF'
import urllib.error
import urllib.request

url = "http://127.0.0.1:8080/files?path=../../etc/passwd"
req = urllib.request.Request(url, method="GET")
try:
    with urllib.request.urlopen(req) as resp:
        print("HTTP:", resp.status)
except urllib.error.HTTPError as e:
    print("HTTP:", e.code, e.reason)
    for k, v in e.headers.items():
        print(f"{k}: {v}")
    print()
    print(e.read().decode("utf-8", errors="replace"))
EOF
   ```
