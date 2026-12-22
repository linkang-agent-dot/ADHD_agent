#!/usr/bin/env python3
r"""GRFal 安全拦截图抢救：结果被扣 ≠ 图不存在。

机制（2026-08-12 实证）：GRFal 生成管线先出图并上传 GCS 桶 fluxlora（png + meta.json），
之后才在结果交付层做安全裁决——被拦任务 /api/async/result 返回 success:false + result:null，
但 /api/async/status 是 completed，图完好躺在桶里（网页历史能看到的就是它们）。

用法：
  python grfal_rescue.py <grfal_task_id> [<grfal_task_id> ...]
    对每个任务：查 status → completed 则按 created_at→updated_at 时间窗列桶 → 下载 png+meta
    落到 C:\ADHD_agent\GRFal返图台账\<yyyyMMdd>\rescued_<task_id>\，文件名追加实测宽高。
  python grfal_rescue.py --window <epoch_start> <epoch_end>
    不知道任务 id 时按时间窗直接捞。
"""
from __future__ import annotations

import datetime
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

GRFAL = "http://172.20.90.45:6018"
BUCKET = "https://storage.googleapis.com/fluxlora"
LEDGER = Path(r"C:\ADHD_agent\GRFal返图台账")
TOKEN_STORE = Path.home() / ".config" / "grfal-api" / "token_store.json"


def http_json(url: str, bearer: str | None = None) -> dict:
    req = urllib.request.Request(url)
    if bearer:
        req.add_header("Authorization", f"Bearer {bearer}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def bucket_keys(prefix: str, marker: str = "") -> list[str]:
    keys, trunc = [], True
    while trunc:
        url = f"{BUCKET}?prefix={prefix}&max-keys=1000"
        if marker:
            url += f"&marker={marker}"
        xml = urllib.request.urlopen(url, timeout=30).read().decode()
        page = re.findall(r"<Key>([^<]+)</Key>", xml)
        keys.extend(page)
        trunc = "<IsTruncated>true</IsTruncated>" in xml and page
        if trunc:
            marker = page[-1]
    return keys


def png_size(data: bytes) -> str:
    if len(data) > 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        return f"{w}x{h}"
    return "unknown"


def rescue_window(start: float, end: float, dest: Path) -> int:
    saved = 0
    days = {datetime.datetime.fromtimestamp(t).strftime("%Y-%m-%d") for t in (start, end)}
    lo, hi = int(start * 10000), int(end * 10000) + 20000  # 尾部放宽 2s
    for day in sorted(days):
        prefix = f"output/image_generation/{day}/"
        for key in bucket_keys(prefix, marker=f"{prefix}{lo}"):
            m = re.search(r"/(\d{13,15})_", key)
            if not m:
                continue
            stamp = int(m.group(1))
            if stamp > hi:
                break
            if stamp < lo:
                continue
            data = urllib.request.urlopen(f"{BUCKET}/{key}", timeout=60).read()
            name = key.rsplit("/", 1)[1]
            if name.endswith(".png"):
                name = name[:-4] + f"_{png_size(data)}.png"
            dest.mkdir(parents=True, exist_ok=True)
            (dest / name).write_bytes(data)
            print(f"  saved {dest / name}  ({len(data)/1e6:.2f}MB)")
            saved += 1
    return saved


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    today = datetime.date.today().strftime("%Y%m%d")
    if args[0] == "--window":
        start, end = float(args[1]), float(args[2])
        dest = LEDGER / today / f"rescued_window_{int(start)}"
        n = rescue_window(start, end, dest)
        print(f"window done: {n} files -> {dest}")
        return 0
    bearer = None
    if TOKEN_STORE.is_file():
        bearer = json.loads(TOKEN_STORE.read_text(encoding="utf-8")).get("access_token")
    total = 0
    for tid in args:
        st = http_json(f"{GRFAL}/api/async/status/{tid}", bearer)
        status = st.get("status")
        print(f"{tid}: status={status} created={st.get('created_at')} updated={st.get('updated_at')}")
        if status != "completed":
            print("  未完成，无图可捞")
            continue
        dest = LEDGER / today / f"rescued_{tid}"
        n = rescue_window(float(st["created_at"]), float(st["updated_at"]), dest)
        print(f"  {n} files -> {dest}")
        total += n
    print(f"TOTAL rescued: {total}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
