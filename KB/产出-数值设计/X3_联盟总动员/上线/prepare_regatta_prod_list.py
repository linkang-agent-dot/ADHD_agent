"""Build the X3 regatta iGame list from current backend servers and the Server table.

Usage: python prepare_regatta_prod_list.py --competition-start 2026-10-30T00:00:00Z --min-day 17
Read-only API calls. Writes a reviewable payload and preview beside this script.
"""

import argparse
import csv
import io
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
REPO = Path(r"C:\x3-project")
IGAME = Path(r"C:\Users\linkang\.claude\skills\igame-skill\scripts\igame-query.js")
GRAY_ACTIVITY_ID = 15386
CFG_ID = "109401"
PREVIEW = timedelta(hours=1)
COMPETITION = timedelta(days=5)
DISPLAY = timedelta(days=1)


def run_json(argv, cwd=None):
    proc = subprocess.run(argv, cwd=cwd, capture_output=True, check=True)
    raw = proc.stdout.decode("utf-8-sig")
    return json.loads(raw)


def igame(route, params=None):
    data = run_json(["node", str(IGAME), "read", route, json.dumps(params or {})])
    if not data.get("success"):
        raise RuntimeError(f"iGame {route}: {data.get('code')} {data.get('message')}")
    return data


def server_table():
    proc = subprocess.run(
        ["git", "show", "origin/master:gdconfig/tsv/Server__Server.tsv"],
        cwd=REPO, capture_output=True, check=True
    )
    out = {}
    for row in csv.reader(io.StringIO(proc.stdout.decode("utf-8-sig")), delimiter="\t"):
        if row and row[0].isdigit():
            out[row[0]] = {
                "merge_to": row[2].strip(),
                "open_time": row[3].strip(),
                "server_type": row[6].strip(),
            }
    return out


