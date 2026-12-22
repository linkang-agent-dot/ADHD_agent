"""send_plain.py list | send_plain.py PID FILE.md

Ordinary agy TUI dispatch, with a durable FIFO and a background transcript reader.
Does not change agy, its startup, the user's focus or CodexDispatch.
"""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

from common import ROOT, SessionLease, atomic_json, prepare_dirs
from plain_console import helper, owners, process_birth, processes

DATA = Path.home() / '.gemini' / 'antigravity-cli'


def jsonl(path):
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except OSError:
        return []
    result = []
    for line in lines:
        try:
            result.append(json.loads(line))
        except ValueError:
            pass  # An actively appended, incomplete last record is retried.
    return result


def transcript(cid):
    return DATA / 'brain' / cid / '.system_generated' / 'logs' / 'transcript.jsonl'


def final(row):
    return (row.get('type') == 'PLANNER_RESPONSE' and row.get('status') == 'DONE'
            and not row.get('tool_calls') and bool(row.get('content')))


def terminal_steps(rows):
    """Native agy may emit a text response while an async command still runs."""
    pending, completed, state = set(), [], 'unknown'
    for row in rows:
        text = row.get('content', '')
        if row.get('status') == 'RUNNING':
            tasks = re.findall(r'background task with task id:\s*(\S+)', text)
            pending.update(tasks or ['unknown-running-' + str(row.get('step_index'))])
        if row.get('type') == 'SYSTEM_MESSAGE':
            done = re.findall(r'Task id\s+"([^"]+)"\s+finished with result', text.replace('\\"', '"'))
            if done:
                pending.difference_update(done)
                state = 'busy'  # Wait for the model response to the notification.
        elif row.get('type') in ('PLANNER_RESPONSE', 'USER_INPUT', 'GENERIC'):
            state = 'busy'
            if final(row) and not pending:
                completed.append(row)
                state = 'idle'
    return completed, 'busy' if pending else state


def turn_state(rows):
    return terminal_steps(rows)[1]


def conversation_map():
    """Exact PID ownership, then cross-check the requested history/transcript."""
    history = jsonl(DATA / 'history.jsonl')
    known = {x.get('conversationId') for x in history}
    result = {}
    for lock in (DATA / 'presence').glob('*.lock'):
        cid = lock.stem
        for pid in owners(lock):
            if pid in result:
                result[pid] = None  # Ambiguous ownership is never guessed.
            else:
                result[pid] = {'conversationId': cid, 'history_seen': cid in known,
                               'transcript_exists': transcript(cid).is_file(),
                               'association': 'presence_lock_owner'}
    return result


def console_probe(pid, text=None, birth=None):
    return helper(pid, text=text, birth=birth)


def identity(row):
    return {'pid': row['pid'], 'birth': row['birth']}


def inventory():
    mapping = conversation_map()
    result = []
    for row in processes():
        association = mapping.get(row['pid']) or {}
        cid = association.get('conversationId')
        state = turn_state(jsonl(transcript(cid))) if cid else 'unknown'
        try:
            screen = console_probe(row['pid'], birth=row['birth'])
            console = {k: screen[k] for k in ['title', 'console_hwnd', 'console_visible',
                       'input_empty', 'pending_keyboard', 'screen_busy', 'reason']}
        except Exception as error:
            console = {'error': str(error), 'input_empty': False}
        result.append(dict(row, **association, transcript_state=state,
                           idle=(state == 'idle') if state != 'unknown' else None, console=console))
        if not association.get('history_seen') and not association.get('transcript_exists'):
            result[-1]['candidate_conversationId'] = cid
            result[-1]['conversationId'] = None
    return result


def append_report(pid, status, text):
    text = ' '.join(text.split())
    path = ROOT / 'reports' / f'plain-{pid}.md'
    with path.open('a', encoding='utf-8') as f:
        f.write(f'- {datetime.now():%Y-%m-%d %H:%M} [{status}] {text}\n')


def start_worker(pid, birth):
    # Atomic file lease below is authoritative; simultaneous launchers are safe.
    subprocess.Popen([sys.executable, '-X', 'utf8', '-u', str(Path(__file__)),
                      '_worker', str(pid), str(birth)], cwd=ROOT,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)


