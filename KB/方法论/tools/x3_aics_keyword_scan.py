# -*- coding: utf-8 -*-
"""按关键词扫 AICS 工单（玩家原话 + AI总结 REMARK），只读。
用法：python x3_aics_keyword_scan.py "<正则>" [起始北京时间 2026-10-27 00:00] [输出json]
例：远航赛 = "regat|регат|帆船|远航|联盟总动员|tear\s*&?\s*board|登船"
坑：列表不按创建时间排，按 updatedAt 翻到整页早于起点才停；消息接口会偶发 10060 超时 → 4 线程+重试。
支付下单失败单（REMARK 是 IAS_ERROR json）会误命中，看结果时剔掉。凭证复用 aics_reply（~/.igame-auth.json）。
"""
import datetime, json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_勋章回收多发_20261026')
import aics_reply as A

KW = re.compile(sys.argv[1], re.I)
SINCE = sys.argv[2] if len(sys.argv) > 2 else '2026-10-27 00:00'
OUT = sys.argv[3] if len(sys.argv) > 3 else 'aics_keyword_hits.json'
since_ms = int(datetime.datetime.strptime(SINCE, '%Y-%m-%d %H:%M').replace(
    tzinfo=datetime.timezone(datetime.timedelta(hours=8))).timestamp() * 1000)
GET = {k: v for k, v in A.H.items() if k != 'content-type'}


def post(path, body):
    return json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + path, data=json.dumps(body).encode(), headers=A.H, method='POST'),
                                             timeout=60, context=A.ctx).read())['data']


def msgs(tid):
    return json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + '/ticket-chat/ticket-message-all?ticketId=' + tid, headers=GET),
                                             timeout=60, context=A.ctx).read())['data']


def strip(s):
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', s or '')).strip()


tickets, page = [], 1
while True:
    rows = post('/ticket/all/page', {'pageIndex': page, 'pageSize': 100, 'waitTimeAsc': False})
    if not rows:
        break
    tickets += [t for t in rows if (t.get('updatedAt') or t['createdAt']) >= since_ms]
    if max(t.get('updatedAt') or t['createdAt'] for t in rows) < since_ms or page >= 60:
        break
    page += 1


def one(t):
    for _ in range(4):
        try:
            ms = msgs(t['id'])
            break
        except Exception:
            time.sleep(3)
    else:
        return {'id': t['id'], 'fail': True}
    player = ' '.join(strip(m.get('content')) for m in ms if m.get('sender') not in ('SYSTEM', 'CUSTOMER', 'AI') and m.get('messageType') == 'CHAT_MESSAGE')
    remark = ' '.join(strip(m.get('content')) for m in ms if m.get('messageType') == 'REMARK')
    if t['createdAt'] < since_ms or not KW.search(player + ' ' + remark):
        return None
    d = t.get('deviceInfo') or {}
    return dict(id=t['id'], created=datetime.datetime.fromtimestamp(t['createdAt'] / 1000).strftime('%m-%d %H:%M'),
                uid=d.get('userId'), sid=d.get('serverId'), ver=d.get('storeVersion'), lang=d.get('gameLang'), status=t['status'],
                tags=[(x.get('firstLevelTag') or '') + '/' + (x.get('secondLevelTag') or '') for x in (t.get('tags') or [])],
                remark=remark[:1500], player=player[:600])


with ThreadPoolExecutor(4) as ex:
    res = [r for r in ex.map(one, tickets) if r]
fails = [r['id'] for r in res if r.get('fail')]
hits = sorted([r for r in res if not r.get('fail')], key=lambda r: r['created'])
json.dump(hits, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('工单 %d 张（%s 起），命中 %d → %s；消息拉取失败 %d' % (len(tickets), SINCE, len(hits), OUT, len(fails)))
