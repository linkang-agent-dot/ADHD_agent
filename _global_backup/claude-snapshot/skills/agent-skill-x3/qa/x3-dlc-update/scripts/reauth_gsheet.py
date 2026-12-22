# -*- coding: utf-8 -*-
"""重新授权 Cursor 同款 google-workspace MCP 的 OAuth（refresh_token 已 expired/revoked）。

触发场景（2026-08-06 实证）：gsheet_mcp.py 读写全部返回
  `Failed to read range: invalid_grant`
直连 Google 换 token 拿到原始错误 `{"error":"invalid_grant",
"error_description":"Token has been expired or revoked."}` —— 即 token.json 的
refresh_token 被 Google 撤销/过期（长期未用、client 变更都会触发）。
**注意：官方 `npm run setup` 是终端交互式（需在终端粘授权码），在本 harness 下不便用；
本脚本改为 loopback 回调，把授权 URL 交给用户点一下即可，无需终端输入。**

流程：起本地 loopback 回调 → 打印授权 URL（用户在浏览器点同意）→ 接 code → 换 token → 写 token.json。
旧 token.json 先备份为 token.json.bak-<ts>，并立刻用新 refresh_token 换一次 access_token 自证。
用法：`python reauth_gsheet.py`，把打印出的 URL 发给用户，等其浏览器授权（最多 10 分钟）。
"""
import json, os, sys, time, urllib.parse, urllib.request, http.server, threading, shutil

sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotenv_util import load_dotenv  # noqa: E402

load_dotenv()

# 与 gsheet_mcp.py 同源：换机时用 .env 的 X3_DLC_GSHEET_SERVER_CWD 覆盖，
# 否则凭据过期要重授权时这里会找不到 credentials.json。
P = os.environ.get(
    "X3_DLC_GSHEET_SERVER_CWD",
    r"D:\cursor\googlesheet\google-workspace-mcp-with-script-main\google-workspace-mcp-with-script-main",
)
PORT = 8765
REDIRECT = f"http://localhost:{PORT}/"
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/script.projects",
    "https://www.googleapis.com/auth/script.deployments",
]

_CRED = os.path.join(P, "credentials.json")
if not os.path.exists(_CRED):
    raise SystemExit(
        f"未找到 {_CRED}：google-workspace MCP server 目录不对。"
        "请在 qa/x3-dlc-update/.env 设 X3_DLC_GSHEET_SERVER_CWD 指向该 server 目录。"
    )
cred = json.load(open(_CRED, encoding="utf-8"))["installed"]
got = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        qs = urllib.parse.urlparse(self.path).query
        p = urllib.parse.parse_qs(qs)
        if "code" in p:
            got["code"] = p["code"][0]
            msg = "授权成功，可以关闭此页面，回到 Claude Code。"
        elif "error" in p:
            got["error"] = p["error"][0]
            msg = "授权被拒绝: " + got["error"]
        else:
            msg = "waiting"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(f"<html><body style='font:16px sans-serif;padding:40px'>{msg}</body></html>".encode())

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()

auth_url = "https://accounts.google.com/o/oauth2/auth?" + urllib.parse.urlencode({
    "client_id": cred["client_id"],
    "redirect_uri": REDIRECT,
    "response_type": "code",
    "scope": " ".join(SCOPES),
    "access_type": "offline",
    "prompt": "consent",
})
print("=" * 20 + " 请在浏览器打开下面链接并点『继续/允许』 " + "=" * 20, flush=True)
print(auth_url, flush=True)
print("=" * 78, flush=True)
print(f"本地回调已监听 {REDIRECT}，等待授权（最多 10 分钟）...", flush=True)

deadline = time.time() + 600
while time.time() < deadline and not got:
    time.sleep(2)

if "code" not in got:
    print("未收到授权 code：", got or "超时", flush=True)
    sys.exit(1)

body = urllib.parse.urlencode({
    "code": got["code"], "client_id": cred["client_id"], "client_secret": cred["client_secret"],
    "redirect_uri": REDIRECT, "grant_type": "authorization_code",
}).encode()
with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=body), timeout=30) as r:
    tk = json.loads(r.read())

if "refresh_token" not in tk:
    print("Google 未返回 refresh_token，原始响应:", json.dumps(tk)[:400], flush=True)
    sys.exit(1)

tp = os.path.join(P, "token.json")
old = json.load(open(tp, encoding="utf-8"))
shutil.copy(tp, tp + ".bak-" + time.strftime("%Y%m%d%H%M%S"))
new = dict(old)
new["refresh_token"] = tk["refresh_token"]
json.dump(new, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("token.json 已更新（旧文件已备份 .bak-*）。字段:", list(new.keys()), flush=True)

# 立刻自证：用新 refresh_token 换一次 access_token
body2 = urllib.parse.urlencode({
    "client_id": cred["client_id"], "client_secret": cred["client_secret"],
    "refresh_token": tk["refresh_token"], "grant_type": "refresh_token"}).encode()
with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=body2), timeout=30) as r:
    d2 = json.loads(r.read())
print("refresh 自证 OK, expires_in =", d2.get("expires_in"), flush=True)
