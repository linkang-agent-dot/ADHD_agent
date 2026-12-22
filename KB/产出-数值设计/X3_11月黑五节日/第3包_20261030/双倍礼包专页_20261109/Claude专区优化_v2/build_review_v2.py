"""生成专区 v2 评审单文件 HTML（图片全部 base64 内嵌）。主选图在 SELECT 里指定；缺图的屏显示「待出图」。"""
from pathlib import Path
import base64, html, io, json

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
OUT = ROOT / '多倍券专区v2_分类与切档_效果图待确认_单文件.html'
SEL = json.loads((ROOT / 'selection_v2.json').read_text(encoding='utf-8')) if (ROOT / 'selection_v2.json').exists() else {}

def img(p, maxw=720):
    from PIL import Image
    p = Path(p)
    im = Image.open(p).convert('RGB')
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

def fig(key, title, fallback_layout=None):
    p = SEL.get(key)
    if p and Path(p).exists():
        src = img(p); cap = ('现役实机截图（本地服 3080）+ 手工贴 Codex 蓝金 ×2 券图标与角标，只示意位置，不是游戏已实现' if 'entry_marks' in str(p) else 'AI 换皮效果图（基于现役截图风格，不是游戏已实现）')
    elif fallback_layout and Path(fallback_layout).exists():
        src = img(fallback_layout); cap = ('现役实机截图（本地服 3080）+ 贴上 Codex 蓝金 ×2 券图标，只示意位置，不是游戏已实现' if 'entry_marks' in str(fallback_layout) else '结构布局稿（真图标+现役箭头贴图拼装，换皮图未就绪）')
    else:
        return f'<div class="fig miss"><div class="ph">待出图</div><p>{html.escape(title)}</p></div>'
    return f'<figure class="fig"><img src="{src}" alt="{html.escape(title)}"><figcaption><b>{html.escape(title)}</b><br><span>{cap}</span></figcaption></figure>'

def tag(kind):
    return {'u': '<span class="t u">用户已定</span>', 's': '<span class="t s">建议·待定</span>',
            'd': '<span class="t d">设计补全</span>', 'c': '<span class="t c">代码事实</span>'}[kind]

L = ROOT / 'layout_v23c'
E = ROOT / 'entry_marks'
ENTRY_ROWS = [
    ('A', '商城 → 酒馆特供（UIWeekSpecialPack，PackType=28）', '每日', '2810016 英雄美酒 $4.99 · 2810025 船只材料 $4.99 · 2810037 海妖驯养 $4.99 · 2810042 通用加速 $4.99 · 2810077 冒险阅历 $4.99'),
    ('A', '同上', '每周', '2810002 传奇信物 $9.99 · 2810030 船只养成 $19.99 · 2810043 通用加速 $9.99'),
    ('A', '同上', '每月', '2810006 传奇信物 $19.99 · 2810040 海妖驯养 $19.99 · 2810045 通用加速 $19.99'),
    ('B', '异国美酒 获取途径窗（UIItemObtain 内 UIIOPackContent，ItemObtain 735，ObtainType=7）', '左右箭头横向翻页', '11600 $19.99 · 11601 $59.99 · 11602 $99.99'),
    ('C', '海妖地牢 潮汐药水获取途径窗（同上组件，ItemObtain 100525，由 UIHelper.Mecha 打开）', '左右箭头横向翻页', '4903005 $0.99 · 4903006 $1.99 · 4903007 $2.99（同窗还有 4903008 $4.99，不在白名单）'),
    ('D', '速效治疗药水 获取途径窗（同上组件，ItemObtain 875）', '左右箭头横向翻页（实机截图确认）', '19220 $1.99 · 19221 $9.99'),
]

