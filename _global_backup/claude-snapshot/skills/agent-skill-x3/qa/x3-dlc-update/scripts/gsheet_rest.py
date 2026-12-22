# -*- coding: utf-8 -*-
"""X3 发布表读写 —— Sheets REST 直连（2026-09-20 固化）。

为什么不用 gsheet_mcp.py 的 read_range / append_rows：
  那两个走 mcporter --stdio 转发，本机实测会撞 GBK 解码错误直接抛异常
  （RuntimeError，连错误内容都读不出来）。实际发布时一直是临时写 REST 脚本绕过去的，
  这里把它固化下来。**OAuth / 上色 / 表 id 仍复用 gsheet_mcp.py**，不重复实现。

用法（库）：
    from gsheet_rest import read, write
    rows = read("X3_2026!A80:H90")
    write("X3_2026!A86:H86", [[...8 列...]])

用法（CLI，给 update-dlc.js 调）：
    python gsheet_rest.py append-revision --date 2026-09-20 --git-branch master \\
        --platform "安卓+iOS" --version "安卓 0.10.4494 / iOS 0.10.3833" \\
        --revision 90583d1eeb7 --operator 陈小丽 --note "Jenkins #943 / #611"
    → 追加到 X3_Revision log 末行，自动按批次交替上色，打印实际落行号
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import gsheet_mcp as G  # noqa: E402  OAuth / SHEET_IDS / 上色都复用它


def _headers():
    return {
        "Authorization": "Bearer " + G._access_token(),
        "Content-Type": "application/json",
    }


def read(rng, ssid=G.SSID):
    """读区间，返回二维数组（尾部空行会被 Sheets 省略，别用 len() 当行数上限）。"""
    url = "https://sheets.googleapis.com/v4/spreadsheets/%s/values/%s" % (
        ssid,
        urllib.parse.quote(rng),
    )
    r = urllib.request.urlopen(urllib.request.Request(url, headers=_headers()), timeout=60)
    return json.loads(r.read().decode("utf-8")).get("values", [])


def write(rng, rows, ssid=G.SSID):
    """精确写区间。⚠️ X3_2026 页签禁用 append（Row 1 是空行），一律用本函数写 A<n>:H<n>。"""
    url = (
        "https://sheets.googleapis.com/v4/spreadsheets/%s/values/%s?valueInputOption=USER_ENTERED"
        % (ssid, urllib.parse.quote(rng))
    )
    req = urllib.request.Request(
        url, data=json.dumps({"values": rows}).encode("utf-8"), headers=_headers(), method="PUT"
    )
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))


def _a1_tab(tab):
    """A1 notation requires quoting sheet names containing spaces or punctuation."""
    return "'" + tab.replace("'", "''") + "'"


def append_rows(tab, rows, ssid=G.SSID):
    """向日志页签追加值，返回 Sheets 实际落行号；X3_2026 禁止调用。"""
    if tab == "X3_2026":
        raise ValueError("X3_2026 必须精确写行，不能 append")
    rng = "%s!A1:G" % _a1_tab(tab)
    url = (
        "https://sheets.googleapis.com/v4/spreadsheets/%s/values/%s:append"
        "?valueInputOption=USER_ENTERED&insertDataOption=INSERT_ROWS"
        % (ssid, urllib.parse.quote(rng))
    )
    req = urllib.request.Request(
        url, data=json.dumps({"values": rows}).encode("utf-8"), headers=_headers(), method="POST"
    )
    result = json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))
    updated = result.get("updates", {}).get("updatedRange", "")
    match = re.search(r"!A(\d+):G(\d+)$", updated)
    if not match or int(match.group(2)) - int(match.group(1)) + 1 != len(rows):
        raise RuntimeError("Sheets append 返回的实际行号异常：%s" % updated)
    return int(match.group(1))


def _row_bg(tab, row, ssid=G.SSID):
    """取某行 A 列的背景色 (r,g,b)，用于判断上一批次是蓝还是橙。"""
    url = (
        "https://sheets.googleapis.com/v4/spreadsheets/%s?ranges=%s"
        "&fields=sheets(data(rowData(values(effectiveFormat(backgroundColor)))))"
        % (ssid, urllib.parse.quote("%s!A%d:A%d" % (_a1_tab(tab), row, row)))
    )
    r = urllib.request.urlopen(urllib.request.Request(url, headers=_headers()), timeout=60)
    d = json.loads(r.read().decode("utf-8"))
    try:
        c = d["sheets"][0]["data"][0]["rowData"][0]["values"][0]["effectiveFormat"]["backgroundColor"]
    except Exception:
        return None
    return (round(c.get("red", 0), 2), round(c.get("green", 0), 2), round(c.get("blue", 0), 2))


# BATCH_BLUE #E3F2FD / BATCH_ORANGE #FFF3E0 对应的 effectiveFormat 近似值
_BLUE_RGB = (0.89, 0.95, 0.99)


#: 备注列软上限。用户 2026-09-20 定稿「就填关键信息，密密麻麻全是字没人看」——
#: 默认内容就是 Jenkins 构建号一行；超了只警告不阻断，因为偶尔确实要补一句异常说明。
NOTE_SOFT_LIMIT = 60


#: 每张表里需要自动换行的长文本列（2026-09-20 实证：新建行不继承格式，会退化成 OVERFLOW_CELL，
#: 内容被右边的列挡住看不全——X3_2026 Row 87 的 F 列就这么被截断过）。
WRAP_COLS = {"X3_2026": "FGH", "X3_Revision log": "DG", "X3_回退log": "DEFGH"}


def set_wrap_cols(tab, cols=None, ssid=G.SSID):
    """把指定列整列设为自动换行 WRAP。cols 省略时用 WRAP_COLS 里的默认值。

    ⚠️ 写完新行必须调——`write()` 只写值不写格式，**新建的行没有格式可继承**，
    会是默认的 OVERFLOW_CELL，长内容横向溢出、被右边的列挡住。
    整列设（不限行）可以让以后新增的行自动带上，不必每次记得。
    """
    reqs = []
    for c in cols or WRAP_COLS.get(tab, ""):
        i = ord(c.upper()) - ord("A")
        reqs.append({
            "repeatCell": {
                "range": {"sheetId": G.SHEET_IDS[tab], "startColumnIndex": i, "endColumnIndex": i + 1},
                "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP"}},
                "fields": "userEnteredFormat.wrapStrategy",
            }
        })
    return G.sheets_batch_update(reqs, ssid) if reqs else None


def write_release_row(row_no, values, tab="X3_2026"):
    """写发布表一行（A~H 八列），写完自动补 F/G/H 的自动换行。

    ⚠️ X3_2026 禁用 append（Row 1 是空行，append 会填进去），一律精确写 A<n>:H<n>。
    """
    if len(values) != 8:
        raise ValueError("X3_2026 是 A~H 八列，收到 %d 个值" % len(values))
    r = write("%s!A%d:H%d" % (tab, row_no, row_no), [values])
    try:
        set_wrap_cols(tab)
    except Exception as e:
        print("  [提醒] 设自动换行失败（内容已写入）：%s" % str(e)[:120], file=sys.stderr)
    return r


def append_revisions(rows, tab="X3_Revision log", batch_bg=None):
    """一次追加同批次的一或两行，返回实际首行号及批次底色。"""
    if not 1 <= len(rows) <= 2 or any(len(row) != 7 for row in rows):
        raise ValueError("Revision log 每批必须有 1 或 2 个七列数组")
    for row_values in rows:
        note = str(row_values[6] or "")
        if len(note) > NOTE_SOFT_LIMIT:
            print(
                "  [警告] 备注 %d 字，超过 %d 字的建议上限。这一列只该写 Jenkins 构建号，\n"
                "         耗时/日志行数/SVN rev/判据/增量口径/内容摘要一律不进表（见 release-logs.md）。\n"
                "         当前内容：%s..." % (len(note), NOTE_SOFT_LIMIT, note[:50]),
                file=sys.stderr,
            )

    first = append_rows(tab, rows)
    last = first + len(rows) - 1
    actual = read("%s!A%d:G%d" % (_a1_tab(tab), first, last))
    if len(actual) != len(rows) or any(
        [str(v) for v in got[2:6]] != [str(v) for v in expected[2:6]]
        for got, expected in zip(actual, rows)
    ):
        raise RuntimeError(
            "Revision log 已追加到 R%d-R%d，但读回不一致；停止格式化，请人工核对"
            % (first, last)
        )

    # 批次交替上色：与上一条有色行取反；同一批的两行一起格式化。
    prev = None
    for probe in range(first - 1, max(first - 12, 1), -1):
        c = _row_bg(tab, probe)
        if c and c != (1.0, 1.0, 1.0):
            prev = c
            break
    bg = batch_bg or (G.BATCH_ORANGE if prev == _BLUE_RGB else G.BATCH_BLUE)
    try:
        G.format_filled_rows(G.SHEET_IDS[tab], first, last, 7, bg_hex=bg)
    except Exception as e:
        print("  [提醒] 上色失败（内容已写入）：%s" % str(e)[:120], file=sys.stderr)
    try:
        set_wrap_cols(tab)
    except Exception as e:
        print("  [提醒] 设自动换行失败（内容已写入）：%s" % str(e)[:120], file=sys.stderr)
    return first, bg


def append_revision(row_values, tab="X3_Revision log", batch_bg=None):
    """兼容单行调用；行号取自 Sheets append 的实际返回值。"""
    return append_revisions([row_values], tab=tab, batch_bg=batch_bg)


def main():
    ap = argparse.ArgumentParser(description="X3 发布表 REST 读写")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("append-revision", help="往 X3_Revision log 追加一行")
    a.add_argument("--date", required=True, help="YYYY-MM-DD")
    a.add_argument("--git-branch", required=True, help="git 分支（master/qa），不是 entrance 分组键")
    a.add_argument("--platform", required=True, help="安卓 / iOS / 安卓+iOS")
    a.add_argument("--version", required=True, help='如 "安卓 0.10.4494 / iOS 0.10.3833"')
    a.add_argument("--revision", required=True, help="commit 短 hash")
    a.add_argument("--operator", required=True)
    a.add_argument("--note", default="", help="备注（Jenkins 构建号等）")

    batch = sub.add_parser("append-revisions", help="同一批次追加一或两行 Revision log")
    batch.add_argument("--rows-json", required=True, help="JSON 数组，每行 7 列")

    r = sub.add_parser("read", help="读区间")
    r.add_argument("range")

    args = ap.parse_args()
    if args.cmd == "read":
        for i, row in enumerate(read(args.range), 1):
            print("%3d | %s" % (i, " | ".join(row)))
        return
    if args.cmd == "append-revisions":
        rows = json.loads(args.rows_json)
        if not isinstance(rows, list) or not 1 <= len(rows) <= 2 or any(not isinstance(row, list) or len(row) != 7 for row in rows):
            raise ValueError("--rows-json 必须包含 1 或 2 个七列数组")
        first, bg = append_revisions(rows)
        for n in range(first, first + len(rows)):
            print("Revision log 已追加 R%d（底色 %s）" % (n, bg))
        return
    if args.cmd == "append-revision":
        n, bg = append_revision(
            [args.date, args.git_branch, args.platform, args.version,
             args.revision, args.operator, args.note]
        )
        print("Revision log 已追加 R%d（底色 %s）" % (n, bg))


if __name__ == "__main__":
    main()