def queue_task(pid, markdown):
    source = Path(markdown).expanduser().resolve(strict=True)
    if source.suffix.lower() != '.md' or any(c in str(source) for c in '\r\n\0'):
        raise ValueError('需要一条无换行的Markdown绝对路径')
    if not source.read_text(encoding='utf-8-sig').strip():
        raise ValueError('不能派送空文件')
    row = next((x for x in processes() if x['pid'] == pid), None)
    if not row or not row['birth']:
        raise ValueError('PID不是存活的普通交互agy（排除ACP/-p等批处理）')
    name = f'plain-{pid}'
    directory = ROOT / 'inbox' / name
    directory.mkdir(exist_ok=True)
    label = datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '-' + uuid.uuid4().hex[:8]
    task = dict(identity(row), source=str(source), sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                id=label, status='queued', created_at=time.time(),
                text=f'读 {source} 并按要求执行（leader 派单）')
    atomic_json(directory / (label + '.json'), task)
    start_worker(pid, row['birth'])
    return task


def normalized(text):
    # Native agy logs double literal Windows separators on some versions.
    return text.replace('\\\\', '\\')


def matched_user(rows, text, min_step=0):
    return next((i for i, r in enumerate(rows)
                 if r.get('type') == 'USER_INPUT' and r.get('step_index', 0) >= min_step
                 and normalized(text) in normalized(r.get('content', ''))), None)


