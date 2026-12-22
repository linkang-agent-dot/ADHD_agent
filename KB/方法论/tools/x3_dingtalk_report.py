# -*- coding: utf-8 -*-
"""把一份 Markdown 报告用钉钉机器人单聊发给自己（或指定 userId）。

为什么：BUG 修复 / 排查结论每次都要「机器人发我一下」，手写 dws 命令时多行 Markdown 容易被转义坏。
做法：读 md 文件 → 标题降两级（钉钉 Markdown 里 # 太大）→ 调 `dws chat message send-by-bot`。

用法:
  python x3_dingtalk_report.py <report.md> [--title "标题"] [--users <userId,...>] [--prefix "（修正版）"] [--dry-run]
默认 userId = 林康 6469094858846336（`dws contact user get-self` 实测）；robot-code 用 dws skill 默认值。
退出码: 0=发送成功 1=dws 报错 2=参数问题。
"""
import argparse, io, json, os, re, shutil, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument('md')
ap.add_argument('--title', default=None, help='默认取 md 第一行 # 标题')
ap.add_argument('--users', default='6469094858846336')
ap.add_argument('--robot-code', default='dingjmwomovvvles2xfc')
ap.add_argument('--prefix', default='', help='正文最前面加一行（如「修正版」说明）')
ap.add_argument('--dry-run', action='store_true')
a = ap.parse_args()

try:
    text = io.open(a.md, encoding='utf-8').read().replace('\r\n', '\n')
except Exception as e:
    print('读文件失败:', e); sys.exit(2)

title = a.title
if not title:
    m = re.search(r'^#\s+(.+)$', text, re.M)
    title = m.group(1).strip() if m else '报告'
body = re.sub(r'^## ', '#### ', text, flags=re.M)
body = re.sub(r'^# ', '### ', body, flags=re.M)
if a.prefix:
    body = a.prefix + '\n\n' + body

if a.dry_run:
    print('TITLE:', title); print(body[:1500]); sys.exit(0)

_home_dws = os.path.join(os.path.expanduser('~'), 'bin', 'dws.exe')
dws_bin = _home_dws if os.path.isfile(_home_dws) else (shutil.which('dws.exe') or shutil.which('dws') or 'dws')
cmd = [dws_bin, 'chat', 'message', 'send-by-bot', '--robot-code', a.robot_code, '--users', a.users,
       '--title', title, '--text', body, '--format', 'json']
r = subprocess.run(cmd, capture_output=True)
out = r.stdout.decode('utf-8', 'replace')
print(out[-600:])
# dws 输出前面可能先吐一段 _notice/version_check JSON（11-27 起），只取第一个 JSON 会误判失败→上游当没发出去每 5 分钟重发。
ok = bool(re.search(r'"success"\s*:\s*true', out))
sys.exit(0 if ok else 1)
