# -*- coding: utf-8 -*-
"""X3 发布表 Google Sheets 读写封装 —— 走 Cursor 同款本地 google-workspace MCP server。

通道说明（2026-07-20 打通）：
- server: D:\\cursor\\googlesheet\\google-workspace-mcp-with-script-main\\google-workspace-mcp-with-script-main
  （node dist/server.js，stdio MCP；OAuth 凭据 credentials.json + token.json 在该目录，cwd 必须指到那里）
- 调用方式：mcporter --stdio（无需注册 MCP server，开箱即用）
- 其他通道均不可用：gws CLI 的 GCP quota project 403、CSV 匿名导出 401、claude-in-chrome 未连接

常用工具：readSpreadsheet / writeSpreadsheet / appendSpreadsheetRows(values=二维数组) / getSpreadsheetInfo
"""
import json
import os
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotenv_util import load_dotenv  # noqa: E402

load_dotenv()

SERVER_CWD = os.environ.get(
    "X3_DLC_GSHEET_SERVER_CWD",
    r"D:\cursor\googlesheet\google-workspace-mcp-with-script-main\google-workspace-mcp-with-script-main",
)
# X2&X3版本发布 表（2026-07-20 用户提供）。页签：X3_2026 / X3_Revision log / X3_回退log
SSID = "1ikrNEwVxbpFa8kPJSOI04LavMUB4kgT-lmGKybPKxfg"


def call(tool: str, args_obj: dict, timeout: int = 90) -> str:
    """调用 google-workspace MCP 工具，返回 content[0].text。"""
    p = subprocess.run(
        ["mcporter", "call", tool, "--stdio", "node", "--stdio-arg", "dist/server.js",
         "--args", json.dumps(args_obj, ensure_ascii=False), "--output", "json"],
        capture_output=True, text=True, encoding="utf-8", timeout=timeout, shell=True, cwd=SERVER_CWD)
    out = p.stdout or p.stderr
    s, e = out.find("{"), out.rfind("}")
    if s < 0:
        raise RuntimeError(out[:400])
    data = json.loads(out[s:e + 1])
    return data.get("content", [{}])[0].get("text", "")


def read_range(rng: str, ssid: str = SSID) -> str:
    return call("readSpreadsheet", {"spreadsheetId": ssid, "range": rng})


def append_rows(tab_range: str, rows: list, ssid: str = SSID) -> str:
    """rows 为二维数组，每个内层数组一行。tab_range 如 'X3_回退log!A1'。"""
    return call("appendSpreadsheetRows", {"spreadsheetId": ssid, "range": tab_range,
                                          "values": rows, "valueInputOption": "USER_ENTERED"})


_TOKEN_CACHE = {}


def _access_token() -> str:
    """用 server 目录的 OAuth 凭据换 access token（MCP 没有边框工具，边框走直调 REST）。
    对 Google 的直连偶发 RemoteDisconnected（2026-07-20 实测），带缓存+重试。"""
    import urllib.request
    import urllib.parse
    import os
    import time
    if _TOKEN_CACHE.get("token") and time.time() < _TOKEN_CACHE.get("exp", 0):
        return _TOKEN_CACHE["token"]
    cred = json.load(open(os.path.join(SERVER_CWD, "credentials.json"), encoding="utf-8"))["installed"]
    tok = json.load(open(os.path.join(SERVER_CWD, "token.json"), encoding="utf-8"))
    body = urllib.parse.urlencode({
        "client_id": cred["client_id"], "client_secret": cred["client_secret"],
        "refresh_token": tok["refresh_token"], "grant_type": "refresh_token"}).encode()
    last = None
    for i in range(4):
        try:
            req = urllib.request.Request("https://oauth2.googleapis.com/token", data=body)
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read())
            _TOKEN_CACHE["token"] = d["access_token"]
            _TOKEN_CACHE["exp"] = time.time() + int(d.get("expires_in", 3600)) - 120
            return _TOKEN_CACHE["token"]
        except Exception as ex:
            last = ex
            time.sleep(2 * (i + 1))
    raise last


