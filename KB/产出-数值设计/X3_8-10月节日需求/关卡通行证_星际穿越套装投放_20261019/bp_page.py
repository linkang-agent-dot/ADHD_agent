# 生成「关卡通行证 + 猜酒杯排行榜 + 星际穿越套装」整体投放过审页（单文件 HTML）
import html, io, json, sys
D = json.load(io.open(r'C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/b94fc8ce-ab63-4987-aaaa-39365229b939/scratchpad/bp_overview.json', encoding='utf-8'))
OUT = sys.argv[1]
SUIT = {'81161', '81164', '81167', '81171', '81175'}
e = html.escape


def cell(xs):
    out = []
    for x in xs:
        cls = ' class="suit"' if x['id'] in SUIT else ''
        out.append('<span%s>%s×%s</span>' % (cls, e(x['name']), e(x['n'])))
    return '<br>'.join(out)


rows = ''.join('<tr><td>Lv%d</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (t['lv'], 2 * t['lv'], cell(t['free']), cell(t['adv']), cell(t['sup'])) for t in D['tiers'])
rank = ''.join('<tr><td>%s–%s</td><td>%s</td></tr>' % (r['from'], r['to'], cell(r['rw'])) for r in D['rank'])
score = ''.join('<tr><td>%s 分</td><td>%s</td></tr>' % (s['aim'], cell(s['rw'])) for s in D['score'])
page = '''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>关卡通行证整体投放</title><style>
:root{--bg:#faf8f5;--fg:#222;--mut:#666;--line:#e3ddd3;--card:#fff;--hi:#fff3cd;--suit:#7a4cc2;--warn:#b42318}
@media (prefers-color-scheme:dark){:root{--bg:#1b1a19;--fg:#eee;--mut:#aaa;--line:#3a3632;--card:#252321;--hi:#4a3d12;--suit:#c4a1ff;--warn:#ff7b6b}}
body{background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif;margin:0;padding:24px 16px}
main{max-width:1100px;margin:auto}h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:28px 0 8px;border-left:4px solid var(--suit);padding-left:8px}
.mut{color:var(--mut)}table{border-collapse:collapse;width:100%;background:var(--card)}td,th{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
th{background:var(--hi)}.suit{color:var(--suit);font-weight:700}.box{background:var(--card);border:1px solid var(--line);padding:12px 16px;border-radius:6px}
.q{border-left:4px solid var(--warn);padding:8px 12px;margin:8px 0;background:var(--card)}.q b{color:var(--warn)}.wrap{overflow-x:auto}
</style></head><body><main>
<h1>关卡通行证 102280 + 猜酒杯排行榜 106030 + 星际穿越主城套装 · 整体投放</h1>
<p class="mut">数据源：主工作区本地快照（10-11 配好、从未推到任何远端分支，节日分支上整套不存在）· 2026-10-19 整理 · 紫色粗体 = 套装部件</p>

<h2>一、套装「星际穿越」5 个部件从哪拿</h2>
<div class="wrap"><table><tr><th>部件</th><th>道具（永久）</th><th>投放位置</th><th>谁能拿到</th></tr>
<tr><td>初级主城·未来战舰</td><td>81161</td><td>关卡通行证 免费轨 Lv20</td><td>所有通关到 20 档的玩家</td></tr>
<tr><td>启航之翼</td><td>81167</td><td>关卡通行证 高级轨 Lv10</td><td>买高级通行证（$9.99）</td></tr>
<tr><td>巡航炮</td><td>81171</td><td>关卡通行证 高级轨 Lv20</td><td>买高级通行证（$9.99）</td></tr>
<tr><td>能量环流（特效）</td><td>81175</td><td>关卡通行证 至尊轨 Lv20</td><td>买至尊通行证（$19.99）</td></tr>
<tr><td>高级主城·至尊未来战舰</td><td>81164</td><td>猜酒杯排行榜 第 1–3 名</td><td>全服仅 3 人</td></tr>
</table></div>
<p class="mut">另有 13 个限时版（2/7/14 天：81162-63、81165-66、81168-70、81172-74、81176-78）目前<b>没有任何投放</b>。</p>

<h2>二、关卡通行证 102280（挖孔「异星探索」每通 1 关 +1 分，每档 2 分，共 20 档 / 40 分）</h2>
<p class="mut">礼包：高级 130092（$9.99）/ 至尊 130093（$19.99）· TimeController=0（靠 iGame 部署）· 活动组 149（万圣）· 界面 UIActvBattlePassStage（顶部展示套装合体模型）</p>
<div class="wrap"><table><tr><th>档</th><th>累计分</th><th>免费轨</th><th>高级轨</th><th>至尊轨</th></tr>@@ROWS@@</table></div>

<h2>三、猜酒杯排行榜 106030（每消耗 1 张朗姆酒券 +1 分，前 100 名）</h2>
<div class="wrap"><table><tr><th>名次</th><th>奖励</th></tr>@@RANK@@</table></div>
<h3>计分档奖励（ActvScore 6030）</h3>
<div class="wrap"><table><tr><th>分数</th><th>奖励</th></tr>@@SCORE@@</table></div>

<h2>四、需要拍板的点</h2>
<div class="q"><b>① 和现有挖孔通行证撞车：</b>节日分支上已有 102270「海底探秘通行证」（绑定异星探索 108501，活动组 167），也是挖孔进度通行证。102280 是并存，还是替换它？</div>
<div class="q"><b>② 挖孔在万圣期间开不开：</b>102280 只能靠挖孔通关涨分。异星探索 108501 目前挂在活动组 167「首轮测试窗口」，你 10-16 定过挖孔暂不上 dev。如果万圣期间不开挖孔，这个通行证就没法推进。</div>
<div class="q"><b>③ 20 档基础奖励是整套借来的：</b>奖励组 63401–63459 是周年航海通行证那套，大量航海罗盘（至尊轨几乎每档罗盘×7），Lv1 至尊轨还带周年的「扬帆」表情。挖孔通行证发大富翁罗盘、带周年表情，要不要换成万圣/挖孔自己的奖励？</div>
<div class="q"><b>④ 完整套装只有极少数人能凑齐：</b>高级主城只给排行榜前 3 名，也就是说要凑满 5 件必须同时「买至尊通行证 + 冲进猜酒杯前 3」。这个门槛是否就是想要的？13 个限时版要不要放进礼包或别的活动？</div>
<div class="q"><b>⑤ 排行榜前 3 的数值偏重：</b>除了至尊未来战舰，还有传奇技能书×20、万能传奇信物×2、驯养经验×5 万、建造/研究加速各 20 小时；4–5 名直接降到技能书×10。确认这档数值。</div>
<div class="q"><b>⑥ 时间窗：</b>两个活动都没挂时间轴（TimeController=0），上线要靠 iGame 提单。排行榜跟猜酒杯同窗（10-26 起）；通行证跟挖孔同窗。</div>
</main></body></html>'''.replace('@@ROWS@@', rows).replace('@@RANK@@', rank).replace('@@SCORE@@', score)
io.open(OUT, 'w', encoding='utf-8').write(page)
print('ok', OUT)
