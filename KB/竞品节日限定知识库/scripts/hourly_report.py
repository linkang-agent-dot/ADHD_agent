"""Write the requested night-shift hourly report from explicit, timestamped state.

No network, no API key, no fake progress: stale state is reported as a blocker.
Windows Task Scheduler invokes this at 00..09 and 21..23 local time.
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / 'hourly_state.json'
REPORT = Path('C:/ADHD_agent/CodexDispatch/reports/01a1e464-9a53-7820-ab4a-07991a9452ab.md')


def make_line(now, state):
    updated = datetime.fromisoformat(state['updated_at'])
    age_minutes = (now - updated).total_seconds() / 60
    stale = age_minutes > 65
    status = '卡住' if stale else state.get('status', '进行中')
    detail = ('本小时缺少新的执行状态，最后更新' + updated.strftime('%m-%d %H:%M') + '；' if stale else '')
    detail += state['last_done']
    line = (f'- {now:%Y-%m-%d %H}:00 [{status}] {detail}；'
            f'下一小时：{state["next"]}；产物：{state["artifact"]}')
    if now.minute:
        line += f'（实际补写{now:%H:%M}，不冒充准点执行）'
    return line + f' <!-- gamelab-hour-{now:%Y%m%d%H} -->\n'


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--preview', action='store_true')
    args = ap.parse_args()
    now = datetime.now().astimezone()
    if not (now.hour >= 21 or now.hour < 9 or (now.hour == 9 and now.minute < 30)):
        return
    state = json.loads(STATE.read_text(encoding='utf-8-sig'))
    line = make_line(now, state)
    if args.preview:
        print(line.strip())
        return
    marker = f'<!-- gamelab-hour-{now:%Y%m%d%H} -->'
    existing = REPORT.read_text(encoding='utf-8-sig') if REPORT.exists() else ''
    if marker in existing:
        return
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open('ab') as handle:
        handle.write(line.encode('utf-8'))


if __name__ == '__main__':
    main()
