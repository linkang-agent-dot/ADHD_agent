# -*- coding: utf-8 -*-
"""AICS 工单发一条自定义客服回复（复用 aics_reply 的鉴权/接口）。
用法: python x3_aics_reply_custom.py <ticketId> <html文件> [--send]
  不加 --send = 只打印工单最后 3 条消息 + 待发内容（先看有没有别的客服已回）；--send 发出并回读 sendFailed。
注意: 玩家可见文案里的按钮名先查 Text__Text.tsv en 列（例：互赠=Exchange、许愿=Wish），别凭印象写。
来源: 2026-11-24 AICS-6b0551e67ca 黑金册许愿案。
"""
import sys, json, io, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_勋章回收多发_20261026')
import aics_reply as A
tid, html = sys.argv[1], io.open(sys.argv[2], encoding='utf-8').read()
GET = {k: v for k, v in A.H.items() if k != 'content-type'}
ms = json.loads(urllib.request.urlopen(urllib.request.Request(A.ARK + '/ticket-chat/ticket-message-all?ticketId=' + tid, headers=GET), timeout=60, context=A.ctx).read())['data']
for m in ms[-3:]:
    print('last:', m.get('sender'), m.get('messageType'), (m.get('content') or '')[:100])
print('---\n', html)
if '--send' in sys.argv:
    A.MSG['custom'] = html
    A.reply(tid, 'custom', True)
