"""Watch a shared handoff JSON and resume one existing Codex task, once.

No game, editor, server or source mutations. Uses the official `codex queue`.
Example: --coord handoff.json --thread UUID --out-dir E:/case/watch
Create <out-dir>/cancel to cancel. The timeout also resumes the task to reassess.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


def now():
    return datetime.now(timezone.utc).isoformat()


def event(data, thread):
    for key in ('review_video', 'acceptance_video', 'recording'):
        value = data.get(key)
        if isinstance(value, dict):
            value = value.get('path') or value.get('review_video')
        if isinstance(value, str):
            p = Path(value)
            if p.suffix.lower() == '.mp4' and p.is_file() and p.stat().st_size > 1024:
                return {'type': 'video_ready', 'path': str(p)}
    for key in ('handoff_to', 'current_owner'):
        if data.get(key) == thread:
            return {'type': 'window_handoff', 'field': key, 'value': thread}
    return None


def save(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(path)


def notify(thread, coord, reason):
    js = Path(os.environ.get('APPDATA', '')) / 'npm/node_modules/@openai/codex/bin/codex.js'
    cmd = [shutil.which('node') or 'node', str(js)] if js.is_file() else [shutil.which('codex') or 'codex']
    message = ('[现有任务自动续接，不是新的用户需求] 用户授权的Unity皮肤接入/录屏验收仍待收口。'
               '共享交接监听条件触发：' + json.dumps(reason, ensure_ascii=False) +
               '。先重新读取当前交接文件 ' + str(coord) +
               '，按最新窗口归属继续；视频需复看、解码并对齐steps/服务端证据，不能凭路径声称通过。'
               '若只是超时，实查当前owner再推进，不抢Play。若用户后来取消/替换了此任务，以用户最新指令为准。')
    r = subprocess.run(cmd + ['queue', '--thread', thread, '--message', message],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    return {'exit_code': r.returncode, 'output': (r.stdout + r.stderr)[-800:]}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--coord', type=Path, required=True)
    ap.add_argument('--thread', required=True)
    ap.add_argument('--out-dir', type=Path, required=True)
    ap.add_argument('--timeout-seconds', type=int, default=5400)
    ap.add_argument('--poll-seconds', type=int, default=10)
    ap.add_argument('--check-once', action='store_true', help='Read-only probe; never queues a message')
    args = ap.parse_args()
    if args.poll_seconds < 2 or args.timeout_seconds < 1:
        ap.error('poll must be >=2 seconds, timeout >=1')
    data = json.loads(args.coord.read_text(encoding='utf-8-sig'))
    if args.check_once:
        print(json.dumps({'event': event(data, args.thread), 'would_notify': bool(event(data, args.thread))}, ensure_ascii=False))
        return
    args.out_dir.mkdir(parents=True, exist_ok=True)
    status_file = args.out_dir / 'watch_status.json'
    if status_file.exists():
        old = json.loads(status_file.read_text(encoding='utf-8'))
        if old.get('state') == 'watching' and time.time() - status_file.stat().st_mtime < 120:
            raise SystemExit('Another fresh watcher already owns this output directory')
    start = time.monotonic()
    state = {'state': 'watching', 'pid': os.getpid(), 'started_at': now(), 'coord': str(args.coord), 'thread': args.thread}
    save(status_file, state)
    print(json.dumps(state, ensure_ascii=False), flush=True)
    while True:
        if (args.out_dir / 'cancel').exists():
            state.update(state='cancelled', stopped_at=now())
            save(status_file, state)
            return
        try:
            data = json.loads(args.coord.read_text(encoding='utf-8-sig'))
            reason = event(data, args.thread)
        except (OSError, ValueError) as exc:
            reason = None
            state['last_read_error'] = type(exc).__name__
        if reason is None and time.monotonic() - start >= args.timeout_seconds:
            reason = {'type': 'timeout_reassess', 'seconds': args.timeout_seconds}
        if reason:
            result = notify(args.thread, args.coord, reason)
            state.update(state='queued' if result['exit_code'] == 0 else 'queue_failed', event=reason, queue_result=result, stopped_at=now())
            save(status_file, state)
            print(json.dumps(state, ensure_ascii=False), flush=True)
            return
        state['heartbeat_at'] = now()
        save(status_file, state)
        time.sleep(args.poll_seconds)


if __name__ == '__main__':
    main()
