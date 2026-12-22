# -*- coding: utf-8 -*-
"""扫 AICS 工单，找「钻石被扣/勋章回收」相关反馈，标出哪些已回过统一话术。只读。
用法：python aics_scan.py [起始北京时间，默认 2026-10-26 20:00]  → aics_scan_结果.csv
判据：玩家消息命中关键词（多语言 钻石/扣/消失/勋章）；已回 = 有客服消息含统一话术特征（25 钻那句）。
语言：deviceInfo.gameLang（10-28 起接口有这个字段）。
"""
import csv, datetime, io, json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_勋章回收多发_20261026')
import aics_reply as A

SINCE = sys.argv[1] if len(sys.argv) > 1 else '2026-10-26 20:00'
since_ms = int(datetime.datetime.strptime(SINCE, '%Y-%m-%d %H:%M').replace(
    tzinfo=datetime.timezone(datetime.timedelta(hours=8))).timestamp() * 1000)
KW = re.compile(r'diamond|gem|钻|鑽|алмаз|кристал|diament|diamant|diamanti|medal|勋章|勳章|медал|deduct|minus|negative|'
                r'disappear|missing|vanish|took|removed|lost|списал|пропал|zniknę|zabral|spariti|tolto|retir|disparu|enlev', re.I)
DONE = re.compile(r'25 Diamonds|25 алмазов|25 Diamentów|25 Diamanti|25 Diamants|25鑽石')
GET = {k: v for k, v in A.H.items() if k != 'content-type'}


def post(path, body):
    return json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + path, data=json.dumps(body).encode(), headers=A.H, method='POST'),
                                             timeout=60, context=A.ctx).read())['data']


def msgs(tid):
    return json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + '/ticket-chat/ticket-message-all?ticketId=' + tid, headers=GET),
                                             timeout=60, context=A.ctx).read())['data']


tickets, page = [], 1
while True:
    rows = post('/ticket/all/page', {'pageIndex': page, 'pageSize': 100, 'waitTimeAsc': False})
    if not rows:
        break
    # 列表不按创建时间排（按等待/更新），整页 updatedAt 都早于起点才停
    tickets += [t for t in rows if (t.get('updatedAt') or t['createdAt']) >= since_ms]
    if max(t.get('updatedAt') or t['createdAt'] for t in rows) < since_ms or page >= 40:
        break
    page += 1


def one(t):
    ms = msgs(t['id'])
    player = ' '.join(re.sub('<[^>]+>', ' ', m.get('content') or '') for m in ms if m.get('sender') not in ('SYSTEM', 'CUSTOMER', 'AI') and m.get('messageType') == 'CHAT_MESSAGE')
    if not KW.search(player):
        return None
    done = any(DONE.search(m.get('content') or '') for m in ms if m.get('sender') == 'CUSTOMER')
    d = t.get('deviceInfo') or {}
    return [t['id'], datetime.datetime.fromtimestamp(t['createdAt'] / 1000).strftime('%m-%d %H:%M'), d.get('userId'), d.get('serverId'),
            d.get('gameLang'), t['status'], '已回' if done else '', re.sub(r'\s+', ' ', player)[:300]]


with ThreadPoolExecutor(8) as ex:
    hits = [r for r in ex.map(one, tickets) if r]
hits.sort(key=lambda r: r[1])
with io.open('aics_scan_结果.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['ticketId', '创建', 'uid', '服', '语言', '状态', '已回', '玩家原话']); w.writerows(hits)
print('工单 %d 张（%s 起），关键词命中 %d → aics_scan_结果.csv' % (len(tickets), SINCE, len(hits)))
