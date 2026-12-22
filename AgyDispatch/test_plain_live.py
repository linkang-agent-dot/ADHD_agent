"""Harmless acceptance against two explicitly owned ordinary agy test windows.

Never run against the user's window. User PID113620 is hard-denied here.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import time

from common import ROOT, atomic_json
from plain_console import Console, INPUT, KEY, helper, process_birth
from send_plain import queue_task, jsonl, conversation_map, transcript, turn_state


def partial(pid, text):
    console = Console(pid)
    try:
        units = text.encode('utf-16-le')
        records = (INPUT * len(units))()
        for i in range(len(units) // 2):
            char = chr(int.from_bytes(units[i * 2:i * 2 + 2], 'little'))
            for up in range(2):
                records[i * 2 + up].type = 1
                records[i * 2 + up].event.key = KEY(not up, 1, 8 if char == '\b' else 0, 14 if char == '\b' else 0, char, 0)
        n = W.DWORD()
        assert console.k.WriteConsoleInputW(console.input, records, len(records), C.byref(n))
        assert n.value == len(records)
    finally:
        console.close()


def wait_for(check, description, timeout=200):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = check()
        if value:
            return value
        time.sleep(0.5)
    raise AssertionError(description)


def delivered(pid, task):
    p = ROOT / 'delivered' / f'plain-{pid}' / (task['id'] + '.json')
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--classic', type=int, required=True)
    parser.add_argument('--wt', type=int, required=True)
    args = parser.parse_args()
    assert len({args.classic, args.wt, 113620, 156080, 162324}) == 5, '只许用独立自测窗口'
    owned = json.loads((ROOT / 'evidence' / 'plain_owned_test_pids.json').read_text(encoding='utf-8'))
    for pid in [args.classic, args.wt]:
        assert owned[str(pid)] == process_birth(pid), '目标不是本轮创建的测试窗口'
    out = ROOT / 'evidence' / ('plain-live-' + datetime.now().strftime('%Y%m%d-%H%M%S'))
    out.mkdir()
    checks = {}
    watchlog = (out / 'watch.txt').open('w', encoding='utf-8')
    watcher = subprocess.Popen([sys.executable, '-X', 'utf8', '-u', str(ROOT / 'watch.py'),
                                f'plain-{args.classic}', f'plain-{args.wt}', '--interval', '0.2'],
                               stdout=watchlog, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        pid = args.classic
        assert helper(pid)['input_empty']
        partial(pid, 'USER_DRAFT_SENTINEL')
        wait_for(lambda: not helper(pid)['input_empty'], 'draft未显示', 10)
        taskpath = out / 'draft-protection.md'
        taskpath.write_text('只回复 DRAFT_RELEASE_OK，不做其他操作。', encoding='utf-8')
        task = queue_task(pid, taskpath)
        time.sleep(3)
        snap = helper(pid)
        checks['draft_preserved_and_queued'] = (any('USER_DRAFT_SENTINEL' in x for x in snap['lines'])
            and (ROOT / 'inbox' / f'plain-{pid}' / (task['id'] + '.json')).exists())
        assert checks['draft_preserved_and_queued']
        atomic_json(out / 'draft_console.json', snap)
        partial(pid, '\b' * len('USER_DRAFT_SENTINEL'))
        reply = wait_for(lambda: delivered(pid, task), '清空草稿后未处理队列')
        checks['draft_release_completed'] = 'DRAFT_RELEASE_OK' in reply['reply']
        assert checks['draft_release_completed']
        # Busy queue: first turn deliberately performs a harmless timed wait.
        p1, p2 = out / 'busy.md', out / 'after-busy.md'
        p1.write_text('本轮只执行一次 PowerShell 的 Start-Sleep -Seconds 15，等命令结束后回复 BUSY_DONE；不要做其他操作。', encoding='utf-8')
        p2.write_text('只回复 FIFO_AFTER_BUSY，不做其他操作。', encoding='utf-8')
        first = queue_task(pid, p1)
        def busy():
            a = conversation_map().get(pid) or {}
            return turn_state(jsonl(transcript(a['conversationId']))) == 'busy' if a.get('conversationId') else False
        wait_for(busy, '未观察到真实busy', 50)
        second = queue_task(pid, p2)
        time.sleep(2)
        checks['busy_queue_not_injected'] = (ROOT / 'inbox' / f'plain-{pid}' / (second['id'] + '.json')).exists()
        assert checks['busy_queue_not_injected']
        a = wait_for(lambda: delivered(pid, first), 'busy任务未回报')
        b = wait_for(lambda: delivered(pid, second), 'busy后的任务未回报')
        checks['fifo_completed'] = ('BUSY_DONE' in a['reply'] and 'FIFO_AFTER_BUSY' in b['reply']
                                    and b['inject_attempt_at'] >= a['completed_at'])
        assert checks['fifo_completed']
        # Native Windows Terminal, same transport and ordinary TUI, not ACP.
        wtpath = out / 'wt-task.md'
        wtpath.write_text('只回复 WINDOWS_TERMINAL_PONG，不做其他操作。', encoding='utf-8')
        snap = helper(args.wt)
        assert snap['title'] == 'AgyDispatch-WT-Plain-Test'
        atomic_json(out / 'wt_console_before.json', snap)
        wt_task = queue_task(args.wt, wtpath)
        wt_reply = wait_for(lambda: delivered(args.wt, wt_task), 'WT未收到普通窗口派单并回报')
        checks['windows_terminal_completed'] = 'WINDOWS_TERMINAL_PONG' in wt_reply['reply']
        assert checks['windows_terminal_completed']
        time.sleep(1)
        text = (out / 'watch.txt').read_text(encoding='utf-8')
        checks['watch_completed'] = '[完成]' in text and 'WINDOWS_TERMINAL_PONG' in text and 'FIFO_AFTER_BUSY' in text
        assert checks['watch_completed']
        atomic_json(out / 'result.json', {'pass': True, 'checks': checks, 'classic':pid,'wt':args.wt,
                                         'protected_user_pid':113620,'user_window_injections':0})
        print(json.dumps({'pass':True,'checks':checks,'evidence':str(out)},ensure_ascii=False))
    except Exception as error:
        atomic_json(out / 'result.json', {'pass':False,'checks':checks,'error':str(error)})
        raise
    finally:
        watcher.terminate()
        watcher.wait(timeout=10)
        watchlog.close()


if __name__ == '__main__':
    main()
