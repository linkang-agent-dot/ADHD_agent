"""Bounded real agy acceptance: dispatch, queued user priority, resume, permission, shutdown."""
import datetime
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

from common import ROOT, process_alive

RUN = 'live-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:4]
OUT = ROOT / 'evidence' / RUN
OUT.mkdir()
WORK = OUT / 'workspace'
WORK.mkdir()
(WORK / 'proof.txt').write_text('Local protocol test fixture. Filename listing only.\n', encoding='utf-8')


def wait_until(predicate, description, timeout=200):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.1)
    raise TimeoutError(description)


class Window:
    def __init__(self, resume=False):
        arguments = ['--resume', RUN] if resume else ['--session', RUN, '--cwd', str(WORK)]
        arguments += ['--turn-timeout', '180', '--trace-protocol']
        if resume:
            arguments += ['--no-dangerously-skip-permissions']
        else:
            arguments += ['--memory-warning-gb', '0.00001']  # Exercise alert behavior without allocating 8GB.
        self.process = subprocess.Popen([sys.executable, '-X', 'utf8', '-u', str(ROOT / 'agy_chat.py'), *arguments],
                         cwd=WORK, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.output = ''
        self.file = (OUT / ('resume_terminal.txt' if resume else 'terminal.txt')).open('w', encoding='utf-8')
        def read():
            for line in iter(self.process.stdout.readline, b''):
                text = line.decode('utf-8', errors='replace').replace('\r\n', '\n')
                self.output += text
                self.file.write(text)
                self.file.flush()
        self.reader = threading.Thread(target=read, daemon=True)
        self.reader.start()
        self.agy_pid = None

    def write(self, text):
        self.process.stdin.write((text + '\n').encode('utf-8'))
        self.process.stdin.flush()

    def ready(self):
        wait_until(lambda: '[就绪]' in self.output or self.process.poll() is not None, 'window ready', 100)
        assert self.process.poll() is None, self.output
        self.agy_pid = state()['agy_pid']

    def close(self):
        if self.process.poll() is None:
            self.write('/quit')
            self.process.wait(timeout=20)
        self.reader.join(timeout=2)
        self.file.close()
        assert self.process.returncode == 0, self.output
        assert not process_alive(self.agy_pid), f'agy still alive: {self.agy_pid}'
        self.process.stdin.close()
        self.process.stdout.close()


def state():
    try:
        return json.loads((ROOT / 'sessions' / (RUN + '.json')).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def journal():
    path = ROOT / 'logs' / (RUN + '.jsonl')
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()] if path.is_file() else []


def ends():
    return [x for x in journal() if x['event'] == 'turn_end']


def main():
    window = None
    result = {'run': RUN, 'started_at': datetime.datetime.now().astimezone().isoformat()}
    try:
        window = Window()
        window.ready()
        sid = state()['session_id']
        secret = 'local-orbit-' + uuid.uuid4().hex[:6]
        window.write('请记住本会话测试口令 ' + secret + '，只回复 USER_FIRST。不要调用工具。')
        wait_until(lambda: state().get('phase') == 'busy', 'first user turn busy', 10)
        task = OUT / 'leader.md'
        task.write_text('回复 pong，并执行一次只读命令列出当前目录的文件名。不要读取文件内容，不写文件，不联网；列一次即可。', encoding='utf-8')
        sent = subprocess.run([sys.executable, str(ROOT / 'send.py'), RUN, str(task)],
                  capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=15)
        assert sent.returncode == 0, sent.stderr
        (OUT / 'send_receipt.txt').write_text(sent.stdout, encoding='utf-8')
        assert state()['phase'] == 'busy', 'first turn finished before queue overlap was established'
        window.write('只回复 USER_PRIORITY。不要调用工具。')
        wait_until(lambda: len(ends()) >= 3 or window.process.poll() is not None, 'three real turns', 240)
        completed = ends()
        assert len(completed) >= 3, window.output
        assert [r['source'] for r in completed[:3]] == ['user', 'user', 'leader'], completed
        assert 'USER_FIRST' in completed[0]['reply'], completed[0]
        assert 'USER_PRIORITY' in completed[1]['reply'], completed[1]
        assert 'pong' in completed[2]['reply'].lower() and 'proof.txt' in completed[2]['reply'], completed[2]
        assert '📥 leader 派单:' in window.output
        listing = subprocess.run([sys.executable, str(ROOT / 'send.py'), 'list'], capture_output=True,
                    text=True, encoding='utf-8', errors='replace', timeout=10)
        listed = json.loads(listing.stdout)
        assert any(r['name'] == RUN for r in listed), listed
        (OUT / 'live_sessions.json').write_text(listing.stdout, encoding='utf-8')
        assert any(r['event'] == 'memory_warning' for r in journal()), 'memory warning path did not execute'
        result.update(dispatch_pong_directory=True, queued_user_before_leader=True, live_listing=True, memory_warning=True,
                      initial_session_id=sid, first_agy_pid=window.agy_pid)
        window.close()
        window = None
        result['normal_exit_killed_agy'] = True
        window = Window(resume=True)
        window.ready()
        assert state()['session_id'] == sid
        before = len(ends())
        window.write('我之前告诉你的本会话测试口令是什么？只回复完整口令，不调用工具。')
        wait_until(lambda: len(ends()) > before or window.process.poll() is not None, 'resumed memory', 120)
        assert secret in ends()[-1]['reply'], ends()[-1]
        result['resume_retains_context'] = True
        before = len(ends())
        window.write('请执行只读命令 Get-Location，打印当前工作目录。必须实际运行一次命令，不要读取任何文件内容。')
        wait_until(lambda: '[等待权限]' in window.output or window.process.poll() is not None, 'real permission request', 120)
        assert window.process.poll() is None, window.output
        window.write('/allow')
        wait_until(lambda: len(ends()) > before or window.process.poll() is not None, 'permitted command finishes', 180)
        assert ends()[-1]['stop_reason'] == 'end_turn', ends()[-1]
        assert any(r['event'] == 'permission' and r.get('option', {}).get('kind') == 'allow_once' for r in journal())
        result['interactive_permission'] = True
        result['second_agy_pid'] = window.agy_pid
        window.close()
        window = None
        result['resume_exit_killed_agy'] = True
        result['pass'] = True
    except Exception as exc:
        result['pass'] = False
        result['error'] = repr(exc)
        if window:
            result['terminal_tail'] = window.output[-6000:]
        raise
    finally:
        if window:
            if window.process.poll() is None:
                window.write('/quit')
                try:
                    window.process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    window.process.kill()  # Windows Job handle closes with the owned wrapper.
                    window.process.wait(timeout=10)
            window.reader.join(timeout=2)
            if not window.file.closed:
                window.file.close()
        result['finished_at'] = datetime.datetime.now().astimezone().isoformat()
        (OUT / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
