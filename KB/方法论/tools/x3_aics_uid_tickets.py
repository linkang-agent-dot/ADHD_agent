# -*- coding: utf-8 -*-
"""按玩家 uid 拉 AICS 全部工单 + 每条消息（时间/发送方/类型/文字），只读。
用法：python x3_aics_uid_tickets.py <uid> [起始北京日期 2026-10-30]
用途：玩家发来截图要定「截图是几点发的」⇒ 看 PLAYER PIC 行的时间，再拿去对 ods_pb_client_application_log 的会话/资源号。
"""
import sys; sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import datetime, json, re, sys, urllib.request
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_勋章回收多发_20261026')
import aics_reply as A
UID = sys.argv[1]
D = sys.argv[2] if len(sys.argv) > 2 else '2026-10-30'
since_ms = int(datetime.datetime.strptime(D, '%Y-%m-%d').replace(tzinfo=datetime.timezone(datetime.timedelta(hours=8))).timestamp() * 1000)
GET = {k: v for k, v in A.H.items() if k != 'content-type'}
def post(path, body):
    return json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + path, data=json.dumps(body).encode(), headers=A.H, method='POST'), timeout=60, context=A.ctx).read())['data']
def msgs(tid):
    return json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + '/ticket-chat/ticket-message-all?ticketId=' + tid, headers=GET), timeout=60, context=A.ctx).read())['data']
mine, page = [], 1
while True:
    rows = post('/ticket/all/page', {'pageIndex': page, 'pageSize': 100, 'waitTimeAsc': False})
    if not rows: break
    mine += [t for t in rows if str((t.get('deviceInfo') or {}).get('userId')) == UID]
    if max(t.get('updatedAt') or t['createdAt'] for t in rows) < since_ms or page >= 60: break
    page += 1
for t in mine:
    print('##', t['id'], datetime.datetime.fromtimestamp(t['createdAt'] / 1000).strftime('%m-%d %H:%M'), t['status'], (t.get('deviceInfo') or {}).get('storeVersion'))
    for m in msgs(t['id']):
        c = m.get('content') or ''
        ts = datetime.datetime.fromtimestamp((m.get('createdAt') or 0) / 1000).strftime('%m-%d %H:%M:%S')
        img = re.findall(r'<img[^>]+src="([^"]+)"', c)
        txt = re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', c)).strip()
        print(' ', ts, m.get('sender'), m.get('messageType'), ('IMG ' + ' '.join(img)) if img else '', txt[:200])