def sheets_batch_update(requests: list, ssid: str = SSID) -> dict:
    """spreadsheets.batchUpdate 直调（边框等 MCP 缺失能力用）。"""
    import urllib.request
    req = urllib.request.Request(
        f"https://sheets.googleapis.com/v4/spreadsheets/{ssid}:batchUpdate",
        data=json.dumps({"requests": requests}).encode(),
        headers={"Authorization": "Bearer " + _access_token(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


# 批次底色（2026-07-20 用户定稿）：每次发布的行块交替 浅蓝 → 浅橙 → 浅蓝 ...
# 用法：看表内上一批次的颜色，新批次用另一个色。
BATCH_BLUE = "#E3F2FD"
BATCH_ORANGE = "#FFF3E0"


def format_filled_rows(sheet_id: int, start_row: int, end_row: int, ncols: int = 8,
                       bg_hex: str = BATCH_BLUE, ssid: str = SSID) -> dict:
    """给已填内容的行加全边框 + 批次底色 + 日期列(A)左对齐（发布 SOP：每次 append 后调用）。
    start_row/end_row 为 1-based 行号闭区间（如第 2~5 行传 2,5）。
    bg_hex 传 BATCH_BLUE / BATCH_ORANGE，与上一批次交替。"""
    def rgb(h):
        h = h.lstrip("#")
        return {"red": int(h[0:2], 16) / 255, "green": int(h[2:4], 16) / 255, "blue": int(h[4:6], 16) / 255}
    rng = {"sheetId": sheet_id, "startRowIndex": start_row - 1, "endRowIndex": end_row,
           "startColumnIndex": 0, "endColumnIndex": ncols}
    border = {"style": "SOLID", "width": 1, "color": rgb("#808080")}
    return sheets_batch_update([
        {"repeatCell": {"range": rng, "cell": {"userEnteredFormat": {"backgroundColor": rgb(bg_hex)}},
                        "fields": "userEnteredFormat.backgroundColor"}},
        {"updateBorders": {"range": rng, "top": border, "bottom": border, "left": border, "right": border,
                           "innerHorizontal": border, "innerVertical": border}},
        {"repeatCell": {"range": {**rng, "endColumnIndex": 1},
                        "cell": {"userEnteredFormat": {"horizontalAlignment": "LEFT"}},
                        "fields": "userEnteredFormat.horizontalAlignment"}},
    ], ssid)


def set_wrap(sheet_id: int, start_row: int, end_row: int, col_start: int = 6, col_end: int = 7,
             ssid: str = SSID) -> dict:
    """给指定列区间设自动换行 WRAP（默认 G 列=index 6，即「更新内容」列）。1-based 行闭区间。
    ⚠️ 每次 writeSpreadsheet/append 写完 G 列后必须调用——writeSpreadsheet 只写值不设格式，
    wrap 靠继承上一行不可靠（2026-08-07 实证：G56 漏成 OVERFLOW_CELL，长行不折行溢出），显式设保底。"""
    return sheets_batch_update([{"repeatCell": {
        "range": {"sheetId": sheet_id, "startRowIndex": start_row - 1, "endRowIndex": end_row,
                  "startColumnIndex": col_start, "endColumnIndex": col_end},
        "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP"}},
        "fields": "userEnteredFormat.wrapStrategy"}}], ssid)


# 页签 sheetId（getSpreadsheetInfo 实测）
SHEET_IDS = {"X3_2026": 1826769578, "X3_Revision log": 992433403, "X3_回退log": 933681279}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="X3 发布表读写")
    ap.add_argument("cmd", choices=["info", "read"])
    ap.add_argument("--range", default="X3_2026!A1:H5")
    a = ap.parse_args()
    if a.cmd == "info":
        print(call("getSpreadsheetInfo", {"spreadsheetId": SSID}))
    else:
        print(read_range(a.range))
