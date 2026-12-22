"""Explicit interactive-desktop launch; ordinary agy stays completely unmodified."""
import argparse
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import shutil
import subprocess

from common import ROOT, locate_agy
from plain_console import processes


def desktop():
    k = C.WinDLL('kernel32', use_last_error=True)
    u = C.WinDLL('user32', use_last_error=True)
    k.ProcessIdToSessionId.argtypes = [W.DWORD, C.POINTER(W.DWORD)]
    u.GetProcessWindowStation.restype = W.HANDLE
    u.GetThreadDesktop.argtypes = [W.DWORD]
    u.GetThreadDesktop.restype = W.HANDLE
    u.GetUserObjectInformationW.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.POINTER(W.DWORD)]
    sid = W.DWORD()
    k.ProcessIdToSessionId(os.getpid(), C.byref(sid))
    def name(handle):
        text, needed = C.create_unicode_buffer(512), W.DWORD()
        if not u.GetUserObjectInformationW(handle, 2, text, C.sizeof(text), C.byref(needed)):
            return 'unknown'
        return text.value
    return {'session': sid.value, 'station': name(u.GetProcessWindowStation()),
            'desktop': name(u.GetThreadDesktop(k.GetCurrentThreadId()))}


def launch(cwd, terminal='classic', title='AgyDispatch 普通窗口自测', acp_args=None):
    info = desktop()
    if info['session'] == 0 or info['station'].lower() != 'winsta0' or info['desktop'].lower() != 'default':
        raise RuntimeError(f'当前不是用户交互桌面，拒绝制造不可见窗口：{info}；请用户在桌面终端运行本命令/双击cmd')
    cwd = str(Path(cwd).resolve(strict=True))
    if acp_args is not None:
        command = ['python', '-X', 'utf8', '-u', str(ROOT / 'agy_chat.py')] + acp_args
    else:
        command = [locate_agy(), '--dangerously-skip-permissions']
    if terminal == 'wt':
        wt = shutil.which('wt.exe')
        if not wt:
            raise RuntimeError('未安装Windows Terminal；可用--terminal classic')
        command = [wt, '-w', 'new', 'new-tab', '--title', title, '--startingDirectory', cwd] + command
        return subprocess.Popen(command, cwd=cwd), info
    startup = subprocess.STARTUPINFO()
    startup.lpDesktop = 'winsta0\\default'
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 5  # SW_SHOW: user explicitly requested a visible interactive window.
    startup.lpTitle = title
    return subprocess.Popen(command, cwd=cwd, startupinfo=startup,
                            creationflags=subprocess.CREATE_NEW_CONSOLE), info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cwd', default=str(ROOT))
    parser.add_argument('--terminal', choices=['classic', 'wt'], default='classic')
    parser.add_argument('--title', default='Agy 普通交互窗口')
    parser.add_argument('--chat', action='store_true', help='显式可见地打开旧ACP对话外壳')
    args, rest = parser.parse_known_args()
    child, info = launch(args.cwd, args.terminal, args.title, rest if args.chat else None)
    print(json.dumps({'launcher_pid': child.pid, **info}, ensure_ascii=False))


if __name__ == '__main__':
    main()
