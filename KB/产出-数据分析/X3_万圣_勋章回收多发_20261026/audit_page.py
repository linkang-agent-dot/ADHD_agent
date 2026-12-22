# -*- coding: utf-8 -*-
"""勋章扣回核对页：逐人对 勋章回收数 / 按 100 钻领到的补钻 / 应扣（台账）/ 实扣（数仓 cfg:apply:recycle，只认 10-26 18:00 之后：万圣第 3 批 18:02 起入账；之前同 reason 的是周年批次2 的零星登录）。
判定：
  扣多      实扣 > 应扣，或 实扣 > 勋章×75（多补部分）—— 绝不允许
  误扣      实扣 > 0 但不在台账（没按 100 钻领补钻的人被扣了）
  挂欠账    已入账但实扣 < 应扣（入账时余额不够，差额在游戏里挂欠账）
  未入账    还没登录
  正确      实扣 == 应扣
另列：按 25 钻正常回收的人（热更后才回收，不用扣）。
用法：python audit_page.py   → 同目录 扣回核对.html 并打开（单文件自包含）
"""
import csv, collections, datetime, html, io, os, sys, webbrowser
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))

import subprocess
# 已上线批次 = origin/master 上 DebtRecycle 表里出现的 VersionID；没上线的批次只列「待生效」不参与判定
subprocess.run(['git', '-C', r'C:\x3-project', 'fetch', '-q', 'origin', 'master'], capture_output=True)
_dr = subprocess.check_output(['git', '-C', r'C:\x3-project', 'show', 'origin/master:gdconfig/tsv/DebtRecycle__DebtRecycle.tsv']).decode('utf-8', 'ignore')
LIVE = {l.split('\t')[4].strip() for l in _dr.split('\n') if l[:1].isdigit() and len(l.split('\t')) > 4}
led = list(csv.DictReader(io.open(os.path.join(HERE, '扣除台账.csv'), encoding='utf-8-sig')))
billed = collections.Counter(); pending = collections.Counter(); ver = collections.defaultdict(set); srv = {}
for r in led:
    (billed if r['VersionID'] in LIVE else pending)[r['玩家UID']] += int(r['扣钻'])
    ver[r['玩家UID']].add(r['VersionID'] + ('' if r['VersionID'] in LIVE else '(未上线)')); srv[r['玩家UID']] = r['服务器']

rec = {r['user_id']: (int(r['m']), r['sid']) for r in execute_sql("""SELECT user_id, max(server_id) sid, sum(change_count) m FROM v1090.ods_user_asset
  WHERE asset_id='Item_1235' AND reason_id='item_op_activity_close_item_recycle' AND partition_date>='2026-10-26' GROUP BY 1""", 'TRINO_HF')}
claims = collections.defaultdict(list)
for r in execute_sql("""SELECT user_id, change_count c FROM v1090.ods_user_asset WHERE asset_id='Item_1002'
  AND reason_id='item_op_activity_close_item_recycle_replace' AND partition_date>='2026-10-26'""", 'TRINO_HF'):
    claims[r['user_id']].append(int(r['c']))
got = {r['user_id']: (int(r['n']), r['t']) for r in execute_sql("""SELECT user_id, sum(change_count) n, max(created_at) t FROM v1090.ods_user_asset
  WHERE partition_date>='2026-10-26' AND created_at>=timestamp '2026-10-26 18:00:00' AND asset_id='Item_1002'
  AND reason_id IN ('cfg:apply:recycle','cfg:cap:recycle') GROUP BY 1""", 'TRINO_HF')}
last = execute_sql("SELECT max(created_at) t FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002'", 'TRINO_HF')[0]['t']

rows = []; cnt = collections.Counter(); sums = collections.Counter()
for u in sorted(set(billed) | set(pending) | {u for u in got if u in rec}):
    m, sid = rec.get(u, (0, srv.get(u, '')))
    cs = claims.get(u, [])
    took100 = m > 0 and m * 100 in cs
    b = billed.get(u, 0); g = got.get(u, (0, ''))[0]; pd = pending.get(u, 0)
    if g and u not in billed: st = '误扣'
    elif g > b or g > m * 75: st = '扣多'
    elif u not in billed: st = '第二批待扣'          # 只在未上线批次里
    elif not g: st = '未入账'
    elif g < b: st = '挂欠账'
    else: st = '正确'
    cnt[st] += 1; sums['应扣'] += b; sums['实扣'] += g; sums['第二批待扣'] += pd
    rows.append((st, u, sid, m, '是' if took100 else '否', b, g, b - g, pd, round((m * 100 - g) / m, 1) if m and g else '', '/'.join(sorted(ver.get(u, [])))))
