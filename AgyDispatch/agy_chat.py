"""Interactive local ACP terminal with a durable leader inbox."""
import argparse
from collections import deque
from contextlib import nullcontext
import datetime
import json
import os
from pathlib import Path
import queue
import signal
import sys
import threading
import time
import uuid

from acp_client import AcpClient, AcpError
from common import ROOT, SessionLease, atomic_json, locate_agy, prepare_dirs, session_name


class StopRequested(Exception):
    pass


def stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


class UserInput:
    def __init__(self):
        self.turns = queue.Queue()
        self.controls = queue.Queue()
        self.prompt_session = None
        self.last_activity = time.monotonic()
        self.patch_context = nullcontext()
        if sys.stdin.isatty() and sys.stdout.isatty():
            try:
                from prompt_toolkit import PromptSession
                from prompt_toolkit.patch_stdout import patch_stdout
                self.prompt_session = PromptSession()
                self.patch_context = patch_stdout(raw=True)
            except ImportError:
                pass

    def start(self):
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while True:
            try:
                if self.prompt_session:
                    text = self.prompt_session.prompt('你> ')
                else:
                    if sys.stdin.isatty():
                        print('你> ', end='', flush=True)
                    text = sys.stdin.readline()
                    if text == '':
                        self.controls.put('/quit')
                        return
            except EOFError:
                self.controls.put('/quit')
                return
            except KeyboardInterrupt:
                self.controls.put('/cancel')
                continue
            text = text.strip()
            self.last_activity = time.monotonic()
            if not text:
                continue
            if text.split()[0] in {'/quit', '/exit', '/cancel', '/allow', '/deny', '/permission', '/status', '/help'}:
                self.controls.put(text)
                if text in {'/quit', '/exit'}:
                    return
            else:
                self.turns.put(text)

    def typing(self):
        return bool(self.prompt_session and self.prompt_session.default_buffer.text)


