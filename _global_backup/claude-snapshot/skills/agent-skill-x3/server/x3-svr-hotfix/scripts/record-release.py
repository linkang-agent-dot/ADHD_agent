"""服务器热更发布登记；默认离线预览，--apply 写入并回读独立页签。"""

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path


TAB = "X3_服务器热更"
FIELDS = (
    "batch_id", "time", "env", "operator", "scope", "base", "head",
    "build_release", "content", "status", "verification", "evidence",
)
HEADERS = [
    "批次号", "更新时间（含时区）", "环境", "操作人", "实际服务/服范围",
    "原版本", "目标版本", "构建/释放工作流", "更新内容", "状态", "验证结论", "证据/关联批次",
]
STATUSES = {"待执行", "执行中", "成功", "失败", "部分完成", "已中止", "已回滚", "回滚失败"}


def load_row(data):
    if not isinstance(data, dict):
        raise ValueError("记录必须是 JSON 对象")
    for key in FIELDS:
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"缺少非空文本字段: {key}")
    if data["env"] not in {"gold", "beta", "dev"}:
        raise ValueError("env 只能是 gold / beta / dev")
    if not data["batch_id"].startswith(data["env"] + "-"):
        raise ValueError("batch_id 使用 env-plan.ts，例如 gold-1793160000")
    if data["status"] not in STATUSES:
        raise ValueError("status 必须是: " + " / ".join(sorted(STATUSES)))
    if data["status"] == "成功":
        for key in ("verification", "evidence"):
            if data[key].strip() in {"待补", "待验证", "未执行", "无", "-"}:
                raise ValueError(f"成功记录必须提供实际 {key}")
    return [data[key] for key in FIELDS]


def dlc_modules():
    # resolve 支持通过 x3analyze 的 junction 使用，不向入口目录复制凭据。
    scripts = Path(__file__).resolve().parents[3] / "qa/x3-dlc-update/scripts"
    if not (scripts / "gsheet_rest.py").is_file():
        raise RuntimeError(f"缺少同仓 DLC Sheets 通道: {scripts}")
    sys.path.insert(0, str(scripts))
    import gsheet_rest
    return gsheet_rest, gsheet_rest.G


