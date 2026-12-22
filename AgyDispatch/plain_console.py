"""Win32 console transport. Never uses global keyboard input or changes focus.

Run inspection/injection in a short-lived helper: AttachConsole must not detach
the dispatcher's own terminal. JSON goes through pipes, never through CONOUT$.
"""
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


class COORD(C.Structure):
    _fields_ = [('X', W.SHORT), ('Y', W.SHORT)]


class RECT(C.Structure):
    _fields_ = [('Left', W.SHORT), ('Top', W.SHORT), ('Right', W.SHORT), ('Bottom', W.SHORT)]


class CSBI(C.Structure):
    _fields_ = [('size', COORD), ('cursor', COORD), ('attributes', W.WORD),
                ('window', RECT), ('maximum', COORD)]


class KEY(C.Structure):
    _fields_ = [('down', W.BOOL), ('repeat', W.WORD), ('vk', W.WORD),
                ('scan', W.WORD), ('char', W.WCHAR), ('control', W.DWORD)]


class EVENT(C.Union):
    _fields_ = [('key', KEY), ('padding', W.DWORD * 4)]


class INPUT(C.Structure):
    _fields_ = [('type', W.WORD), ('event', EVENT)]


class CHAR(C.Structure):
    _fields_ = [('char', W.WCHAR), ('attributes', W.WORD)]


def api():
    if os.name != 'nt':
        raise RuntimeError('普通控制台派送仅支持Windows')
    k = C.WinDLL('kernel32', use_last_error=True)
    u = C.WinDLL('user32', use_last_error=True)
    k.AttachConsole.argtypes = [W.DWORD]
    k.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p, W.DWORD, W.DWORD, W.HANDLE]
    k.CreateFileW.restype = W.HANDLE
    k.CloseHandle.argtypes = [W.HANDLE]
    k.GetConsoleWindow.restype = W.HWND
    k.GetConsoleTitleW.argtypes = [W.LPWSTR, W.DWORD]
    k.GetConsoleScreenBufferInfo.argtypes = [W.HANDLE, C.POINTER(CSBI)]
    k.ReadConsoleOutputCharacterW.argtypes = [W.HANDLE, W.LPWSTR, W.DWORD, COORD, C.POINTER(W.DWORD)]
    k.ReadConsoleOutputW.argtypes = [W.HANDLE, C.POINTER(CHAR), COORD, COORD, C.POINTER(RECT)]
    k.PeekConsoleInputW.argtypes = [W.HANDLE, C.POINTER(INPUT), W.DWORD, C.POINTER(W.DWORD)]
    k.WriteConsoleInputW.argtypes = [W.HANDLE, C.POINTER(INPUT), W.DWORD, C.POINTER(W.DWORD)]
    k.GetConsoleProcessList.argtypes = [C.POINTER(W.DWORD), W.DWORD]
    k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
    k.OpenProcess.restype = W.HANDLE
    k.GetProcessTimes.argtypes = [W.HANDLE] + [C.POINTER(W.FILETIME)] * 4
    u.IsWindowVisible.argtypes = [W.HWND]
    u.GetWindowTextW.argtypes = [W.HWND, W.LPWSTR, C.c_int]
    u.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
    return k, u


