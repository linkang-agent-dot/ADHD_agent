"""Minimal ACP v1 client. The chat coordinator is the only protocol writer."""
import json
import queue
import threading
import time

from process_guard import ProcessGuard


class AcpError(RuntimeError):
    pass


class AcpClient:
    def __init__(self, executable, cwd, skip_permissions, on_update, on_request, on_stderr, trace=None):
        command = [executable, 'acp', '--disable-telemetry']
        if skip_permissions:
            command.append('--dangerously-skip-permissions')
        self.guard = ProcessGuard(command, cwd)
        self.process = self.guard.process
        self.messages = queue.Queue(maxsize=2048)
        self.on_update, self.on_request, self.on_stderr = on_update, on_request, on_stderr
        self.trace = trace
        self.write_lock = threading.Lock()
        self.trace_lock = threading.Lock()
        self.next_id = 0
        self.responses = {}
        self.closed = False
        self.readers = []
        for pipe, channel in [(self.process.stdout, 'recv'), (self.process.stderr, 'stderr')]:
            thread = threading.Thread(target=self._read, args=(pipe, channel), daemon=True)
            thread.start()
            self.readers.append(thread)

    def _log(self, direction, message):
        if self.trace:
            with self.trace_lock:
                self.trace.write(json.dumps({'at': time.time(), 'direction': direction, 'message': message}, ensure_ascii=False) + '\n')
                self.trace.flush()

    def _read(self, pipe, channel):
        try:
            for line in iter(pipe.readline, b''):
                text = line.decode('utf-8', errors='replace').rstrip()
                if not text:
                    continue
                if channel == 'recv':
                    try:
                        value = json.loads(text)
                    except ValueError:
                        value = {'_non_json': text}
                else:
                    value = {'_stderr': text}
                self._log(channel, value)
                while not self.closed:
                    try:
                        self.messages.put(value, timeout=0.2)
                        break
                    except queue.Full:
                        pass
        except (OSError, ValueError):
            pass

    def send(self, message):
        self._log('send', message)
        with self.write_lock:
            self.process.stdin.write((json.dumps(message, ensure_ascii=False) + '\n').encode('utf-8'))
            self.process.stdin.flush()

    def notify(self, method, params):
        self.send({'jsonrpc': '2.0', 'method': method, 'params': params})

    def respond(self, ident, result=None, error=None):
        message = {'jsonrpc': '2.0', 'id': ident}
        message['error' if error is not None else 'result'] = error if error is not None else result
        self.send(message)

    def poll(self, timeout=0):
        try:
            message = self.messages.get(timeout=timeout)
        except queue.Empty:
            return
        if '_stderr' in message or '_non_json' in message:
            self.on_stderr(message.get('_stderr', message.get('_non_json', '')))
        elif 'method' in message:
            if 'id' in message:
                self.on_request(message)
            elif message['method'] == 'session/update':
                self.on_update(message.get('params', {}).get('update', {}))
        elif 'id' in message:
            self.responses[message['id']] = message

    def request(self, method, params, pump, timeout=120):
        self.next_id += 1
        ident = self.next_id
        self.send({'jsonrpc': '2.0', 'id': ident, 'method': method, 'params': params})
        deadline = time.monotonic() + timeout if timeout else float('inf')
        while ident not in self.responses:
            pump()
            self.poll(0.05)
            if self.process.poll() is not None:
                # Drain buffered response before declaring the process lost.
                for _ in range(self.messages.qsize()):
                    self.poll()
                if ident not in self.responses:
                    raise AcpError(f'agy 已退出，exit={self.process.returncode}')
            if time.monotonic() >= deadline:
                raise TimeoutError(f'{method} 超时；本窗口将关闭整个 agy 进程树')
        response = self.responses.pop(ident)
        if 'error' in response:
            raise AcpError(json.dumps(response['error'], ensure_ascii=False))
        return response.get('result', {})

    def close(self):
        self.closed = True
        self.guard.close()
        for thread in self.readers:
            thread.join(timeout=1)
        for pipe in [self.process.stdin, self.process.stdout, self.process.stderr]:
            pipe.close()