class Chat:
    def __init__(self, args):
        self.args = args
        prepare_dirs()
        self.name = session_name(args.session)
        self.lease = SessionLease(self.name)
        self.state_path = ROOT / 'sessions' / (self.name + '.json')
        self.previous = json.loads(self.state_path.read_text(encoding='utf-8')) if self.state_path.is_file() else {}
        if args.resume and not self.previous.get('session_id'):
            self.lease.close()
            raise ValueError(f'会话 {self.name} 没有可恢复的 agy 会话ID')
        if not args.resume and self.previous:
            self.lease.close()
            raise ValueError(f'会话 {self.name} 已存在；用 --resume {self.name}，或换一个新名字')
        self.cwd = str(Path(args.cwd or (self.previous.get('cwd') if args.resume else None) or os.getcwd()).resolve())
        if not Path(self.cwd).is_dir():
            self.lease.close()
            raise ValueError('工作目录不存在: ' + self.cwd)
        self.input = UserInput()
        self.dispatches = queue.Queue()
        self.stopping = threading.Event()
        self.pending_permissions = deque()
        self.client = None
        self.reply = ''
        self.tools_seen = set()
        self.turn = None
        self.last_heartbeat = 0
        self.memory_alerted = False
        self.phase = 'starting'
        self.state = {**self.previous, 'name': self.name, 'cwd': self.cwd, 'pid': os.getpid(),
                      'active': True, 'heartbeat': time.time(), 'phase': self.phase, 'started_at': stamp(),
                      'skip_permissions': args.dangerously_skip_permissions}
        self.report_path = ROOT / 'reports' / (self.name + '.md')
        self.journal = (ROOT / 'logs' / (self.name + '.jsonl')).open('a', encoding='utf-8')
        self.trace = (ROOT / 'logs' / (self.name + '.protocol.' + uuid.uuid4().hex[:8] + '.jsonl')).open('a', encoding='utf-8') if args.trace_protocol else None
        for directory in ['inbox', 'processing', 'delivered', 'failed']:
            (ROOT / directory / self.name).mkdir(exist_ok=True)
        self._recover_processing()
        self.persist()

    def record(self, event, **values):
        self.journal.write(json.dumps({'at': stamp(), 'event': event, **values}, ensure_ascii=False) + '\n')
        self.journal.flush()

    def report(self, status, message):
        message = ' '.join(message.split())
        with self.report_path.open('a', encoding='utf-8') as handle:
            handle.write(f'- {datetime.datetime.now():%Y-%m-%d %H:%M} [{status}] {message}\n')

    def _recover_processing(self):
        # Never replay an uncertain tool-using task automatically after a crash.
        for path in sorted((ROOT / 'processing' / self.name).glob('*.md')):
            prior = self.previous.get('in_flight', {})
            completed = prior.get('file') == path.name and prior.get('status') == 'completed'
            directory = 'delivered' if completed else 'failed'
            target = ROOT / directory / self.name / path.name
            if target.exists():
                target = target.with_name(target.stem + '-' + uuid.uuid4().hex[:8] + '.md')
            os.replace(path, target)
            if not completed:
                self.report('阻塞', f'上次任务 {path.name} 结果不确定，保留在 {target}，未自动重发')
                print(f'⚠ 上次在途任务保留在 failed：{path.name}；结果不确定，未自动重跑。', flush=True)
        self.state.pop('in_flight', None)

    def persist(self):
        self.state.update(phase=self.phase, heartbeat=time.time())
        atomic_json(self.state_path, self.state)
        self.last_heartbeat = time.monotonic()

    def scan_inbox(self):
        observed, queued = {}, set()
        directory = ROOT / 'inbox' / self.name
        while not self.stopping.wait(0.2):
            for path in sorted(directory.glob('*.md')):
                if path.name in queued:
                    continue
                try:
                    info = path.stat()
                    fingerprint = (info.st_size, info.st_mtime_ns)
                except OSError:
                    continue
                if observed.get(path.name) == fingerprint:
                    self.dispatches.put(path)
                    queued.add(path.name)
                else:
                    observed[path.name] = fingerprint

    def update(self, update):
        kind = update.get('sessionUpdate')
        if kind == 'agent_message_chunk':
            content = update.get('content', {})
            if content.get('type') == 'text':
                text = content.get('text', '')
                self.reply += text
                print(text, end='', flush=True)
        elif kind in {'tool_call', 'tool_call_update'}:
            key = (update.get('toolCallId'), update.get('status'))
            if key not in self.tools_seen:
                self.tools_seen.add(key)
                title = str(update.get('title') or update.get('name') or update.get('kind') or 'tool')
                status = update.get('status', '')
                print(f'\n[工具 {status}] {title[:400]}', flush=True)
                self.record('tool', tool_id=key[0], status=status, title=title)

    def server_request(self, message):
        if message.get('method') != 'session/request_permission':
            self.client.respond(message['id'], error={'code': -32601, 'message': 'Client does not provide filesystem or terminal RPCs'})
            return
        options = message.get('params', {}).get('options', [])
        if self.args.dangerously_skip_permissions:
            option = next((x for x in options if x.get('kind') == 'allow_once'), None)
            self.answer_permission(message, option)
        else:
            self.pending_permissions.append(message)
            if len(self.pending_permissions) == 1:
                self.show_permission()

    def show_permission(self):
        message = self.pending_permissions[0]
        params = message.get('params', {})
        title = params.get('toolCall', {}).get('title', '工具权限')
        print(f'\n[等待权限] {title}\n输入 /allow 允许一次，/deny 拒绝；也可 /permission <序号>：', flush=True)
        for i, option in enumerate(params.get('options', []), 1):
            print(f"  {i}. {option.get('name')} ({option.get('kind')})", flush=True)
        self.report('阻塞', f'等待用户权限: {title}')

    def answer_permission(self, message, option):
        outcome = {'outcome': 'selected', 'optionId': option['optionId']} if option else {'outcome': 'cancelled'}
        self.client.respond(message['id'], {'outcome': outcome})
        self.record('permission', option=option, title=message.get('params', {}).get('toolCall', {}).get('title'))

    def pump(self):
        if self.stopping.is_set():
            raise StopRequested()
        while True:
            try:
                command = self.input.controls.get_nowait()
            except queue.Empty:
                break
            verb = command.split()[0]
            if verb in {'/quit', '/exit'}:
                self.stopping.set()
                raise StopRequested()
            if verb == '/cancel':
                if self.phase == 'busy' and self.client:
                    self.client.notify('session/cancel', {'sessionId': self.state['session_id']})
                    print('\n[取消] 已请求停止当前轮；等待 agy 返回。/quit 可立即结束进程树。', flush=True)
                else:
                    print('\n[取消] 当前没有执行中的一轮。', flush=True)
            elif verb in {'/allow', '/deny', '/permission'}:
                if not self.pending_permissions:
                    print('\n当前没有待处理权限请求。', flush=True)
                    continue
                message = self.pending_permissions[0]
                options = message.get('params', {}).get('options', [])
                if verb == '/permission':
                    try:
                        choice = int(command.split()[1])
                        if not 1 <= choice <= len(options):
                            raise ValueError()
                        selected = options[choice - 1]
                    except (ValueError, IndexError):
                        print('请输入 /permission 后加有效序号。', flush=True)
                        continue
                else:
                    kind = 'allow_once' if verb == '/allow' else 'reject_once'
                    selected = next((x for x in options if x.get('kind') == kind), None)
                self.pending_permissions.popleft()
                self.answer_permission(message, selected)
                if self.pending_permissions:
                    self.show_permission()
            elif verb == '/status':
                print(f'\n[状态] {self.name} phase={self.phase} 用户队列={self.input.turns.qsize()} 派单队列={self.dispatches.qsize()}', flush=True)
            elif verb == '/help':
                print('\n/quit 退出并清理进程树；/cancel 取消当前轮；/status 看队列；/allow、/deny 处理权限。输入文字按回车即排队，用户消息优先于待执行派单。', flush=True)
        if time.monotonic() - self.last_heartbeat >= 2:
            self.persist()
            if self.client:
                size = self.client.guard.private_bytes()
                if size > self.args.memory_warning_gb * 1024**3 and not self.memory_alerted:
                    text = f'agy 进程树私有内存 {size / 1024**3:.2f} GiB，超过 {self.args.memory_warning_gb:g} GiB；可用 /quit 结束'
                    print('\n⚠ ' + text, flush=True)
                    self.report('阻塞', text)
                    self.record('memory_warning', private_bytes=size)
                    self.memory_alerted = True
                elif size < self.args.memory_warning_gb * 1024**3 * 0.9:
                    self.memory_alerted = False

    def stderr(self, text):
        self.record('stderr', text=text[:8000])
        if 'error' in text.lower() or 'fatal' in text.lower():
            print('\n[agy] ' + text[:500], flush=True)

    def connect(self):
        self.client = AcpClient(locate_agy(self.args.agy), self.cwd, self.args.dangerously_skip_permissions,
                                self.update, self.server_request, self.stderr, self.trace)
        self.state['agy_pid'] = self.client.process.pid
        self.persist()
        capabilities = self.client.request('initialize', {'protocolVersion': 1,
            'clientInfo': {'name': 'agy-dispatch', 'version': '1.0'},
            'clientCapabilities': {'fs': {'readTextFile': False, 'writeTextFile': False}, 'terminal': False}}, self.pump)
        self.state['agent_info'] = capabilities.get('agentInfo')
        if self.args.resume:
            if not capabilities.get('agentCapabilities', {}).get('loadSession'):
                raise AcpError('当前 agy 不支持 session/load；保留原会话ID，不会悄悄新建会话')
            result = self.client.request('session/load', {'sessionId': self.previous['session_id'], 'cwd': self.cwd, 'mcpServers': []}, self.pump)
            self.state['session_id'] = self.previous['session_id']
            self.record('session_resumed', session_id=self.state['session_id'])
        else:
            result = self.client.request('session/new', {'cwd': self.cwd, 'mcpServers': []}, self.pump)
            self.state['session_id'] = result['sessionId']
            self.record('session_created', session_id=self.state['session_id'])
        self.reply = ''  # session/load can replay historical chunks; they are not a new reply.
        self.phase = 'idle'
        self.persist()
        model = result.get('models', {}).get('currentModelId', '沿用 agy 会话设置')
        print(f"\n[就绪] {self.name} | agy={self.state['session_id']} | 模型={model}\n工作目录: {self.cwd}\n权限: {'自动允许' if self.args.dangerously_skip_permissions else '逐次询问'} | /help 查看命令\n派单目录: {ROOT / 'inbox' / self.name}", flush=True)
        self.report('已提交', f"窗口就绪，会话ID={self.state['session_id']}，cwd={self.cwd}")

    def run_turn(self, source, text, path=None):
        self.reply = ''
        self.tools_seen.clear()
        self.turn = {'id': uuid.uuid4().hex, 'source': source, 'file': path.name if path else None, 'status': 'running'}
        self.state['in_flight'] = self.turn.copy()
        self.phase = 'busy'
        self.persist()
        self.record('turn_start', **self.turn, text=text)
        self.report('进行中', f"{source}: {path.name if path else text[:100]}")
        print(f'\n[用户消息] {text}\nagy> ' if source == 'user' else f'\n📥 leader 派单: {path.name}\nagy> ', end='', flush=True)
        try:
            result = self.client.request('session/prompt', {'sessionId': self.state['session_id'],
                    'prompt': [{'type': 'text', 'text': text}]}, self.pump, timeout=self.args.turn_timeout)
            reason = result.get('stopReason', 'unknown')
            print(f'\n[本轮结束: {reason}]', flush=True)
            self.pending_permissions.clear()
            successful = reason == 'end_turn'
            status = '完成' if successful else '阻塞'
            summary = ' '.join(self.reply.split())[-1800:] or f'没有正文；stopReason={reason}'
            self.report(status, f"{source}{':' + path.name if path else ''} {summary}")
            self.record('turn_end', **self.turn, stop_reason=reason, reply=self.reply, result=result)
            self.state['in_flight']['status'] = 'completed' if successful else 'interrupted'
            self.persist()
            if path:
                target = ROOT / ('delivered' if successful else 'failed') / self.name / path.name
                os.replace(path, target)
            self.state.pop('in_flight', None)
            self.turn = None
            self.phase = 'idle'
            self.persist()
        except Exception:
            self.record('turn_interrupted', **self.turn, partial_reply=self.reply)
            raise

    def run(self):
        self.input.start()
        threading.Thread(target=self.scan_inbox, daemon=True).start()
        self.connect()
        while True:
            self.pump()
            self.client.poll(0.05)
            if self.client.process.poll() is not None:
                raise AcpError('agy 子进程在空闲时退出')
            try:
                text = self.input.turns.get_nowait()
            except queue.Empty:
                text = None
            if text is not None:
                self.run_turn('user', text)
                continue
            # Give a just-entered/partially typed user message priority at the next turn boundary.
            if self.input.typing() or time.monotonic() - self.input.last_activity < 0.25:
                continue
            try:
                path = self.dispatches.get_nowait()
            except queue.Empty:
                continue
            if not path.is_file():
                continue
            text = path.read_text(encoding='utf-8-sig')
            claimed = ROOT / 'processing' / self.name / path.name
            os.replace(path, claimed)
            self.run_turn('leader', text, claimed)

    def close(self):
        self.stopping.set()
        if self.client:
            self.client.close()
        self.phase = 'closed'
        self.state['active'] = False
        self.state['closed_at'] = stamp()
        self.persist()
        self.record('closed', child_exit=self.client.process.returncode if self.client else None)
        self.report('已提交', '窗口已退出，agy 进程树已结束；会话ID与未确定的在途任务仍保留')
        self.journal.close()
        if self.trace:
            self.trace.close()
        self.lease.close()
        print('\n[退出] agy 进程树已清理，会话可用 --resume 恢复。', flush=True)


