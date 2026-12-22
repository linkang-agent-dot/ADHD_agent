# -*- coding: utf-8 -*-
r"""窗口监控 / Stop 钩子的钉钉发送通道：「AI通知」群的自定义机器人 webhook（12-17 起）。
为什么：原机器人 12-12 起报「非应用创建者」；12-15 改的本人单聊能送达但自己发给自己没有推送提醒。
token / 关键词在 C:\ADHD_agent\KB\_自动流水\window_idle_watch\config.json（webhook_token / webhook_keyword）。
用法同 x3_dingtalk_report.py：python webhook_channel.py <md> [--title T] [--prefix P] [--dry-run]；0=成功 1=失败。
"""
import argparse, io, json, re, sys, urllib.request
CFG = r'C:\ADHD_agent\KB\_自动流水\window_idle_watch\config.json'
ap = argparse.ArgumentParser(); ap.add_argument('md'); ap.add_argument('--title'); ap.add_argument('--prefix', default='')
ap.add_argument('--dry-run', action='store_true'); a = ap.parse_args()
cfg = json.load(io.open(CFG, encoding='utf-8')); tok = cfg.get('webhook_token'); kw = cfg.get('webhook_keyword', '窗口')
text = io.open(a.md, encoding='utf-8-sig').read().replace('\r\n', '\n').strip()
m = re.search(r'^#\s+(.+)$', text, re.M)
title = a.title or (m.group(1).strip() if m else '窗口进度')
if kw and kw not in title: title = kw + '：' + title
body = re.sub(r'^## ', '#### ', text, flags=re.M); body = re.sub(r'^# ', '### ', body, flags=re.M)
if a.prefix: body = a.prefix + '\n\n' + body
if kw and kw not in body: body = '### ' + title + '\n\n' + body
if a.dry_run: print('TITLE:', title); print(body[:1500]); sys.exit(0)
data = json.dumps(dict(msgtype='markdown', markdown=dict(title=title, text=body)), ensure_ascii=False).encode('utf-8')
req = urllib.request.Request('https://oapi.dingtalk.com/robot/send?access_token=' + tok, data=data,
                             headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    r = json.loads(urllib.request.urlopen(req, timeout=20).read().decode('utf-8'))
except Exception as e:
    print('发送失败', type(e).__name__); sys.exit(1)
print(r); sys.exit(0 if r.get('errcode') == 0 else 1)