def build():
    rows = ''.join(f'<tr><td><b>{g}</b></td><td>{html.escape(w)}</td><td>{html.escape(t)}</td><td>{html.escape(s)}</td></tr>' for g, w, t, s in ENTRY_ROWS)
    css = '''
:root{--bg:#f4ecdf;--card:#fffaf1;--ink:#3b2716;--mute:#7a6450;--line:#dcc7a5;--u:#2f7d1e;--s:#b06a00;--d:#5a5a8a;--c:#2a6f8a}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1f1a15;--card:#2a231c;--ink:#f1e6d6;--mute:#bba98f;--line:#4a3d2f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Microsoft YaHei",system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 60px}h1{font-size:26px;margin:0 0 6px}h2{font-size:21px;margin:36px 0 10px;border-left:5px solid #b8862f;padding-left:10px}h3{font-size:17px;margin:22px 0 8px}
.lead{color:var(--mute)}.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:12px 0}
.t{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;color:#fff;margin-right:6px;vertical-align:1px}.t.u{background:var(--u)}.t.s{background:var(--s)}.t.d{background:var(--d)}.t.c{background:var(--c)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}.fig{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
.fig img{width:100%;display:block;border-radius:6px}.fig figcaption{font-size:14px;margin-top:6px}.fig figcaption span{color:var(--mute);font-size:12px}
.miss{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:260px;color:var(--mute)}.miss .ph{font-size:22px}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:14px}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{background:rgba(184,134,47,.15)}
ul{margin:6px 0;padding-left:20px}li{margin:3px 0}.wrap{overflow-x:auto}
'''
    body = f'''
<h1>多倍券专区 v2.3：活动页（领券 + 专区）+ HUD 入口（效果图待确认）</h1>
<p class="lead">只是效果图，游戏里没有实现。没改代码、prefab、配置。19 个 SKU 和数量取自经营报告 ground_truth.json。标签说明：{tag('u')}用户说过的 {tag('d')}之前设计里补全的默认规则 {tag('s')}这次新提的建议，需要用户拍板 {tag('c')}查代码/配置得到的事实。</p>

<div class="box" style="border-left:5px solid var(--u)"><p><b>v2.1 新口径</b>{tag('u')}用户原话：「首先我们这个应该都是本期限购 1，我们的制作方式应该是新做一个翻倍的礼包，只是表现不一样。然后翻倍的理解应该是道具 ×2 这种理解概念。」</p>
<ul><li>专区卖的是<b>新建的翻倍礼包</b>（新 SKU），不是在原礼包结算时才翻倍。</li>
<li>每个翻倍包都是<b>本期限购 1</b>，买完显示「已购买」。</li>
<li>{tag('u')}<b>只有核心道具翻倍</b>，按英雄美酒礼包 2810016 的思路：翻倍包 = 英雄美酒 ×8（原 ×4）+ 冒险阅历 6,000（原 3,000）+ 钻石 2,500（不变）+ 100 VIP 点数 ×25（不变）。核心道具以 ground_truth.json 里每个 SKU 的 bonus_items 为准，unchanged_items（钻石、VIP、积分）保持原量。</li>
<li>{tag('u')}<b>卡片只放图标和数量，跟现役礼包格子一样</b>，不写道具名（点图标看 tips），不写解释文字。<b>翻倍区</b>：核心道具，正常大小的格子排在金色底条上，每格右上角红色「×2」，格子上的数量是翻倍后的数量。<b>不翻倍区</b>：钻石、VIP 点等，跟在后面，格子小一号，不加任何标记，也不写「不翻倍」「原量」。<b>礼包全部内容都列出来</b>，加速礼包拆成 1h / 5m / 1m 三格，地牢药水包按实际药水列格子。</li>
<li>{tag('u')}<b>礼包卡购买区四件套</b>（照现役所有礼包的统一做法）：①价格按钮；②档位标识（左右箭头 + 档位点）；③积分条：价格按钮下挂的奶油色小条（礼包图标 + 数字），数值 = 原礼包价位在 <code>Pack__PackPrice.Points</code> 里配的积分（每 $1 = 10 点，如 $4.99 = 50、$19.99 = 200、$59.99 = 600），这是礼包自带的展示项，和「翻倍包不计入累充」是两回事；④双倍券提示：蓝金 ×2 小券压在价格按钮右下角（已购买的卡不显示）。</li>
<li>{tag('u')}券的图标统一用 Codex 出的蓝金 ×2 券：专区顶部的券数量、每张卡价格下面的「×1」、原入口的标识都用它。原入口<b>只放券图标，不配文字</b>。</li>
<li>原礼包自己的限购、刷新周期、链式顶档，不再影响翻倍包。</li>
<li>{tag('u')}<b>翻倍礼包不计入累充</b>：买翻倍包的金额不算进节日累充等任何累计充值进度；原价买原礼包照常计入。</li>
<li>{tag('u')}<b>专区有单独的主界面 HUD 入口</b>：蓝金 ×2 券图标，放进现役 HUD 图标列，显示红点或券数量，点了直接进本活动「礼包专区 / 推荐」。效果图见第 0 节。</li></ul></div>

<h2>0. 活动框架与入口（v2.3）</h2>
<div class="box">
<p>{tag('u')}<b>做成活动界面，不是独立商城页</b>，从主界面 HUD 的 ×2 券图标进入。</p>
<p>{tag('c')}<b>框架用的现役界面</b>：外层是 <code>UIActvMainPanel</code>（顶部活动组标题栏 + 底部子活动页签栏 + 左下返回箭头，和周年庆、马戏节的活动组一样）；两个子页共用 <code>UIActvTaskTemplate</code> / <code>UIActvCumRecharge</code> 的 Top 区：<code>Root/Animation/Top</code> 下的标题 <code>txt_title</code>、说明 <code>txt_desc</code>、倒计时 <code>Time</code>，规则按钮 <code>Top/btn_info</code>（黄色「!」）。</p>
<ul><li><b>「领券」页签</b> {tag('u')}：<b>严格照现役 <code>UIActvTaskTemplate</code> 任务界面</b>，只替换文字和奖励图标，不加自创元素。6 条任务，每条奖励 1 张蓝金 ×2 券：累计登录 1 / 2 / 3 天；活动期间累充 $5 / $20 / $100（按普通累充名单算，所有正常付费都计入）。<b>任务行不显示进度</b>（不写 $x/$5，也不放进度条），只保留任务描述、奖励券、按钮三态：前往 / 领取 / 已领取。积分条只放在礼包专区的卡片上，领券页不放。<b>做法</b>：底图是 eb 实机截的 UIActvTaskTemplate（酒馆活动组·食材囤积，通用木纹组框，bridge 确认类名），「领取」绿按钮和「已领取」绿勾取自同类名的航海累充三态截图。只替换了标题栏文字和资源位、横幅标题 / 倒计时 / 说明、行标题、奖励格（券 x1）、按钮状态、底部两个页签；行底板、横幅画、按钮、页签框都是原图像素。去掉了左侧 buff 词条按钮（本活动不挂词条）。现役「领取」是一键全领。之前 AI 出的领券图已作废。</li>
<li><b>「礼包专区」页签</b>：就是前面的礼包卡页，顶部多一排分类页签。</li>
<li>{tag('u')}<b>礼包专区横幅描述</b>：「黑五专享！限时礼包双倍奖励！」（领券页描述不变：「完成任务领取双倍券，在礼包专区购买翻倍礼包」）。</li>
<li>{tag('u')}<b>底部页签图标</b>：「领券」用蓝金 ×2 券，「礼包专区」用客户端现役通用礼包图标 <code>NewSprite/Common/Icon/common_icon_pack.png</code>（没有新画；AI 图里画成的绿礼盒已统一替换成它）。</li>
<li><b>HUD 入口</b> {tag('u')}：蓝金 ×2 券图标放进主界面活动图标网格，尺寸、底座、标签字样照同一网格的邻居，右上角是红底白字的券数量角标（照「储物箱 2」的样式）。截图里第 4 行第 5 列原来是 eb 测 3735 时 GM 开的测试宝箱，不是现役入口，这张图里用它的位置示意；正式排序按 HUD 的配置走。点图标直接打开本活动，默认停在「专区 / 推荐」。</li></ul>
</div>
<div class="grid">{fig('H1', '主界面 HUD：×2 券图标 + 券数量角标', E/'H1_主界面HUD入口.png')}{fig('T2', '领券页签：现役 UIActvTaskTemplate 实机截图原样替换（不显示进度；前往 / 领取 / 已领取）')}{fig('S1', '专区页签 · 推荐：点 HUD 进来的默认状态', L/'S1_推荐_券入口默认_布局.png')}</div>

<h2>1. 分类结构</h2>
<div class="box">
<p>{tag('u')}19 个 SKU 不变；同类礼包合成一张卡，多价位能切换；从原礼包进来时优先显示原来那一档。</p>
<p>{tag('u')}专区顶部 <b>3 个分类页签：推荐 / 英雄 / 船只与海妖</b>（用户 11-09 定），代替原来 10 张卡一页两列堆在一起：</p>
<ul><li><b>推荐</b> {tag('u')}：按近 30 天 GMV（ground_truth.json 的 sales30）挑销量靠前的，同类合成一张卡，按 GMV 顺序排：速效治疗药水（19220 $7,413 / 19221 $6,194）→ 异国美酒（11600 $5,297 / 11601 $3,359 / 11602 $1,500）→ 通用加速（2810042 $1,098，默认停这一档，箭头可切到 9.99 / 19.99）→ 英雄美酒（2810016 $1,048）。这些 SKU 在其他页签照样出现。</li>
<li><b>英雄</b>：异国美酒（3 档）、传奇信物（2 档）、英雄美酒、冒险阅历</li>
<li><b>船只与海妖</b>：船只材料、船只养成、海妖驯养（2 档）、地牢药水（3 档）</li></ul>
<p>{tag('s')}从 HUD 进来时默认停在「礼包专区 / 推荐」；从原礼包进来时，直接跳到那个礼包所在的分类页签。</p>
</div>
<div class="grid">{fig('S6', '英雄｜从酒馆特供传奇信物 $9.99 跳进来', L/'S6_英雄_从酒馆特供传奇信物9.99跳入_布局.png')}{fig('S3', '船只与海妖｜单档不显示箭头和圆点，地牢药水含已购买', L/'S3_船只与海妖_含已购买_布局.png')}</div>

<h2>2. 非文字切档</h2>
<div class="box">
<p>{tag('c')}用的是 ItemObtain 礼包区现成的左右箭头贴图（img_ledger_anniu_jiantou2，节点 Arrow/Left、Arrow/Right）。现役 ItemObtain 的规则是只有 1 档就隐藏箭头，翻到最后一档后会回到第一档。</p>
<p>{tag('s')}专区里箭头夹在价格按钮两边，下面加档位圆点（亮的那个是当前档），去掉「切换档位」文字按钮。价格还是在按钮上，字号不变。</p>
<ul><li><b>单档</b>：不显示箭头和圆点。</li>
<li><b>首档 / 末档</b>：{tag('u')}到头那一侧的箭头变灰，不循环（用户 11-09 定；和 ItemObtain 现在的循环翻页不同）。</li>
<li><b>已购买的档</b>：{tag('u')}翻倍包本期限购 1，买完价格按钮变灰，下面写红字「已购买」。箭头照常可以点，玩家能切到别的档。</li>
<li><b>和原礼包脱钩</b>：{tag('u')}翻倍包是新 SKU，原礼包买没买、是不是链式礼包顶出了下一档，都不影响专区里这一档能不能买，只看翻倍包本期是否已经买过。</li></ul>
<p>{tag('d')}切档后马上重新判断：有没有可用的券、翻倍包本期是否已买。不满足就按钮变灰并写出原因。</p>
</div>
<div class="grid">{fig('S5', '切档状态对照：首档 / 中间档 / 末档 / 已购买（单档见船只页）', L/'S5_切档状态对照_布局.png')}</div>

<h2>3. 从原礼包跳进专区并定位</h2>
<div class="box">
<p>{tag('u')}点「双倍购买」后跳到专区，定位到原来的 SKU 和价位，这一步不扣钱也不扣券。引导弹窗沿用用户已经基本认可的那张，不重做。</p>
<p>{tag('d')}跳进来时自动打开目标页签，滚动到那张卡，选中原来那一档，卡片用金边高亮 + 「刚才的礼包」角标，大约 2 秒后淡出。之后玩家自己切档、切页签，都不会再跳回按 R 级推荐的默认档。</p>
<p>示例：在异国美酒获取途径窗点 $59.99 → 引导弹窗选「双倍购买」→ 专区打开「英雄」页签，异国美酒卡排在最前，停在 $59.99（3 个圆点中间那个）。</p>
</div>
<div class="grid">{fig('B1', '① 原入口：异国美酒获取途径窗（按钮上方 ×2 券图标）', E/'B1_异国美酒获取途径_标识位.png')}{fig('POPUP', '② 沿用的引导弹窗（用户已基本认可，没改）')}{fig('S2', '③ 专区：英雄页签，定位异国美酒 $59.99', L/'S2_英雄_从异国美酒59.99跳入_布局.png')}</div>

<h2>4. 原礼包入口分类（19 SKU）</h2>
<div class="box"><p>{tag('c')}以下来自配置（Pack.PackType、Pack__WeekSpecial、ItemObtain__ItemObtain）和客户端代码，<b>没有在实机上验证过</b>。这张表只说明<b>原礼包在哪个界面卖</b>（也就是标识出现的位置和跳转的起点）；专区里实际卖的是对应的新翻倍包。B、C、D 用的是同一个 prefab（UIItemObtain.prefab 里嵌套的 UIIOPackContent.prefab），实机截图确认 D（速效治疗药水）也是一行左右翻页，所以出图按 2 组：A 酒馆特供、B/C/D 获取途径窗。代码里 verticalPackSlots 竖排只在从顶部资源栏或晋升之路受伤界面打开 57005 时生效，这次不涉及。</p>
<p>{tag('u')}原礼包的限购、刷新周期、链式顶档只决定<b>原入口当前显示哪个 SKU</b>。标识显示的条件是：这个 SKU 在 19 个里、玩家有券、对应的翻倍包本期还没买。</p></div>
<div class="wrap"><table><tr><th>组</th><th>界面 / 依据</th><th>页签或布局</th><th>SKU</th></tr>{rows}</table></div>

<h2>5. 各入口：标识位置 → 两个选项 → 跳进专区</h2>
<div class="box">
<p>标识样式来自 Codex（道具与原礼包标识_v1 的蓝金 ×2 券）。这里负责把它放到各个入口、点了以后怎么走、跳进专区定位到哪里。</p>
<p>{tag('u')}<b>原入口标识 = Codex 的蓝金 ×2 券图标，只要图标、不要文字。</b><b>酒馆特供：压在购买按钮右下角</b>（v2.2 用户定），凡是在 19 个 SKU 里、当前能买的卡都放一个；已售罄或不在名单里的卡不放；「钥匙 +1」「剩余购买次数」两行不动。<b>获取途径窗：放在价格按钮正上方</b>（用户确认没问题，保持不变）。</p>

<p><b>A 酒馆特供</b>：每日、每周、每月三个页签用同一个图标和位置。只有在 19 个 SKU 里、玩家有券、而且对应翻倍包本期还没买时才显示。原礼包买完以后，如果链式礼包顶出了下一档（例如 2810003），这一档没有对应的翻倍包，也不显示。每周、每月页签里的「英雄美酒礼包」「冒险阅历礼包」「传奇技能书礼包」是周档 / 月档或不在名单里，不显示（图上灰色标注）。点价格按钮弹出引导弹窗，选「双倍购买」后跳到对应页签和卡片，例如每周的传奇信物 $9.99 → 英雄页签 / 传奇信物 / 第 1 档（见下面 A 组第一排）。</p>
<p><b>B / C / D 获取途径窗（左右翻页）</b>：券图标放在价格按钮正上方，跟着当前翻到的档显示或消失，窗口里不加按钮。C（地牢潮汐药水）测试号等级不够截不到，和 B 是同一个组件，只有一处差异：翻到 4903008（$4.99）时不显示图标（没有对应的翻倍包），点击直接走原来的购买。</p>
<p>点击后怎么走：{tag('u')}<b>跳进专区，定位到原 SKU 那一档再买</b>，不在获取途径窗里当场买（用户 11-09 定，和酒馆特供同一条规则）。流程：获取途径窗点价格 → 引导弹窗选「双倍购买」→ 打开本活动「专区」，切到该礼包所在分类页签，金边定位到同一档 → 在专区按价格按钮购买。关掉专区回到获取途径窗。</p>
</div>
<h3>A 组：酒馆特供 → 引导弹窗 → 专区定位</h3>
<div class="grid">{fig('A2', '① 每周页签：只有传奇信物有券图标（按钮右下角）', E/'A2_每周_标识位.png')}{fig('POPUP', '② 引导弹窗（沿用，文案换成对应礼包）')}{fig('S6', '③ 专区：英雄页签，定位传奇信物 $9.99', L/'S6_英雄_从酒馆特供传奇信物9.99跳入_布局.png')}</div>
<div class="grid">{fig('A1', '每日页签：英雄美酒 / 冒险阅历 / 船只材料都有标识', E/'A1_每日_标识位.png')}{fig('A3', '每月页签：只有传奇信物有标识', E/'A3_每月_标识位.png')}</div>
<h3>B/C/D 组：获取途径窗 → 引导弹窗 → 跳进专区定位原档</h3>
<div class="grid">{fig('B1', '① B 异国美酒获取途径窗（C 地牢同组件，借用示意）', E/'B1_异国美酒获取途径_标识位.png')}{fig('POPUP', '② 引导弹窗选「双倍购买」（沿用）')}{fig('S2', '③ 跳进专区英雄页签，定位异国美酒 $59.99，在这里买', L/'S2_英雄_从异国美酒59.99跳入_布局.png')}</div>
<div class="grid">{fig('D1', 'D 速效治疗药水获取途径窗：同一组件、同一位置，流程同上（跳到推荐页签的治疗药水卡）', E/'D1_治疗药水获取途径_标识位.png')}</div>

<h2>6. 已定规则</h2>
<div class="box"><p><b>已定</b>（用户 11-09 拍板）：</p><ul>
<li>{tag('u')}专区分类 3 个页签：推荐 / 英雄 / 船只与海妖。</li>
<li>{tag('u')}切档箭头到头变灰，不循环。</li>
<li>{tag('u')}从获取途径窗点「双倍购买」→ 跳进专区，定位到原 SKU 那一档再买，不当场买。</li>
<li>{tag('u')}翻倍包和原礼包同价；买一次扣 1 张券，没券买不了；每个翻倍包本期限购 1。</li>
<li>{tag('u')}<b>R 级默认档</b>：每个 R 级默认停在这一类里该 R 级买得最多（订单占比最大）的那个 SKU 价位。<b>映射表见 Codex 方案</b>（图上默认停的档只是示意）。从原礼包跳进来时仍以原 SKU 那一档优先。</li>
<li>{tag('u')}推荐页签里的通用加速保持三档可切（$4.99 / $9.99 / $19.99）。</li>
<li>{tag('u')}翻倍礼包不计入累充。</li>
</ul></div>
'''
    OUT.write_text(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>多倍券专区 v2.3</title><style>{css}</style></head><body><main>{body}</main></body></html>', encoding='utf-8')
    print(OUT, OUT.stat().st_size)

if __name__ == '__main__':
    build()
