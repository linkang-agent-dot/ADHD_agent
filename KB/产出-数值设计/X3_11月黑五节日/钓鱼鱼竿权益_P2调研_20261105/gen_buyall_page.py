# -*- coding: utf-8 -*-
"""阶梯礼包代码现状 + 带一键全购的礼包界面盘点 → 单文件 HTML（图片内嵌）。只读产物。"""
import base64, os, html
D = os.path.dirname(os.path.abspath(__file__))
SHOT = os.path.join(D, '_shots')  # 截图缩略（来源见页面第四节）
def img(name, cap):
    p = os.path.join(SHOT, name)
    b = base64.b64encode(open(p, 'rb').read()).decode()
    return f'<figure><img src="data:image/jpeg;base64,{b}" alt="{html.escape(cap)}"><figcaption>{cap}</figcaption></figure>'
NOIMG = '<div class="noimg">无图</div>'
E = html.escape

css = """
:root{--bg:#f7f8fa;--card:#fff;--ink:#1f2328;--mute:#656d76;--line:#d8dee4;--acc:#0b6bcb;--good:#1a7f37;--warn:#b35900;--bad:#cf222e;--hl:#fff8c5}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--card:#161b22;--ink:#e6edf3;--mute:#8d96a0;--line:#30363d;--acc:#4493f8;--good:#3fb950;--warn:#d29922;--bad:#f85149;--hl:#3b2e00}}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.65 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:18px;margin:32px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}h3{font-size:15px;margin:16px 0 6px}
.sub{color:var(--mute);margin:0 0 16px}.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:12px 0}
.verdict{border-left:4px solid var(--acc)}.verdict li{margin:4px 0}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;margin:6px 0}
th,td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}th{background:var(--bg)}
code{font-size:12px;background:var(--bg);padding:1px 4px;border-radius:3px}
.c{border-left:4px solid var(--good);background:var(--card);padding:8px 12px;margin:8px 0;border-radius:4px}.w{border-left-color:var(--warn)}
.ui{display:grid;grid-template-columns:260px 1fr;gap:16px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:12px 0}
@media (max-width:640px){.ui{grid-template-columns:1fr}}
figure{margin:0}figure img{width:100%;border-radius:6px;border:1px solid var(--line)}figcaption{font-size:12px;color:var(--mute)}
.noimg{height:120px;display:flex;align-items:center;justify-content:center;border:1px dashed var(--line);border-radius:6px;color:var(--mute)}
.tag{display:inline-block;font-size:12px;padding:0 6px;border-radius:10px;border:1px solid var(--line);margin-right:4px}
.note{color:var(--mute);font-size:12px}
"""
H = []; w = H.append
w(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>阶梯礼包与一键全购</title><style>{css}</style></head><body><main>')
w('<h1>阶梯礼包代码现状 · 带一键全购的礼包界面盘点</h1>')
w('<p class="sub">2026-11-05 · 为鱼竿三档选界面用 · 只读（x3-project origin/dev_festival 3632a379b6e）· 截图：KB 现成实机录屏 / 实跑截图 / 效果图，没有的标「无图」</p>')

w('<div class="card verdict"><b>结论</b><ul>')
w('<li><b>「三档 + 一键全购」现成就有：</b>组合礼包界面 <code>UICombinationPack</code>（ChainPack mode 5）。「超值1+1」就是这个样子：3 列阶梯 + 底部「一键全购 $49.99（划线 $99.97）」，实机截图见下。<b>不用给 UITieredPack 加全购按钮。</b></li>')
w('<li><b>皮肤阶梯礼包 <code>UITieredPack</code>（mode 4）现在不能全购：</b>服务端和客户端的全购校验只放行 mode 3 / 5 / 7。要加需要放开两行校验 + 改 prefab 加按钮 + 抄约 60 行按钮逻辑，约 2~2.5 人天，而且这个 prefab 被 10 个典藏 / 装饰 / 门票礼包共用，都要回归。</li>')
w('<li><b>现役所有一键全购都是独立 SKU</b>（单独的全购礼包号和价格，一般比三档之和便宜），<b>而且只要单买过任一档，全购就不能用了</b>。服务端发货时把每档的奖励都发一遍，并把每档标成已买。</li>')
w('<li><b>3735 黑五特惠没有一键全购：</b>它是 3 档平行、切换着买，不是「链式全购」。每日 920 的全购走的是鉴藏册每日礼包界面 <code>UICardBookDailyPack</code>。</li>')
w('<li><b>不管选哪个界面，挂到钓鱼上都要改钓鱼判竿</b>（链式礼包买了钓鱼认不到，见《X3鱼竿三档_代码可行性.md》第五节，状态层 1~1.5 人天）。</li>')
w('<li><b>自动档「把剩余鱼饵全钓完，一次最多 50 条」：</b>不能纯配置。鱼竿表填 50 是配置；但客户端现在发的是玩家选的条数，鱼饵不够会报「鱼饵不足」，要改客户端 1 处，约 3 行代码。服务端不用改。见第三节。</li>')
w('</ul></div>')

# 一、UITieredPack
w('<h2>一、阶梯礼包 UITieredPack（mode 4）代码现状</h2>')
w('<div class="ui">' + img('tiered.jpg', '实机：万圣「哈妮·万圣魔女 典藏礼包」（UITieredPack，本地服录屏 2026-10-12）') + '<div>')
w('<p><b>能做什么：</b></p><ul>'
  '<li>链式礼包固定 <b>3 档</b>，蓝 / 紫 / 金三根柱子（<code>client/Assets/Scripts/UI/UITieredPack.cs:293-320</code> 写死 Unit1~3，第 4 档配了也不显示）。</li>'
  '<li><b>买了上一档才解锁下一档</b>：状态在 <code>UITieredPack.cs:70-92</code> 按 <code>GetBuyChainCount</code> 算，分已买 / 可买 / 锁定。</li>'
  '<li>顶部大图或视频背景（<code>RefreshVideo</code> <code>:322</code>），皮肤类可以带「互动预览」入口（<code>:378</code>）。</li>'
  '<li>入口：活动 HUD（<code>UIHelper.Activity.cs:655-663</code>）、商城子页（<code>UIRecharge.cs:217</code>）、自动弹脸（<code>UIHelper.Pay.cs:1419</code>）。</li></ul>'
  '<p><b>不能做什么：</b>没有一键全购按钮；不能多于 3 档；不能平行买（必须按顺序）。</p>')
w('<p><b>在用的（ChainPack 第 7 列 = 4）：</b>典藏礼包 715 月影华裳 / 717 万圣魔女 / 718 亡灵花祭 / 907 黑天鹅 / 908 秋林宁芙；装饰礼包 647 夏日 / 648 尼罗 / 700 深海居所 / 706 马戏 / 714 周年垂钓（已关）；寻宝门票特惠 708 / 709（已关）。</p>')
w('</div></div>')
w('<h3>给 UITieredPack 加「一键全购」要改什么</h3><div class="tw"><table><tr><th>层</th><th>改哪里</th><th>说明</th><th>人天</th></tr>')
w('<tr><td>算法</td><td>—</td><td>无新算法：全购发货是通用逻辑（<code>server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs:2785</code> 起，把每档奖励逐个发一遍，并把每档 <code>purchaseNums</code> +1）</td><td>0</td></tr>')
w('<tr><td>状态</td><td>服务端 <code>GiftMeta.cs:1930-1931</code>；客户端 <code>client/Assets/Scripts/Entity/Player/Gift/GiftMeta.cs:791-792</code>（预校验）、<code>:1518</code>（红点）</td><td>全购校验现在只放行 mode 3 / 5 / 7，要把 mode 4 加进去，各 1 行</td><td>0.25</td></tr>')
w('<tr><td>接线</td><td><code>client/Assets/Res/UI/Prefab/ActvMecha/UITieredPack.prefab</code> 加全购按钮节点；<code>UITieredPack.cs</code> 照 <code>UICombinationPack.cs:137-180、183-195、234-260、308</code> 抄显隐 / 价格 / 划线 / 「单买会终止全购」确认弹窗 / 下单（约 60 行）</td><td>只在 <code>CustomParameters[1]</code> 配了全购包时显示，不影响现有 10 个链；但 prefab 共用，要回归典藏 / 装饰两类布局（视频背景下按钮放哪也要定）</td><td>1.5~2</td></tr>')
w('<tr><td colspan="3"><b>合计</b>（服务端 Hotfix + 客户端 DLC；prefab 改动以实机为准）</td><td><b>约 2~2.5</b></td></tr></table></div>')
w('<div class="c w">更省的做法：鱼竿三档直接用已有全购的 <code>UICombinationPack</code>，只配 ChainPack（mode 5，<code>CustomParameters[1]</code> = 全购包），界面不用改代码。缺口是「鱼竿说明」：组合礼包顶部只会按 <code>[2]/[3]</code> 显示英雄 / 皮肤 spine，没有放「一次钓 5 / 10 条、跳过动画」说明的地方，要么接受只看奖励格子，要么加一个展示分支（含在可行性报告方案 B 的接线工作量里）。</div>')

# 二、盘点
w('<h2>二、现役带「一键全购」的礼包界面</h2>')
w('<p class="note">「独立 SKU」= 全购是另一个礼包号 / 另一个价；「买过单档后」= 单买了任一档后还能不能全购。服务端统一校验在 <code>GiftMeta.cs:1927-1966</code>：任一付费档已买满就拒绝全购（<code>ErrCodeGiftBuyAllNotAvailable</code>）。</p>')
UIS = [
    ('UICombinationPack 组合礼包（mode 5）', 'comb_675.jpg', '实机：「超值1+1」海瑟 3 档 $19.99 / $29.99 / $49.99 + 一键全购 $49.99（划线 $99.97）',
     '<code>client/Assets/Scripts/UI/Recharge/UICombinationPack.cs</code> · prefab <code>Recharge/UICombinationPack.prefab</code>',
     '独立 SKU：<code>ChainPack.CustomParameters[1]</code>（675 → 2023004，676 → 2023008）。',
     '不能。<code>UICombinationPack.cs:179</code> 任一档已买就隐藏全购；全购还在时点单买，先弹「单买会终止全购」确认（<code>:183-195</code>）。',
     '675 / 676 超值1+1（带全购）；707 / 713 高级扭蛋券（没配全购，见下图）；950~952 3735 黑五特惠（没配全购，平行切档）。<b>最接近「阶梯 + 一键全购」的现役界面。</b>'),
    ('UICombinationPack 未配全购的样子', 'comb_707.jpg', '实机：「高级扭蛋券礼包」同一界面，<code>[1]</code> 没配全购包 → 只有 3 档，没有全购条',
     '同上', '—', '—', '说明全购条是按配置开关的，不改代码。'),
    ('UICardBookDailyPack 鉴藏册每日礼包', 'cardbook_daily.jpg', '实跑：节日集卡册每日礼包，三档竖排 + 底部「一键全购 499（划线 897）」（2026-10-28 原型实跑）',
     '<code>client/Assets/Scripts/UI/CardBook/UICardBookDailyPack.cs</code>',
     '独立 SKU：<code>[1]</code>（920 → 2081004）；持黑金鉴赏证权益时换成权益价包 <code>[6]</code>（2081005），两端都走 <code>GiftUtils.ResolveBuyAllPackID</code>。',
     '不能。三档平行可买（<code>[4]=1</code>），但全购只在三档都没买时可用（<code>UICardBookDailyPack.cs:28-31</code>）。',
     '920 感恩鉴赏每日礼包（每天刷新）。'),
    ('3735 黑五特惠（UICombinationPack 商店风格）', '3735_v52.jpg', '效果图 v5.2（不是实机）：海妖期，三档 $19.99 / $49.99 / $99.99 切换选择，<b>没有全购</b>',
     '同 UICombinationPack，<code>[7]</code> 商店场景风格（<code>UICombinationPack.cs:157</code>）', '<b>没有全购</b>（950~952 的 <code>[1]=0</code>）。', '—（平行切档：<code>[4]=2</code>，<code>TierPricePreference</code>）',
     '950 海妖驯养 / 951 传奇信物 / 952 船只材料。'),
]
for name, pic, cap, code, sku, after, users in UIS:
    w(f'<div class="ui">{img(pic, cap)}<div><h3>{name}</h3><p>{code}</p><p><b>全购：</b>{sku}</p><p><b>买过单档后还能全购吗：</b>{after}</p><p><b>在用：</b>{users}</p></div></div>')

w('<h3>其余带全购的界面（KB 里没找到截图）</h3><div class="tw"><table><tr><th>界面</th><th>代码</th><th>全购逻辑</th><th>图</th></tr>')
REST = [
    ('UIMultiTierPack 多档位连购（mode 3）', 'UI/Recharge/UIMultiTierPack.cs:256、291-300、356、380', '独立 SKU <code>[1]</code>；只有停在第一档（没买过）时可全购。在用：679 艺术大师·斯隆、856~858 武装碎片'),
    ('UIMemoryCardTierPack 回忆卡阶梯（mode 7）', 'UI/Recharge/UIMemoryCardTierPack.cs:301、317-319、598', '独立 SKU <code>[1]</code>；买过任一付费档就不能全购（免费档不算）。在用：702 相片墙首展（6 档，<code>[1]</code> = 124007）'),
    ('UIMemoryPhotoWallPack 相片墙礼包', 'UI/Date/UIMemoryPhotoWallPack.cs:175、210-212、299', '同 mode 7：独立 SKU，没买过才可全购'),
    ('UIShipPack 船只礼包', 'UI/Ship/UIShipPack.cs:27-29、71、120-121', '独立 SKU <code>[1]</code>；所有档剩余次数都 ≥1 才可全购；技能豪礼链不可全购时横幅保留、按钮置灰'),
    ('UIActvKvkSupply 魔海补给（KVK 月卡）', 'UI/Actv/UIActvKvkSupply.cs:20-21、190、264', '活动自己的逻辑：本赛季从没买过才显示一键全购（现价 + 划线原价 = 单价 × 次数）；先单买会确认「之后不能一键全购」'),
    ('UIActivityNewQueue 新队列礼包', 'UI/Actv/UIActivityNewQueue.cs:299-320', '活动自己的逻辑：一键购买礼包本身已买，或任一页签的单包已买，就隐藏；伪原价 = 各页签单包价之和（只用于显示）'),
    ('UIRechargeDailyPack 系统每日特惠', 'UI/Recharge/UIRechargeDailyPack.cs:109', '底部一键全买（鉴藏册每日礼包照它的布局做的）；全购口径未细核'),
]
for a, b, c in REST:
    w(f'<tr><td>{a}</td><td><code>{b}</code></td><td>{c}</td><td>无图</td></tr>')
w('</table></div>')

# 三、自动档
w('<h2>三、自动档「把剩余鱼饵全钓完，一次最多 50 条」</h2>')
w('<div class="card"><p><b>不能纯配置，要改客户端约 3 行；服务端不用改。</b></p><ul>'
  '<li>配置：自动竿 21219123 的 <code>MaxCatchCount</code> 填 50（现在就是 50）。</li>'
  '<li>现状：客户端点开始时，发的是玩家在倍数框里选的条数 <code>mCount</code>（<code>client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs:145</code>）。鱼饵比 <code>mCount</code> 少时，服务端回「鱼饵不足」（<code>server/.../FishingGame/Catch.cs:47</code>），客户端弹获取途径（<code>UIActivityFishGame.cs:146-149</code>），不会自动按剩余鱼饵钓。</li>'
  '<li>改法：自动模式下把发出去的条数改成 <code>min(当前鱼饵, rod.MaxCatchCount)</code>，鱼饵为 0 时仍走原来的「鱼饵不足」提示。约 3 行。服务端的「条数 ≤ 竿上限」「鱼饵 ≥ 条数」两条校验本来就满足，不用动。</li>'
  '<li>连带问题：自动竿上限 50，倍数框会多出「x50」，手动小游戏也能一次钓 50 条。要不要限制「只有跳过时才按 50 钓」，请用户定；限制的话客户端倍数框再改约 2 行。</li>'
  '<li>工作量：算法 0 / 状态 0 / 接线 0.25 人天（含实机验：鱼饵 37 → 钓 37 条，鱼饵 80 → 钓 50 条，鱼饵 0 → 提示）。客户端 DLC。</li></ul></div>')

w('<h2>四、来源</h2><div class="card note"><ul>'
  '<li>代码 / 配置：<code>git -C C:\\x3-project show origin/dev_festival:&lt;路径&gt;</code>（3632a379b6e）。ChainPack 模式取 <code>Pack__ChainPack.tsv</code> 第 7 列 CustomParameters 首位。</li>'
  '<li>截图：<br>'
  'UITieredPack = <code>D:\\KB_录屏过程稿\\产出-数值设计\\X3_8-10月节日需求\\万圣录屏验收_20261011\\review_r22_49.99典藏礼包互动.mp4</code> 第 8 秒抽帧；<br>'
  'UICombinationPack = <code>X3_11月黑五节日\\第3包_20261030\\3735黑五特惠_20261104\\专属界面_效果图_20261104\\ref\\chain_675.png / chain_707.png</code>（实机）；<br>'
  '3735 = 同目录 <code>竖版图_v52\\01_海妖期_选豪华49.png</code>（效果图）；<br>'
  '鉴藏册每日 = <code>产出-交互原型\\X3_节日集卡册界面_20261026\\鉴赏家之路_原型\\实跑_v52_每日礼包_20261028.png</code>。</li>'
  '<li>生成脚本：同目录 <code>gen_buyall_page.py</code>。</li></ul></div>')
w('</main></body></html>')
out = os.path.join(D, '阶梯礼包与一键全购界面盘点_20261105.html')
open(out, 'w', encoding='utf-8').write('\n'.join(H))
print(out, os.path.getsize(out))
