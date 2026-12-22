"""Send a harmless task to an already-open terminal and verify its reports/watch output."""
import argparse
import datetime
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

from common import ROOT, live_state, session_name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('session')
    args = parser.parse_args()
    name = session_name(args.session)
    state = json.loads((ROOT / 'sessions' / (name + '.json')).read_text(encoding='utf-8'))
    if not live_state(state):
        raise RuntimeError('目标窗口未运行')
    out = ROOT / 'evidence' / ('visible-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:4])
    out.mkdir()
    log = (out / 'watch_terminal.txt').open('w', encoding='utf-8')
    watch = subprocess.Popen([sys.executable, '-X', 'utf8', '-u', str(ROOT / 'watch.py'), name, '--interval', '0.2'],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    collected = []
    def read():
        for line in iter(watch.stdout.readline, b''):
            text = line.decode('utf-8', errors='replace').replace('\r\n', '\n')
            collected.append(text)
            log.write(text)
            log.flush()
    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    try:
        deadline = time.monotonic() + 10
        while not collected and time.monotonic() < deadline:
            time.sleep(0.1)
        if not collected:
            raise RuntimeError('watch未就绪')
        task = out / 'leader.md'
        task.write_text('这是窗口派单验收。请回复 pong，并实际执行一次只读命令列出当前目录的文件名；不要读文件内容，不写文件，不联网。', encoding='utf-8')
        sent = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'send.py'), name, str(task)],
                              capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=15)
        if sent.returncode:
            raise RuntimeError(sent.stderr)
        (out / 'send_receipt.txt').write_text(sent.stdout, encoding='utf-8')
        filename = Path(sent.stdout.splitlines()[0].split(': ', 1)[1]).name
        deadline = time.monotonic() + 180
        completed = None
        while time.monotonic() < deadline:
            records = [json.loads(line) for line in (ROOT / 'logs' / (name + '.jsonl')).read_text(encoding='utf-8').splitlines()]
            completed = next((r for r in records if r.get('event') == 'turn_end' and r.get('file') == filename), None)
            if completed and any('[完成]' in line and filename in line for line in collected):
                break
            time.sleep(0.2)
        assert completed and completed['stop_reason'] == 'end_turn', '派单未成功完成'
        assert 'pong' in completed['reply'].lower() and 'window-proof.txt' in completed['reply'], completed
        assert any('[完成]' in line and filename in line for line in collected), 'watch未打印完成回报'
        result = {'pass': True, 'session': name, 'session_id': state['session_id'],
                  'wrapper_pid': state['pid'], 'agy_pid': state['agy_pid'], 'dispatch_file': filename,
                  'reply': completed['reply'], 'source': '真实窗口会话journal + watch标准输出',
                  'window_left_running': True, 'finished_at': datetime.datetime.now().astimezone().isoformat()}
        (out / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
    finally:
        watch.terminate()
        watch.wait(timeout=10)
        reader.join(timeout=2)
        watch.stdout.close()
        log.close()


if __name__ == '__main__':
    main()
