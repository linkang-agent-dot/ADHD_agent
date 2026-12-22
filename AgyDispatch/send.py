"""Leader CLI: send.py SESSION FILE.md | send.py list."""
import argparse
import datetime
import json
import os
from pathlib import Path
import sys
import uuid

from common import ROOT, live_state, prepare_dirs, session_name


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('session', help='会话名，或 list')
    parser.add_argument('markdown', nargs='?', help='待派送的UTF-8 Markdown文件')
    args = parser.parse_args()
    prepare_dirs()
    if args.session == 'list' and not args.markdown:
        rows = []
        for path in sorted((ROOT / 'sessions').glob('*.json')):
            try:
                state = json.loads(path.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                continue
            if live_state(state):
                rows.append({k: state.get(k) for k in ['name', 'pid', 'agy_pid', 'phase', 'cwd', 'session_id']})
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    name = session_name(args.session)
    if not args.markdown:
        parser.error('派单需要文件路径，例如 send.py gemini-a task.md')
    source = Path(args.markdown).expanduser().resolve()
    if not source.is_file():
        parser.error(f'文件不存在: {source}')
    text = source.read_text(encoding='utf-8-sig')
    if not text.strip():
        parser.error('不能派送空文件')
    directory = ROOT / 'inbox' / name
    directory.mkdir(exist_ok=True)
    label = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '-' + uuid.uuid4().hex[:8]
    target = directory / (label + '.md')
    temporary = directory / (label + '.tmp')
    temporary.write_text(text, encoding='utf-8')
    os.replace(temporary, target)
    state_path = ROOT / 'sessions' / (name + '.json')
    try:
        alive = live_state(json.loads(state_path.read_text(encoding='utf-8')))
    except (OSError, ValueError):
        alive = False
    print(f'已派单: {target}\n状态: {"窗口运行中，空闲时接收" if alive else "窗口未运行，文件保留至下次启动/恢复"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
