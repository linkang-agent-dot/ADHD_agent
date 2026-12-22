# -*- coding: utf-8 -*-
"""逐关 ROI 页（读 winecup_level_roi.py 的输出 json + 挖孔 levelroi.json）→ 猜酒杯逐关ROI_20261021.html。先跑 winecup_level_roi.py。"""
import json, io, os
H = os.path.dirname(os.path.abspath(__file__))
rows = json.load(io.open(os.path.join(H, 'winecup_level_roi_out.json'), encoding='utf-8'))
dig = json.load(io.open(r'C:/ADHD_agent/KB/产出-数值设计/X3_挖孔搬运/tools/levelroi.json', encoding='utf-8'))
def col(r): return '#5a1e1e' if r < 0.4 else '#5a4a1e' if r < 0.8 else '#1e3a5a' if r < 1.25 else '#1e5a2e'
MARK = {25: '◀ 纯免费券用完（挂机/补给站 150 + L1 10 + 通行证免费轨 2 = 162 张）',
        28: '◀ 只买通行证（$9.99+$19.99）用完：+24 张 = 186 张（需通用任务把通行证升满 20 级）'}
cum = []
for M in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
    c = sum(r['cost'] for r in rows if r['lv'] <= M); u = sum(r['usd'] for r in rows if r['lv'] <= M)
    dc = sum(r['cost_usd'] for r in dig if r['lv'] <= M); du = sum(r['gem'] for r in dig if r['lv'] <= M) / 1000
    cum.append('<tr><td>L%d</td><td>$%.0f</td><td>$%.0f</td><td style="background:%s">%.2fx</td><td>$%.0f</td><td>$%.0f</td><td>%.2fx</td></tr>' % (M, c, u, col(u / c), u / c, dc, du, du / dc))
seg = []
for lo in range(1, 101, 10):
    s = [r for r in rows if lo <= r['lv'] < lo + 10]; c = sum(x['cost'] for x in s); u = sum(x['usd'] for x in s)
    seg.append('<tr><td>L%d-%d</td><td>$%.0f</td><td>$%.0f</td><td style="background:%s">%.2fx</td></tr>' % (lo, lo + 9, c, u, col(u / c), u / c))
tc = sum(r['cost'] for r in rows); tu = sum(r['usd'] for r in rows)
tr = []
for r in rows:
    items = r['items'].replace('集结号碎片', '<b style="color:#e8a33d">集结号碎片</b>')
    m = MARK.get(r['lv'])
    sty = ' style="outline:2px solid #f0c428"' if m else ''
    tr.append('<tr%s><td>%d</td><td>%d</td><td>%.1f</td><td>$%.1f</td><td>$%.2f</td><td style="background:%s">%.2fx</td><td class=l>%s%s</td></tr>' % (
        sty, r['lv'], r['cups'], r['t'], r['cost'], r['usd'], col(r['roi']), r['roi'], items, '<br><b style="color:#f0c428">%s</b>' % m if m else ''))
html = '''<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>猜酒杯逐关ROI</title><style>
:root{--bg:#16161a;--fg:#e6e6e6;--mut:#999;--line:#333}body{background:var(--bg);color:var(--fg);font:14px/1.5 "Microsoft YaHei",sans-serif;margin:0;padding:16px;max-width:1100px}
table{border-collapse:collapse;width:100%%;margin:8px 0 20px}td,th{border:1px solid var(--line);padding:3px 8px;text-align:right}td.l{text-align:left}th{background:#222;position:sticky;top:0}.m{color:var(--mut)}h2{margin-top:24px}</style></head><body>
<h1>猜酒杯 100 关奖励 · 最终版（df 44a8f14d0c）</h1>
<p class=m>口径同挖孔数值文档：1 USD = 1000 钻；铲 $0.20、朗姆酒券 $2.40（= 铲 × 坑深比 12）；期望用券 = N 杯不用放大镜（3/4/5/6/7 杯 = 5.5/8.7/12.5/17.1/22.1 张）。信物 5000 钻 · 神秘金属 600 · 技能书 1000 · 1h 加速 800 · 酒窖自选箱 6400 · 集结号碎片 800（$0.8）。纪念卡 / 赛米拉皮肤无锚不计。</p>
<p><b>方案</b>：L1 送 10 券；L2-29 免费券段照挖孔同关位（加速小关 1h×2，L10/L20 只给纪念卡）；L30-100 拉平约 1.05x、逢 5 关 ×1.15、逢 10 关 ×1.3；L30+ 驯养经验→神秘金属、冒险阅历/30 分钟加速→自选箱；<b style="color:#e8a33d">集结号碎片 100 个</b>只覆盖 L30-80，17 个自选箱关每关一个点（每点自选箱 -1 换 ×6）。全程 <b>%.2fx</b>（挖孔 1.03x）。</p>
<h2>能打到哪</h2><p>纯免费 ≈ <b>L25</b>；只买通行证（$29.98）≈ <b>L28</b>。</p>
<h2>累计 ROI 对比挖孔</h2><table><tr><th>打到</th><th>猜酒杯 累计消耗</th><th>累计奖励</th><th>ROI</th><th>挖孔 累计消耗</th><th>累计奖励</th><th>ROI</th></tr>%s</table>
<p class=m>挖孔列 = 09-18 抬档前快照（全程 0.99x；文档现值 1.03x）。</p>
<h2>分段</h2><table><tr><th>段</th><th>消耗$</th><th>奖励$</th><th>ROI</th></tr>%s<tr><th>全程</th><th>$%.0f</th><th>$%.0f</th><th>%.2fx</th></tr></table>
<h2>逐关</h2><p class=m>颜色：红 &lt;0.4x · 黄 &lt;0.8x · 蓝 &lt;1.25x · 绿 ≥1.25x</p><table><tr><th>关</th><th>杯</th><th>期望券</th><th>消耗$</th><th>奖励$</th><th>ROI</th><th>奖励</th></tr>%s</table></body></html>''' % (tu / tc, ''.join(cum), ''.join(seg), tc, tu, tu / tc, ''.join(tr))
io.open(os.path.join(H, '猜酒杯逐关ROI_20261021.html'), 'w', encoding='utf-8').write(html)
print('ok %.2fx' % (tu / tc))
