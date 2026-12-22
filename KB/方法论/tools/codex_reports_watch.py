r"""盯 CodexDispatch\reports 里指定窗口的回报，出现「完成 / 阻塞 / 待 leader / 交验 / 卡住 / 失败」类新行就打印一行（给 leader 的 Monitor 用）。
用法：python -X utf8 -u codex_reports_watch.py <UUID前缀> [<UUID前缀> ...] [--interval 60]
只报启动之后新增的行；同一行不重复报；整点进度行（[进行中]）不报，避免刷屏。
"""
import argparse, glob, os, re, time

REPORTS = r"C:\ADHD_agent\CodexDispatch\reports"
KEY = re.compile(r"\[(完成|阻塞|卡住|已提交|失败)\]|待leader|待 leader|交验|待用户|请转用户|已交")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefixes", nargs="+")
    ap.add_argument("--interval", type=int, default=60)
    a = ap.parse_args()
    seen = {}
    for p in a.prefixes:
        for f in glob.glob(os.path.join(REPORTS, p + "*.md")):
            seen[f] = os.path.getsize(f)
    print(f"watching {len(seen)} reports", flush=True)
    while True:
        for p in a.prefixes:
            for f in glob.glob(os.path.join(REPORTS, p + "*.md")):
                size = os.path.getsize(f)
                old = seen.get(f, 0)
                if size > old:
                    with open(f, encoding="utf-8", errors="ignore") as fp:
                        fp.seek(old)
                        new = fp.read()
                    for line in new.splitlines():
                        if KEY.search(line):
                            print(f"[{os.path.basename(f)[:28]}] {line.strip()[:300]}", flush=True)
                seen[f] = size
        time.sleep(a.interval)


if __name__ == "__main__":
    main()
