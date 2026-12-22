import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import re
import shutil
import time
import uuid

ROOT = Path(__file__).resolve().parent


def session_name(value):
    if not re.fullmatch(r'[\w-][\w.-]{0,63}', value) or value.endswith('.'):
        raise ValueError('会话名只能用字母、数字、汉字、下划线、短横线和点，最长64字，不能以点结尾')
    return value


def prepare_dirs():
    for name in ['sessions', 'inbox', 'processing', 'delivered', 'failed', 'reports', 'logs', 'locks']:
        (ROOT / name).mkdir(exist_ok=True)


def atomic_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    for attempt in range(10):
        try:
            os.replace(temporary, path)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.03)


def process_alive(pid):
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == 'nt':
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel.OpenProcess(0x100000, False, pid)
        if not handle:
            return False
        try:
            return kernel.WaitForSingleObject(handle, 0) == 258
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def live_state(state):
    return state.get('active') is True and time.time() - state.get('heartbeat', 0) < 15 and process_alive(state.get('pid'))


def locate_agy(explicit=None):
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        return str(path)
    found = shutil.which('agy')
    if found:
        return found
    winget = Path(os.environ.get('LOCALAPPDATA', '')) / 'Microsoft/WinGet/Packages'
    candidates = list(winget.glob('Google.AntigravityCLI_*/agy.exe')) if winget.is_dir() else []
    if candidates:
        return str(max(candidates, key=lambda p: p.stat().st_mtime))
    raise FileNotFoundError('未找到 agy；可用 --agy 指定现有 agy.exe，不会自动安装或更新')


class SessionLease:
    def __init__(self, name):
        self.file = (ROOT / 'locks' / (name.casefold() + '.lock')).open('a+b')
        self.file.seek(0, 2)
        if self.file.tell() == 0:
            self.file.write(b'0')
            self.file.flush()
        self.file.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.file.close()
            raise RuntimeError(f'会话 {name} 已有窗口在运行，请换名字或先退出原窗口')

    def close(self):
        self.file.close()
