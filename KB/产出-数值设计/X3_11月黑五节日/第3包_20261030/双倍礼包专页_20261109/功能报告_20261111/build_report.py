# 双倍礼包（多倍券 3740）功能报告：给 +1/+2。单文件 HTML，截图全部 base64 内嵌。
import base64, io, sys
from pathlib import Path
from PIL import Image
SH = Path(r'D:\X3Coupon3740_Claude_20261110\shots3')
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r'D:\X3Coupon3740_Claude_20261110\report\双倍礼包_功能报告_20261111.html')

def img(name, w=360):
    im = Image.open(SH / name).convert('RGB'); im = im.resize((w * 2, round(im.height * w * 2 / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82)
    return '<img src="data:image/jpeg;base64,%s" alt="">' % base64.b64encode(b.getvalue()).decode()

def fig(name, cap):
    return '<figure>%s<figcaption>%s</figcaption></figure>' % (img(name), cap)

SKU = [
    ('推荐 · 1', '速效治疗药水', '19220 $1.99 / 19221 $9.99', '全档 $1.99', '仅推荐'),
    ('推荐 · 2', '异国美酒', '11600 $19.99 / 11601 $59.99 / 11602 $99.99', '全档 $19.99', '英雄'),
    ('推荐 · 3', '通用加速', '2810042 $4.99 每日 / 2810043 $9.99 每周 / 2810045 $19.99 每月', '全档 $4.99', '仅推荐'),
    ('推荐 · 4', '英雄美酒', '2810016 $4.99 每日', '—', '英雄'),
    ('—', '传奇信物', '2810002 $9.99 每周 / 2810006 $19.99 每月', '小/中R $9.99，大/超R $19.99', '英雄'),
    ('—', '冒险阅历', '2810077 $4.99 每日', '—', '英雄'),
    ('—', '船只材料', '2810025 $4.99 每日', '—', '船只与海妖'),
    ('—', '船只养成', '2810030 $19.99 每周', '—', '船只与海妖'),
    ('—', '海妖驯养', '2810037 $4.99 每日 / 2810040 $19.99 每月', '全档 $4.99', '船只与海妖'),
    ('—', '地牢药水', '4903005 $0.99 / 4903006 $1.99 / 4903007 $2.99', '小/中/大R $2.99，超R $1.99（⚠待确认）', '船只与海妖'),
]
sku_rows = ''.join('<tr><td>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>' % r for r in SKU)

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>双倍礼包功能报告</title><style>
:root{{--bg:#f6f4ef;--card:#fff;--ink:#1f2328;--mute:#5f6670;--line:#e3ded3;--acc:#b8860b;--warn:#b42318}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#16181b;--card:#1f2226;--ink:#e8e6e1;--mute:#a3a8b0;--line:#33373d;--acc:#e0b54a;--warn:#ff8a80}}}}
:root[data-theme="dark"]{{--bg:#16181b;--card:#1f2226;--ink:#e8e6e1;--mute:#a3a8b0;--line:#33373d;--acc:#e0b54a;--warn:#ff8a80}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
main{{max-width:980px;margin:0 auto;padding:24px 16px 64px}}
h1{{font-size:26px;margin:0 0 4px}} h2{{font-size:19px;margin:32px 0 10px;padding-left:10px;border-left:4px solid var(--acc)}}
.sub{{color:var(--mute);margin:0 0 18px}} .tldr{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px}}
.tldr li{{margin:4px 0}} table{{width:100%;border-collapse:collapse;background:var(--card);font-size:14px}}
th,td{{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}} th{{background:color-mix(in srgb,var(--acc) 12%,var(--card))}}
.wrap{{overflow-x:auto}} .figs{{display:flex;flex-wrap:wrap;gap:14px}} figure{{margin:0;width:300px;max-width:100%}}
figure img{{width:100%;border-radius:8px;border:1px solid var(--line)}} figcaption{{font-size:13px;color:var(--mute);margin-top:4px}}
.warn{{color:var(--warn);font-weight:600}} .note{{color:var(--mute);font-size:13px}} code{{font-size:13px}}
</style></head><body><main>
<h1>黑五「双倍礼包」功能说明</h1>
<p class="sub">X3 · 活动组 3740（领双倍券 103740 + 礼包专区 103741）· 2026-11-11 本地服实机截图</p>

<div class="tldr"><b>一句话：</b>玩家做任务领「礼包双倍券」，在礼包专区用 1 张券，按原价买 19 个常购礼包的翻倍版（核心道具 ×2，每档本期限购 1 次）。
<ul>
<li><b>券供给封顶</b>：每期最多 6 张（登录 1/2/3 天各 1 张 + 累计充值 $5/$20/$100 各 1 张）。</li>
<li><b>推荐机制</b>：「推荐」页固定展示 4 类高频礼包；每类多价位时，按玩家官方 R 级预选默认档，玩家可左右切档。</li>
<li><b>SKU 选择</b>：19 个 SKU = 10 类原有可重复购买的物资包；30 天收入 $30,576、2,796 名买家（占付费玩家 39%），治疗药水 + 异国美酒占 77.7%。</li>
<li><b>不翻倍</b>：钻石、VIP、积分保持原量；双倍礼包计普通累充积分，不计节日累充。</li>
</ul></div>

<h2>一、界面全部内容</h2>
<div class="figs">
{fig('R_tasks.png', '① 领双倍券页：标题、倒计时、说明、规则按钮（右上）、6 个任务')}
{fig('R_rule.png', '② 规则弹窗（两页共用，4 条）')}
{fig('R_shop1.png', '③ 礼包专区 · 推荐')}
{fig('R_shop2.png', '④ 礼包专区 · 英雄')}
{fig('R_shop3.png', '⑤ 礼包专区 · 船只与海妖')}
{fig('R_guide.png', '⑥ 原礼包入口：有券时先弹「双倍购买 / 原价购买」')}
</div>
<div class="wrap"><table>
<tr><th>位置</th><th>内容</th></tr>
<tr><td>活动入口</td><td>主界面左侧 HUD「双倍礼包」；底部两个页签：<b>领双倍券</b> / <b>礼包专区</b></td></tr>
<tr><td>领双倍券页</td><td>说明：「完成任务领取礼包双倍券，在礼包专区购买指定礼包可获得双倍奖励！」<br>任务：累计登录 1/2/3 天、累计充值 $5/$20/$100，每个奖励 1 张券；可领 / 前往 / 已领三态（现役任务页）</td></tr>
<tr><td>规则弹窗</td><td>1. 活动期间完成任务可领券；2. 在礼包专区买指定礼包消耗 1 张券得双倍奖励；3. 仅带 ×2 标识的道具翻倍；4. 每张券生效一次，每个礼包每期限购 1 次</td></tr>
<tr><td>专区顶部</td><td>标题「双倍礼包」、倒计时、说明「黑五专享！限时礼包双倍奖励！」、×2 大券图、持有券数</td></tr>
<tr><td>专区分类</td><td><b>推荐</b>（4 类）/ <b>英雄</b>（4 类）/ <b>船只与海妖</b>（4 类）；异国美酒、英雄美酒同时出现在推荐和英雄</td></tr>
<tr><td>礼包卡</td><td>礼包名 · 本期限购 1 · 奖励格（核心道具右上红色 ×2）· 价格按钮 + 通用积分条 · 多价位时左右箭头 + 圆点（到头不循环）</td></tr>
<tr><td>按钮状态</td><td>有券：价格按钮直接购买（消耗 1 券）；<b>没券：显示「前往获取」，点击跳到领双倍券页</b>；买过：已购买</td></tr>
<tr><td>原入口联动</td><td>在酒馆特供等原入口点这 19 个原礼包时，若有券，弹窗二选一；选「双倍购买」跳专区并定位到对应档（卡片高亮 + 「刚才的礼包」）</td></tr>
</table></div>

<h2>二、礼包推荐机制</h2>
<div class="wrap"><table>
<tr><th>环节</th><th>规则</th><th>配置位置</th></tr>
<tr><td>推荐页展示哪些</td><td>只展示配了推荐序号的礼包类，按序号排：<b>速效治疗药水 → 异国美酒 → 通用加速 → 英雄美酒</b>（均为 30 天成交最多的品类）</td><td>ActvGiftCouponPack.RecommendedOrder（0 = 不进推荐）</td></tr>
<tr><td>英雄 / 船只与海妖页</td><td>按分类展示，类内按 Sort 排</td><td>ActvGiftCouponPack.Category / Sort</td></tr>
<tr><td>默认展示哪一档</td><td>同类多价位合成一张卡。进页面时按玩家<b>官方 R 级</b>（BI 下发：小R / 中R / 大R / 超R）查默认档；R 级拿不到时显示最低档</td><td>ActvGiftCouponRDefault（礼包类 × R 级 → 默认档）</td></tr>
<tr><td>玩家切档</td><td>左右箭头切换，本次打开期间记住选择，重开页面回到 R 级默认档；R 级只影响默认展示，不限制购买资格</td><td>客户端</td></tr>
<tr><td>原入口跳入</td><td>从原礼包跳进来时，定位到「刚才点的那一档」，优先于 R 级默认</td><td>客户端</td></tr>
</table></div>
<p><b>当前 R 级默认档：</b>多数类全档默认最低价（降低首单门槛）；例外两个：</p>
<ul><li>传奇信物：大R / 超R 默认 $19.99 每月档，小 / 中R 默认 $9.99 每周档。</li>
<li class="warn">地牢药水：超R 默认 $1.99，其余默认 $2.99。超R 反而更低，疑似配反，需数值确认。</li></ul>

<h2>三、SKU 选择机制</h2>
<p><b>选包原则</b>：挑游戏里<b>已有、可重复购买、按天 / 周 / 月刷新的固定物资包</b>，用券把老玩家拉回来买。下面几类不纳入：</p>
<ul><li>一次性解锁、链式买尽的包（破冰、队列）：后期不买是因为买完了，补贴也卖不回去。</li>
<li>储蓄罐、BP、月卡、每日全购、自选包：有独立的支付流程，没法套用翻倍。</li>
<li>钻石 / VIP / 充值积分不翻倍：只翻核心养成道具（卡上红色 ×2 的那几格）。</li></ul>
<p><b>数据依据</b>（2026-10-10 至 11-08，30 天）：19 SKU 收入 <b>$30,576</b>、5,884 笔、<b>2,796</b> 名买家（占全部付费玩家 39.2%）；治疗药水两档 4,345 笔、$13,607，异国美酒 $10,157，两类合计 77.7%。月度海妖驯养（2810040）30 天 0 成交，是用券拉动的观察点。</p>
<p><b>怎么卖</b>：19 个原包各新建一个同价翻倍包（3740001–019），每档本期限购 1、消耗 1 张券；核心道具在新包里直接配双倍，钻石 / VIP 原量。原包照常在原入口出售，互不影响。</p>
<div class="wrap"><table><tr><th>推荐位</th><th>礼包类</th><th>可切换价位（原 SKU）</th><th>R 级默认档</th><th>分类页</th></tr>{sku_rows}</table></div>

<h2>四、积分与风险</h2>
<ul><li><b>积分</b>：双倍礼包按普通礼包计普通累充积分（900）及各类付费积分，<b>不计节日累充</b>（902 白名单不含券包）。11-10 实机验证：买 $1.99 档 → 领券充值任务 0→20、通用累充 50→70、黑五累充不变。</li>
<li><b>券的循环上限</b>：买券包本身也计充值积分，会推进「累计充值 $5/$20/$100」领新券，但这 3 个任务每期各只给 1 张，单人每期最多多拿 3 张，且要真实花满 $100。</li>
<li><b>待确认</b>：<span class="warn">地牢药水超R默认档</span>；报告截图是本地服 QA 账号，券数和进度是演示状态。</li></ul>
<p class="note">口径来源：SKU 数据见 KB「X3_多倍券_SKU购买力对照_20261109」；选包依据见「礼包多倍券_白名单筛选_20261102」；配置以功能分支 feature/bf-coupon-3740-df-20261109 为准。</p>
</main></body></html>'''
OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(HTML, encoding='utf-8'); print(OUT, len(HTML))