def utc_label(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S UTC")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--competition-start", required=True, help="UTC ISO time, e.g. 2026-10-30T00:00:00Z")
    ap.add_argument("--min-day", type=int, default=9, help="Minimum server lifecycle calendar day (Day1=open date)")
    args = ap.parse_args()
    if args.min_day < 1:
        raise SystemExit("min-day must be >= 1")
    comp_start = datetime.fromisoformat(args.competition_start.replace("Z", "+00:00"))
    if comp_start.utcoffset() != timedelta(0):
        raise SystemExit("competition-start must be UTC")
    preview_start = comp_start - PREVIEW
    comp_end = comp_start + COMPETITION - timedelta(seconds=1)
    display_end = comp_end + DISPLAY

    backend = igame("_common/global_game_info/getServers")["data"]
    backend_ids = {str(row["id"]) for row in backend}
    flow = igame("serverMgr/serverList/getServerList", {"pageIndex": 1, "pageSize": 500})["data"]
    flow_by_id = {str(row["gameServerId"]): row for row in flow}
    activities = igame("activity/config_list/getList", {"pageIndex": 1, "pageSize": 50})["data"]
    gray = next((a for a in activities if a.get("id") == GRAY_ACTIVITY_ID), None)
    if not gray or str(gray.get("activityConfigId")) != CFG_ID or gray.get("status") != 5:
        raise RuntimeError("Active gray activity 15386 / cfg 109401 not found; review exclusions")
    gray_ids = {str(s) for group in gray["servers"] for s in group}
    table = server_table()

    eligible = []
    excluded = {"gray": [], "too_young": [], "merged": [], "special": [], "future": [], "unknown": []}
    for sid in sorted(backend_ids, key=int):
        row = table.get(sid)
        if row is None or not row["open_time"]:
            excluded["unknown"].append(sid)
        elif row["merge_to"]:
            excluded["merged"].append(sid)
        elif row["server_type"] or int(sid) < 1000:
            excluded["special"].append(sid)
        else:
            open_date = datetime.fromisoformat(row["open_time"]).date()
            if open_date > comp_start.date():
                excluded["future"].append(sid)
            elif (comp_start.date() - open_date).days < args.min_day - 1:
                excluded["too_young"].append(sid)
            elif sid in gray_ids:
                excluded["gray"].append(sid)
            else:
                eligible.append(sid)

    boundary = []
    for sid in eligible:
        if (comp_start.date() - datetime.fromisoformat(table[sid]["open_time"]).date()).days == args.min_day - 1:
            flow_ms = flow_by_id.get(sid, {}).get("serverStartTime")
            exact_age = "unavailable"
            if flow_ms:
                age = comp_start - datetime.fromtimestamp(flow_ms / 1000, timezone.utc)
                exact_age = str(age)
            boundary.append((sid, table[sid]["open_time"], exact_age))

    table_only = sorted(
        [sid for sid, row in table.items()
         if sid not in backend_ids and not row["merge_to"] and not row["server_type"]
         and row["open_time"] and int(sid) >= 1000
         and (comp_start.date() - datetime.fromisoformat(row["open_time"]).date()).days >= args.min_day - 1],
        key=int,
    )
    if excluded["unknown"] or excluded["merged"] or table_only:
        raise RuntimeError(f"Backend/table mismatch: {excluded['unknown']=}, {excluded['merged']=}, {table_only=}")
    if set(eligible) & gray_ids:
        raise RuntimeError("Gray server leaked into formal pool")

    payload = [{
        "activityConfigId": CFG_ID,
        "name": f"公会远航赛_正式服_D{args.min_day}_{comp_start:%Y%m%d}",
        "previewTime": 0,
        "startTime": int(preview_start.timestamp() * 1000),
        "endTime": int(comp_end.timestamp() * 1000),
        "endShowTime": 0,
        "acrossServer": 1,
        "acrossServerRank": 1,
        "servers": [eligible],
    }]
    stem = f"{comp_start:%Y%m%d}_远航赛正式服_D{args.min_day}"
    payload_path = HERE / f"{stem}_payload.json"
    preview_path = HERE / f"{stem}_预览.md"
    payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        f"# {comp_start:%Y-%m-%d} 公会远航赛正式服提单预览",
        "",
        f"- 配置 ID：{CFG_ID}；生产环境；跨服排名；**{len(eligible)} 服共 1 池**。",
        f"- iGame 开始（60 分钟预告报名）：{utc_label(preview_start)}。",
        f"- 正式开赛：{utc_label(comp_start)}；比赛结束：{utc_label(comp_end)}。",
        f"- 结果展示结束：{utc_label(display_end)}（活动配置自动延长 24 小时，iGame endShowTime=0）。",
        f"- Day{args.min_day} 口径：以 Server 表 UTC 开服日期为 Day1，开赛日与开服日相差至少 {args.min_day - 1} 个日历日。",
        f"- 灰度单 {GRAY_ACTIVITY_ID} 本期仍运行：{','.join(sorted(gray_ids, key=int))}，从正式池排除。",
        f"- iGame 当前可选服 {len(backend_ids)} 个；排除分类：" + ", ".join(f"{k}={len(v)}" for k, v in excluded.items()),
        "",
        f"## Day{args.min_day} 临界服",
        "",
    ]
    lines += [f"- {sid}：Server.OpenTime={open_t} UTC；iGame 导量开服时间对应精确服龄={age}。" for sid, open_t, age in boundary]
    lines += ["", "## 排除清单", ""]
    lines += [f"- {k}（{len(v)}）：{','.join(v) or '无'}" for k, v in excluded.items()]
    lines += ["", "## 最终服务器 List", "", ",".join(eligible), "", f"Payload：`{payload_path.name}`", ""]
    preview_path.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"preview": str(preview_path), "payload": str(payload_path),
                      "eligible": len(eligible), "backend": len(backend_ids),
                      "excluded": {k: len(v) for k, v in excluded.items()}, "boundary": boundary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