def arguments():
    parser = argparse.ArgumentParser(description='Agy 多轮对话窗口 + leader 本地派单')
    parser.add_argument('--session', help='窗口会话名；默认自动生成')
    parser.add_argument('--resume', nargs='?', const='__last__', help='恢复指定会话，不填名称时恢复最近的会话')
    parser.add_argument('--cwd', help='agy 工作目录；恢复时默认沿用保存的目录')
    parser.add_argument('--agy', help='现有 agy.exe 路径')
    parser.add_argument('--dangerously-skip-permissions', action=argparse.BooleanOptionalAction, default=True,
                        help='默认自动允许；--no-dangerously-skip-permissions 开启逐次权限询问')
    parser.add_argument('--turn-timeout', type=float, default=0, help='单轮超时秒数；默认0=不限制，退出始终清理进程树')
    parser.add_argument('--memory-warning-gb', type=float, default=8, help='进程树私有内存告警阈值，默认8GiB')
    parser.add_argument('--trace-protocol', action='store_true', help='额外保存本地ACP原始报文，用于诊断')
    args = parser.parse_args()
    if args.memory_warning_gb <= 0 or args.turn_timeout < 0:
        parser.error('内存阈值必须为正，超时不能为负')
    if args.resume:
        if args.resume == '__last__':
            states = sorted((ROOT / 'sessions').glob('*.json'), key=lambda p: p.stat().st_mtime, reverse=True)
            if not states:
                parser.error('没有可恢复的会话')
            args.resume = states[0].stem
        if args.session and args.session != args.resume:
            parser.error('--session 与 --resume 名称必须一致')
        args.session = args.resume
    args.session = args.session or ('gemini-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:4])
    return args


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    chat = None
    exit_code = 0
    try:
        chat = Chat(arguments())
        for sig in [signal.SIGINT, signal.SIGTERM]:
            signal.signal(sig, lambda *_: chat.stopping.set())
        with chat.input.patch_context:
            try:
                chat.run()
            except (StopRequested, KeyboardInterrupt):
                pass
    except Exception as exc:
        exit_code = 1
        print(f'\n[错误] {exc}', file=sys.stderr, flush=True)
        if chat:
            chat.report('阻塞', str(exc))
    finally:
        if chat:
            chat.close()
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