def process_birth(pid):
    k, _ = api()
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return None
    try:
        times = [W.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(h, *(C.byref(x) for x in times)):
            return None
        return (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
    finally:
        k.CloseHandle(h)


def plain_command(command):
    # No ACP, print/prompt batch or help/version invocations.
    return not re.search(r'(?i)(?:^|\s)(?:acp|--acp|--print|--prompt|--help|--version|-p(?:\S*)?)(?:\s|=|$)', command)


def processes():
    script = """$all=@(Get-CimInstance Win32_Process); $ids=@{}; foreach($p in $all){$ids[[int]$p.ProcessId]=$p}; $out=@(foreach($p in $all){if($p.Name -eq 'agy.exe'){[pscustomobject]@{pid=[int]$p.ProcessId;parent=[int]$p.ParentProcessId;session=[int]$p.SessionId;command=$p.CommandLine;started=$p.CreationDate.ToString('o');parent_name=$ids[[int]$p.ParentProcessId].Name;grandparent=[int]$ids[[int]$p.ParentProcessId].ParentProcessId}}}); ConvertTo-Json -InputObject $out -Compress"""
    r = subprocess.run(['powershell', '-NoProfile', '-Command', script], capture_output=True,
                       encoding='utf-8-sig', errors='replace', timeout=20,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:
        raise RuntimeError(r.stderr)
    rows = json.loads(r.stdout or '[]')
    return [dict(x, birth=process_birth(x['pid'])) for x in rows
            if x.get('command') and plain_command(x['command'])]


def owners(path):
    """Read-only Restart Manager query; never stops/restarts any process."""
    class UNIQUE(C.Structure):
        _fields_ = [('pid', W.DWORD), ('start', W.FILETIME)]
    class INFO(C.Structure):
        _fields_ = [('process', UNIQUE), ('app', W.WCHAR * 256), ('service', W.WCHAR * 64),
                    ('type', W.DWORD), ('status', W.ULONG), ('session', W.DWORD), ('restartable', W.BOOL)]
    r = C.WinDLL('rstrtmgr')
    r.RmStartSession.argtypes = [C.POINTER(W.DWORD), W.DWORD, W.LPWSTR]
    r.RmRegisterResources.argtypes = [W.DWORD, W.UINT, C.POINTER(W.LPCWSTR), W.UINT, C.c_void_p, W.UINT, C.c_void_p]
    r.RmGetList.argtypes = [W.DWORD, C.POINTER(W.UINT), C.POINTER(W.UINT), C.POINTER(INFO), C.POINTER(W.DWORD)]
    h = W.DWORD()
    if r.RmStartSession(C.byref(h), 0, C.create_unicode_buffer(33)):
        return []
    try:
        paths = (W.LPCWSTR * 1)(str(path))
        if r.RmRegisterResources(h, 1, paths, 0, None, 0, None):
            return []
        needed, n, reason = W.UINT(), W.UINT(64), W.DWORD()
        records = (INFO * 64)()
        if r.RmGetList(h, C.byref(needed), C.byref(n), records, C.byref(reason)):
            return []
        return [records[i].process.pid for i in range(n.value)]
    finally:
        r.RmEndSession(h)


def prompt_state(lines, cursor_x, cursor_y):
    """Fail closed on menus, wrapping, selections, unknown renderers and drafts."""
    if not 0 <= cursor_y < len(lines):
        return {'input_empty': False, 'reason': 'cursor_outside_view'}
    row = lines[cursor_y].rstrip()
    # Empty native agy editor: exactly '> ' (cursor column2), bordered below.
    prompt = row.lstrip()
    indent = len(row) - len(prompt)
    empty = prompt in ('>', '❯') and cursor_x == indent + 2
    below = ''.join(lines[cursor_y + 1:cursor_y + 3])
    bounded = below.count('─') >= 10 or below.count('━') >= 10
    busy = any(re.search(r'Working\.\.\.|Thinking\.\.\.|esc to interrupt|to send immediately|Press up to edit queued', x, re.I)
               for x in lines[max(0, cursor_y - 10):])
    return {'input_empty': bool(empty and bounded), 'screen_busy': busy,
            'reason': 'empty_prompt' if empty and bounded else 'draft_or_unknown_editor'}


class Console:
    def __init__(self, pid):
        self.k, self.u = api()
        self.handles = []
        # This is a disposable helper, never the caller's attached console.
        self.k.FreeConsole()
        if not self.k.AttachConsole(pid):
            raise C.WinError(C.get_last_error())
        try:
            for name, access in [('CONIN$', 0xC0000000), ('CONOUT$', 0x80000000)]:
                h = self.k.CreateFileW(name, access, 3, None, 3, 0, None)
                if h in (None, C.c_void_p(-1).value):
                    raise C.WinError(C.get_last_error())
                self.handles.append(h)
            self.input, self.output = self.handles
        except BaseException:
            self.close()
            raise

    def close(self):
        for h in self.handles:
            self.k.CloseHandle(h)
        self.handles = []
        self.k.FreeConsole()

    def snapshot(self):
        i = CSBI()
        if not self.k.GetConsoleScreenBufferInfo(self.output, C.byref(i)):
            raise C.WinError(C.get_last_error())
        width, height = i.size.X, i.window.Bottom - i.window.Top + 1
        if not 0 < width * height <= 500000:
            raise RuntimeError('unsupported console size')
        cells, n = (CHAR * (width * height))(), W.DWORD()
        region = RECT(0, i.window.Top, width - 1, i.window.Bottom)
        if not self.k.ReadConsoleOutputW(self.output, cells, COORD(width, height), COORD(0, 0), C.byref(region)):
            raise C.WinError(C.get_last_error())
        # Read cells, not a flat character stream: CJK occupies two screen cells.
        # Flat Unicode slicing otherwise shifts all rows after the first CJK text.
        lines = [''.join((cell.char or ' ') for cell in cells[y * width:(y + 1) * width]
                         if not cell.attributes & 0x0200).rstrip() for y in range(height)]
        events = (INPUT * 256)()
        if not self.k.PeekConsoleInputW(self.input, events, 256, C.byref(n)):
            raise C.WinError(C.get_last_error())
        pending = any(events[q].type == 1 for q in range(n.value))
        title = C.create_unicode_buffer(2048)
        self.k.GetConsoleTitleW(title, len(title))
        hwnd = self.k.GetConsoleWindow()
        ids = (W.DWORD * 256)()
        count = self.k.GetConsoleProcessList(ids, len(ids))
        result = {'title': title.value, 'console_hwnd': int(hwnd or 0),
                  'console_visible': bool(self.u.IsWindowVisible(hwnd)),
                  'console_pids': list(ids)[:min(count, len(ids))],
                  'pending_keyboard': pending, 'lines': lines,
                  'cursor': [i.cursor.X, i.cursor.Y - i.window.Top]}
        result.update(prompt_state(lines, *result['cursor']))
        return result

    def write(self, text):
        if not text or any(x in text for x in '\r\n\x00'):
            raise ValueError('只能注入一行非空文字')
        units = text.encode('utf-16-le') + b'\r\x00'
        records = (INPUT * len(units))()
        for index in range(len(units) // 2):
            char = chr(int.from_bytes(units[index * 2:index * 2 + 2], 'little'))
            for up in range(2):
                event = records[index * 2 + up]
                event.type = 1
                event.event.key = KEY(not up, 1, 13 if char == '\r' else 0,
                                      28 if char == '\r' else 0, char, 0)
        n = W.DWORD()
        if not self.k.WriteConsoleInputW(self.input, records, len(records), C.byref(n)):
            raise C.WinError(C.get_last_error())
        if n.value != len(records):
            raise RuntimeError(f'partial_write:{n.value}/{len(records)}; 禁止重发')
        return n.value


def helper(pid, text=None, birth=None):
    command = [sys.executable, str(Path(__file__).resolve()), 'inject' if text else 'inspect', str(pid)]
    r = subprocess.run(command, input=json.dumps({'text': text, 'birth': birth}),
                       capture_output=True, encoding='utf-8', errors='replace', timeout=10,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:
        raise RuntimeError(r.stderr or r.stdout)
    return json.loads(r.stdout)


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    mode, pid = sys.argv[1], int(sys.argv[2])
    payload = json.loads(sys.stdin.read() or '{}')
    if payload.get('birth') and process_birth(pid) != payload['birth']:
        raise RuntimeError('PID已退出或复用，禁止注入')
    console = Console(pid)
    try:
        result = console.snapshot()
        if mode == 'inject':
            if not result['input_empty'] or result['screen_busy'] or result['pending_keyboard']:
                result['injected'] = False
            else:
                # Re-read immediately before the single batch write. No flush,
                # no reading/removing input, no cursor movement, no focus call.
                time.sleep(0.15)
                again = console.snapshot()
                if not again['input_empty'] or again['screen_busy'] or again['pending_keyboard']:
                    result = dict(again, injected=False)
                else:
                    result.update(injected=True, events_written=console.write(payload['text']))
        print(json.dumps(result, ensure_ascii=True))
    finally:
        console.close()


if __name__ == '__main__':
    main()
