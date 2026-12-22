"""Bounded real ACP probe; only uses the isolated probe_workspace."""
import json
from pathlib import Path
import queue
import threading
import time

from process_guard import ProcessGuard

ROOT = Path(__file__).resolve().parent
AGY = Path.home() / 'AppData/Local/Microsoft/WinGet/Packages/Google.AntigravityCLI_Microsoft.Winget.Source_8wekyb3d8bbwe/agy.exe'


def main():
    guard = ProcessGuard([str(AGY), 'acp', '--disable-telemetry'], str(ROOT / 'evidence/probe_workspace'))
    p = guard.process
    inbox = queue.Queue()
    trace = (ROOT / 'evidence/acp_probe.jsonl').open('a', encoding='utf-8')

    def log(direction, value):
        trace.write(json.dumps({'at': time.time(), 'direction': direction, 'message': value}, ensure_ascii=False) + '\n')
        trace.flush()

    def read(pipe, direction):
        for line in iter(pipe.readline, b''):
            text = line.decode('utf-8', errors='replace').rstrip()
            try:
                value = json.loads(text)
            except ValueError:
                value = text
            log(direction, value)
            if direction == 'recv':
                inbox.put(value)
            elif text:
                print('STDERR', text[:200], flush=True)

    threading.Thread(target=read, args=(p.stdout, 'recv'), daemon=True).start()
    threading.Thread(target=read, args=(p.stderr, 'stderr'), daemon=True).start()

    def send(value):
        log('send', value)
        p.stdin.write((json.dumps(value, ensure_ascii=False) + '\n').encode('utf-8'))
        p.stdin.flush()

    def request(ident, method, params, timeout=120):
        send({'jsonrpc': '2.0', 'id': ident, 'method': method, 'params': params})
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                value = inbox.get(timeout=1)
            except queue.Empty:
                if p.poll() is not None:
                    raise RuntimeError('agy exited ' + str(p.returncode))
                continue
            if not isinstance(value, dict):
                print('NONJSON', str(value)[:200], flush=True)
                continue
            if 'method' in value and 'id' in value:
                print('SERVER_REQUEST', json.dumps(value, ensure_ascii=False)[:1800], flush=True)
                if value['method'] == 'session/request_permission':
                    options = value['params']['options']
                    allow = next((x for x in options if x.get('kind') == 'allow_once'), None)
                    outcome = {'outcome': 'selected', 'optionId': allow['optionId']} if allow else {'outcome': 'cancelled'}
                    send({'jsonrpc': '2.0', 'id': value['id'], 'result': {'outcome': outcome}})
                else:
                    send({'jsonrpc': '2.0', 'id': value['id'], 'error': {'code': -32601, 'message': 'Not supported by probe'}})
            elif value.get('id') == ident:
                print('RESPONSE', method, json.dumps(value, ensure_ascii=False)[:7000], flush=True)
                if 'error' in value:
                    raise RuntimeError(value['error'])
                return value.get('result')
            else:
                update = value.get('params', {}).get('update', {})
                print('UPDATE', json.dumps(update, ensure_ascii=False)[:700], flush=True)
        raise TimeoutError(method)

    try:
        request(1, 'initialize', {'protocolVersion': 1, 'clientCapabilities':
                 {'fs': {'readTextFile': False, 'writeTextFile': False}, 'terminal': False},
                 'clientInfo': {'name': 'agy-dispatch-probe', 'version': '0.1'}})
        result = request(2, 'session/new', {'cwd': str(ROOT / 'evidence/probe_workspace'), 'mcpServers': []})
        sid = result['sessionId']
        (ROOT / 'evidence/probe_session.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        request(3, 'session/prompt', {'sessionId': sid, 'prompt': [{'type': 'text', 'text':
                '这是协议测试。请先回复 pong，然后执行只读命令列出当前工作目录的文件名。不要读取文件内容，不写文件，不联网。'}]}, 180)
        request(4, 'session/prompt', {'sessionId': sid, 'prompt': [{'type': 'text', 'text':
                '多轮测试：刚才我让你先回复的英文单词是什么？只回答这个单词。'}]}, 90)
    finally:
        guard.close()
        time.sleep(0.2)
        trace.close()
        print('CLEANUP', p.poll(), flush=True)


if __name__ == '__main__':
    main()