normal = [(u, rec[u][1], rec[u][0]) for u in rec if rec[u][0] * 25 in claims.get(u, []) and rec[u][0] * 100 not in claims.get(u, [])]

order = {'误扣': 0, '扣多': 1, '挂欠账': 2, '正确': 3, '未入账': 4, '第二批待扣': 5}
rows.sort(key=lambda r: (order[r[0]], -r[6], -r[5]))
color = {'误扣': '#c62828', '扣多': '#c62828', '挂欠账': '#e65100', '正确': '#2e7d32', '未入账': '#757575', '第二批待扣': '#1565c0'}
tr = ''.join('<tr><td style="color:%s;font-weight:bold">%s</td>%s</tr>' % (color[r[0]], r[0], ''.join('<td>%s</td>' % html.escape(str(x)) for x in r[1:])) for r in rows)
cards = ''.join('<div class="c"><b style="color:%s">%d</b><span>%s</span></div>' % (color[k], cnt[k], k) for k in ('误扣', '扣多', '挂欠账', '正确', '未入账', '第二批待扣'))
ntr = ''.join('<tr><td>%s</td><td>%s</td><td>%d</td><td>%d</td></tr>' % (u, s, m, m * 25) for u, s, m in normal)
now = datetime.datetime.now().strftime('%m-%d %H:%M')
page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>勋章扣回核对</title>
<style>:root{{--bg:#fff;--fg:#222;--bd:#ddd;--hd:#f3f3f3}}@media (prefers-color-scheme:dark){{:root{{--bg:#1b1b1b;--fg:#e6e6e6;--bd:#444;--hd:#2a2a2a}}}}
body{{font-family:"Microsoft YaHei",sans-serif;background:var(--bg);color:var(--fg);margin:16px}}table{{border-collapse:collapse;font-size:12px}}
td,th{{border:1px solid var(--bd);padding:3px 6px;white-space:nowrap}}th{{background:var(--hd);position:sticky;top:0}}
.c{{display:inline-block;border:1px solid var(--bd);border-radius:6px;padding:8px 14px;margin:0 8px 8px 0;text-align:center}}.c b{{display:block;font-size:22px}}
.note{{font-size:13px;line-height:1.7}}input{{margin:6px 0;padding:4px;width:240px}}</style></head><body>
<h2>万圣勋章扣回核对（{now} 生成，数仓流水截至 {last}）</h2>
<div>{cards}</div>
<p class="note"><b>第一批扣除</b>（批次3，已上线）：应扣 {sums['应扣']:,} 钻 · 实扣 {sums['实扣']:,} 钻　｜　<b>预备第二批扣除</b>（批次4，!4387 未合）：{sums['第二批待扣']:,} 钻<br>
判定口径：<b>扣多</b>＝实扣 &gt; 应扣 或 &gt; 勋章×75；<b>误扣</b>＝没在扣除名单却被扣；<b>挂欠账</b>＝入账时余额比出表时少，差额在游戏里记为欠账；<b>未入账</b>＝还没登录；<b>第二批待扣</b>＝只在预备第二批里（新领了补钻的人 + 第一批扣满后余额又有了的人）。判定只比第一批。<br>
「扣后每勋章净得」＝(勋章×100 − 实扣)÷勋章，正确应为 25（余额封顶的人会更高）。</p>
<input id="q" placeholder="搜玩家 ID / 服 / 判定" oninput="f()">
<table id="t"><tr><th>判定</th><th>玩家</th><th>服</th><th>勋章回收数</th><th>按100钻领了</th><th>第一批应扣</th><th>第一批实扣</th><th>第一批差额</th><th>预备第二批扣除</th><th>扣后每勋章净得</th><th>批次</th></tr>{tr}</table>
<h3>按 25 钻正常回收的人（热更后回收，不在扣除范围）：{len(normal)} 人</h3>
<table><tr><th>玩家</th><th>服</th><th>勋章</th><th>补钻</th></tr>{ntr}</table>
<script>function f(){{var q=document.getElementById('q').value.trim();for(const r of document.querySelectorAll('#t tr:not(:first-child)'))r.style.display=!q||r.innerText.includes(q)?'':'none'}}</script>
</body></html>"""
out = os.path.join(HERE, '扣回核对.html')
io.open(out, 'w', encoding='utf-8').write(page)
print(out); print(dict(cnt), dict(sums), '正常回收', len(normal))
webbrowser.open(out)