class Sheets:
    def __init__(self):
        self.rest, self.g = dlc_modules()

    def request(self, method, suffix, body=None):
        # 不自动重试写请求；append 超时可能已落表，重跑前按 batch_id 查重。
        url = f"https://sheets.googleapis.com/v4/spreadsheets/{self.g.SSID}{suffix}"
        req = urllib.request.Request(
            url, method=method,
            data=None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": "Bearer " + self.g._access_token(),
                     "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))

    def properties(self):
        result = self.request("GET", "?fields=sheets(properties)")
        return next((s["properties"] for s in result.get("sheets", [])
                     if s["properties"]["title"] == TAB), None)

    def ensure(self):
        props = self.properties()
        if props is None:
            result = self.g.sheets_batch_update([{"addSheet": {"properties": {
                "title": TAB,
                "gridProperties": {"rowCount": 1000, "columnCount": 12, "frozenRowCount": 1},
            }}}])
            props = result["replies"][0]["addSheet"]["properties"]
        rows = self.read()
        if not rows:
            self.update(1, HEADERS)
        elif rows[0] != HEADERS:
            raise ValueError(f"{TAB} 表头与本工具不一致，先核实列结构，未写入记录")
        return props["sheetId"]

    def read(self):
        return self.rest.read(f"'{TAB}'!A:L")

    def update(self, row_no, values):
        rng = urllib.parse.quote(f"'{TAB}'!A{row_no}:L{row_no}", safe="")
        return self.request("PUT", f"/values/{rng}?valueInputOption=RAW", {"values": [values]})

    def append(self, values):
        rng = urllib.parse.quote(f"'{TAB}'!A:L", safe="")
        result = self.request(
            "POST", f"/values/{rng}:append?valueInputOption=RAW&insertDataOption=INSERT_ROWS",
            {"values": [values]},
        )
        actual = result.get("updates", {}).get("updatedRange", "")
        match = re.fullmatch(r"'?" + re.escape(TAB) + r"'?!A(\d+):L\1", actual)
        if not match:
            raise RuntimeError(f"append 已请求但落行号无法确认: {actual!r}，先按批次号核表")
        return int(match.group(1))

    def read_row(self, row_no):
        rows = self.rest.read(f"'{TAB}'!A{row_no}:L{row_no}")
        return rows[0] if rows else []

    def format(self, sheet_id, row_no, new):
        current = None if new else self.rest._row_bg(TAB, row_no)
        if new or current not in {self.rest._BLUE_RGB, (1.0, 0.95, 0.88)}:
            previous = self.rest._row_bg(TAB, row_no - 1) if row_no > 2 else None
            bg = self.g.BATCH_ORANGE if previous == self.rest._BLUE_RGB else self.g.BATCH_BLUE
            self.g.format_filled_rows(sheet_id, row_no, row_no, 12, bg_hex=bg)
        self.g.set_wrap(sheet_id, row_no, row_no, 4, 12)

    def row_url(self, sheet_id, row_no):
        return f"https://docs.google.com/spreadsheets/d/{self.g.SSID}/edit#gid={sheet_id}&range=A{row_no}:L{row_no}"


def register(backend, row):
    sheet_id = backend.ensure()
    matches = [n for n, current in enumerate(backend.read(), 1)
               if current and current[0] == row[0]]
    if len(matches) > 1:
        raise ValueError("批次号已有多行，先核实，不能任选一行覆盖")
    new = not matches
    row_no = backend.append(row) if new else matches[0]
    if not new:
        current = backend.read_row(row_no)
        if not current or current[0] != row[0]:
            raise RuntimeError("目标行已移动，未覆盖；先按批次号重新定位")
        if any(len(current) <= i or current[i] != row[i] for i in (2, 5, 6)):
            raise ValueError("同批次环境/提交不一致，未覆盖；核实本轮 plan 与批次号")
        backend.update(row_no, row)
    if backend.read_row(row_no) != row:
        raise RuntimeError("登记回读不一致，可能并发插行；先按批次号核实，不重发热更")
    backend.format(sheet_id, row_no, new)
    return {"batch_id": row[0], "status": row[9], "row": row_no,
            "range": f"'{TAB}'!A{row_no}:L{row_no}",
            "url": backend.row_url(sheet_id, row_no), "readback": "OK"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, help="本轮记录 JSON，字段见 references/release-trace.md")
    parser.add_argument("--apply", action="store_true", help="写入服务器页签并回读；默认仅离线预览")
    parser.add_argument("--check", action="store_true", help="只读检查 OAuth、表格与服务器页签表头")
    args = parser.parse_args()
    if args.check:
        if args.file or args.apply:
            parser.error("--check 不与 --file / --apply 同用")
        backend = Sheets()
        props = backend.properties()
        if props:
            rows = backend.read()
            if rows and rows[0] != HEADERS:
                raise ValueError(f"{TAB} 表头不匹配，先核实，未修改表格")
        print("PASS: Sheets OAuth/文档可读；" + ("服务器页签已存在" if props else "首次 --apply 将创建服务器页签"))
        return
    if not args.file:
        parser.error("提供 --file，或用 --check 做只读预检")
    data = json.loads(args.file.read_text(encoding="utf-8-sig"))
    row = load_row(data)
    if not args.apply:
        print("DRY_RUN（离线预览，未读写 Google Sheets）")
        print(json.dumps(dict(zip(HEADERS, row)), ensure_ascii=False, indent=2))
        return
    receipt = register(Sheets(), row)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


def failure_message(exc, check):
    lines = [f"ERROR: {exc}"]
    # --file 路径写错也抛 FileNotFoundError；按文件名区分，凭据文件名来自 DLC 的 gsheet_mcp.py
    no_creds = (isinstance(exc, FileNotFoundError)
                and Path(exc.filename or "").name in ("credentials.json", "token.json"))
    if no_creds:
        lines.append("缺 Sheets OAuth 凭据：补凭据见 references/release-trace.md「凭据从哪来」；"
                     "本轮来不及补就走同节「备用路径」（浏览器写表，先逐格定位下一行）。")
    if check:
        lines.append("预检未通过，未写表。")
    elif no_creds:
        lines.append("凭据在第一次请求前就读不到，未写表。")
    else:
        lines.append("登记未完成；写请求可能已落表，重跑前按批次号核实。")
    return "\n".join(lines)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        main()
    except Exception as exc:
        print(failure_message(exc, "--check" in sys.argv), file=sys.stderr)
        sys.exit(2)
