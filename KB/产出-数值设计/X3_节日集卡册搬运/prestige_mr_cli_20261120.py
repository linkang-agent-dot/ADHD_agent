"""Use the official MR CLI with the user's existing token; never print secrets."""
import os
import subprocess
import sys
import winreg
env = os.environ.copy()
if not env.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as key:
        env['GITLAB_TAP4FUN_TOKEN'] = winreg.QueryValueEx(key, 'GITLAB_TAP4FUN_TOKEN')[0]
env['PYTHONUTF8'] = '1'
result = subprocess.run([sys.executable, '-X', 'utf8', r'C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py', *sys.argv[1:]], env=env)
raise SystemExit(result.returncode)