def worker(pid, birth):
    name = f'plain-{pid}'
    try:
        lease = SessionLease(name)
    except RuntimeError:
        return  # Existing watcher also handles the newly queued task.
    state_path = ROOT / 'sessions' / (name + '.json')
    state = dict(name=name, pid=os.getpid(), agy_pid=pid, target_birth=birth,
                 active=True, phase='watching', heartbeat=time.time())
    current = None
    mapping, mapping_at = {}, 0
    observed = {}
    for category in ['processing', 'delivered', 'failed']:
        (ROOT / category / name).mkdir(exist_ok=True)
    try:
        interrupted = list((ROOT / 'processing' / name).glob('*.json'))
        if len(interrupted) > 1:
            state['phase'] = 'uncertain_previous_attempt'
            append_report(pid, '阻塞', '存在多个processing记录，不自动重放；先人工核history/transcript')
            return
        if interrupted:
            current = json.loads(interrupted[0].read_text(encoding='utf-8'))
            # Resume observation ONLY; never write the pending line a second time.
            if current['birth'] != birth:
                raise RuntimeError('旧processing目标PID已复用，禁止重放')
        while process_birth(pid) == birth:
            now = time.time()
            if now - mapping_at > 3:
                mapping, mapping_at = conversation_map(), now
            association = mapping.get(pid) or {}
            cid = association.get('conversationId')
            rows = jsonl(transcript(cid)) if cid else []
            # Observe ordinary user turns too; skip historical completions on first bind.
            finals = {str(x.get('step_index')): x for x in terminal_steps(rows)[0]}
            if cid not in observed:
                observed[cid] = set(finals)
            if current and not current.get('conversationId'):
                # Exact injected line in history is authoritative, including /new.
                matches = [x for x in jsonl(DATA / 'history.jsonl')
                           if normalized(x.get('display', '')) == normalized(current['text'])
                           and x.get('timestamp', 0) >= int(current['inject_attempt_at'] * 1000) - 2000]
                ids = {x.get('conversationId') for x in matches if x.get('conversationId')}
                if len(ids) == 1:
                    current['conversationId'] = ids.pop()
                elif cid and matched_user(rows, current['text'], current.get('min_step', 0)) is not None:
                    # The first history line may lack conversationId. PID-owned
                    # presence lock + exact transcript prompt supplies the link.
                    current['conversationId'] = cid
            if current and current.get('conversationId'):
                cid = current['conversationId']
                rows = jsonl(transcript(cid))
                index = matched_user(rows, current['text'], current.get('min_step', 0))
                terminal = {r.get('step_index') for r in terminal_steps(rows)[0]}
                reply = next((r for r in rows[index + 1:] if r.get('step_index') in terminal), None) if index is not None else None
                if reply:
                    append_report(pid, '完成', f"{current['id']} {current['source']} conversationId={cid} {reply['content'][-3500:]}")
                    current.update(status='completed', completed_at=time.time(), reply=reply['content'],
                                   final_step=reply.get('step_index'))
                    atomic_json(ROOT / 'delivered' / name / (current['id'] + '.json'), current)
                    (ROOT / 'processing' / name / (current['id'] + '.json')).unlink()
                    observed.setdefault(cid, set()).add(str(reply.get('step_index')))
                    current = None
                elif now - current['inject_attempt_at'] > 120 and index is None:
                    # Native rendering could reject/truncate a line. Never blindly retry.
                    state.update(phase='awaiting_transcript_confirmation', warning='未确认接收；禁止自动重发')
            if cid and not current:
                for key, row in finals.items():
                    if key not in observed.setdefault(cid, set()):
                        append_report(pid, '完成', f"用户轮次 conversationId={cid} step={key} {row['content'][-2000:]}")
                        observed[cid].add(key)
            if current:
                state['phase'] = 'running' if current.get('conversationId') else 'awaiting_transcript_confirmation'
            else:
                tasks = sorted((ROOT / 'inbox' / name).glob('*.json'))
                if tasks:
                    task_path = tasks[0]
                    task = json.loads(task_path.read_text(encoding='utf-8'))
                    if task['birth'] != birth:
                        append_report(pid, '阻塞', '排队目标PID已复用，未注入')
                        os.replace(task_path, ROOT / 'failed' / name / task_path.name)
                        continue
                    source = Path(task['source'])
                    if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != task['sha256']:
                        append_report(pid, '阻塞', f"{task['id']} 派单源文件已改动/不存在，未注入，请重新派单")
                        os.replace(task_path, ROOT / 'failed' / name / task_path.name)
                        continue
                    screen = console_probe(pid, birth=birth)
                    busy = turn_state(rows) == 'busy' if rows else False
                    state['phase'] = 'queued_busy' if busy or screen['screen_busy'] else 'queued_input'
                    if not busy and not screen['screen_busy'] and screen['input_empty'] and not screen['pending_keyboard']:
                        # Verify again after a quiet interval; preserve the exact typed draft.
                        time.sleep(0.3)
                        task.update(status='inject_attempt_started', inject_attempt_at=time.time(),
                                    min_step=max((x.get('step_index', -1) for x in rows), default=-1) + 1)
                        processing = ROOT / 'processing' / name / task_path.name
                        os.replace(task_path, processing)
                        atomic_json(processing, task)  # durable BEFORE non-idempotent write
                        current = task
                        result = console_probe(pid, text=task['text'], birth=birth)
                        if result.get('injected'):
                            task.update(status='injected', injected_at=time.time())
                            atomic_json(processing, task)
                            append_report(pid, '已提交', f"{task['id']} 已注入一行并回车，等待transcript {task['source']}")
                        else:
                            # Helper positively guarantees it did not write any records.
                            task['status'] = 'queued'
                            atomic_json(processing, task)
                            os.replace(processing, task_path)
                            current = None
                else:
                    state['phase'] = 'idle' if turn_state(rows) == 'idle' else 'watching'
            state.update(session_id=cid, heartbeat=time.time(), current=current['id'] if current else None)
            atomic_json(state_path, state)
            time.sleep(0.6)
        if current:
            append_report(pid, '阻塞', f"{current['id']} 目标进程退出，保留processing待核，不自动重放")
    except Exception as error:
        state['error'] = str(error)
        append_report(pid, '阻塞', f'普通窗口监视器停止：{error}；processing不自动重放')
    finally:
        state.update(active=False, heartbeat=time.time())
        atomic_json(state_path, state)
        lease.close()


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    prepare_dirs()
    if len(sys.argv) == 4 and sys.argv[1] == '_worker':
        worker(int(sys.argv[2]), int(sys.argv[3]))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pid', help='普通agy PID，或 list')
    parser.add_argument('markdown', nargs='?')
    args = parser.parse_args()
    try:
        if args.pid == 'list' and not args.markdown:
            print(json.dumps(inventory(), ensure_ascii=False, indent=2))
        elif args.markdown:
            task = queue_task(int(args.pid), args.markdown)
            print(json.dumps({'queued': task['id'], 'pid': task['pid'], 'source': task['source'],
                              'report': str(ROOT / 'reports' / f"plain-{task['pid']}.md")}, ensure_ascii=False))
        else:
            parser.error('需要PID和Markdown路径，或 list')
    except Exception as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
