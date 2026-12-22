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
        src = img(p); cap = 'AI 换皮效果图（基于现役截图风格，不是游戏已实现）'
    elif fallback_layout and Path(fallback_layout).exists():
        src = img(fallback_layout); cap = '结构布局稿（真图标+现役箭头贴图拼装，换皮图未就绪）'
    else:
        return f'<div class="fig miss"><div class="ph">待出图</div><p>{html.escape(title)}</p></div>'
    return f'<figure class="fig"><img src="{src}" alt="{html.escape(title)}"><figcaption><b>{html.escape(title)}</b><br><span>{cap}</span></figcaption></figure>'

def tag(kind):
    return {'u': '<span class="t u">用户已定</span>', 's': '<span class="t s">建议·待定</span>',
            'd': '<span class="t d">设计补全</span>', 'c': '<span class="t c">代码事实</span>'}[kind]

L = ROOT / 'layout'
ENTRY_ROWS = [
    ('A', '商城 → 酒馆特供（UIWeekSpecialPack，PackType=28）', '每日', '2810016 英雄美酒 $4.99 · 2810025 船只材料 $4.99 · 2810037 海妖驯养 $4.99 · 2810042 通用加速 $4.99 · 2810077 冒险阅历 $4.99'),
    ('A', '同上', '每周', '2810002 传奇信物 $9.99 · 2810030 船只养成 $19.99 · 2810043 通用加速 $9.99'),
    ('A', '同上', '每月', '2810006 传奇信物 $19.99 · 2810040 海妖驯养 $19.99 · 2810045 通用加速 $19.99'),
    ('B', '异国美酒 获取途径窗（UIItemObtain 内 UIIOPackContent，ItemObtain 735，ObtainType=7）', '左右箭头横向翻页', '11600 $19.99 · 11601 $59.99 · 11602 $99.99'),
    ('C', '海妖地牢 潮汐药水获取途径窗（同上组件，ItemObtain 100525，由 UIHelper.Mecha 打开）', '左右箭头横向翻页', '4903005 $0.99 · 4903006 $1.99 · 4903007 $2.99（同窗还有 4903008 $4.99，不在白名单）'),
    ('D', '速效治疗药水 获取途径窗（同上组件，ItemObtain 875；57005 走 verticalPackSlots）', '两档竖排，无箭头', '19220 $1.99 · 19221 $9.99'),
]

def build():
    rows = ''.join(f'<tr><td><b>{g}</b></td><td>{html.escape(w)}</td><td>{html.escape(t)}</td><td>{html.escape(s)}</td></tr>' for g, w, t, s in ENTRY_ROWS)
    css = '''
:root{--bg:#f4ecdf;--card:#fffaf1;--ink:#3b2716;--mute:#7a6450;--line:#dcc7a5;--u:#2f7d1e;--s:#b06a00;--d:#5a5a8a;--c:#2a6f8a}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1f1a15;--card:#2a231c;--ink:#f1e6d6;--mute:#bba98f;--line:#4a3d2f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Microsoft YaHei",system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 60px}h1{font-size:26px;margin:0 0 6px}h2{font-size:21px;margin:36px 0 10px;border-left:5px solid #b8862f;padding-left:10px}
.lead{color:var(--mute)}.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:12px 0}
.t{display:inline-block;font-size:12px;padding:1px 8px;border-radius:10px;color:#fff;margin-right:6px;vertical-align:1px}.t.u{background:var(--u)}.t.s{background:var(--s)}.t.d{background:var(--d)}.t.c{background:var(--c)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}.fig{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
.fig img{width:100%;display:block;border-radius:6px}.fig figcaption{font-size:14px;margin-top:6px}.fig figcaption span{color:var(--mute);font-size:12px}
.miss{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:260px;color:var(--mute)}.miss .ph{font-size:22px}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:14px}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{background:rgba(184,134,47,.15)}
ul{margin:6px 0;padding-left:20px}li{margin:3px 0}.wrap{overflow-x:auto}
'''
    body = f'''
<h1>多倍券专区 v2：分类 + 非文字切档（效果图待确认）</h1>
<p class="lead">只是效果图，游戏里没有实现。没改代码、prefab、配置。19 个 SKU 和数量取自经营报告 ground_truth.json。标签说明：{tag('u')}用户说过的 {tag('d')}之前设计里补全的默认规则 {tag('s')}这次新提的建议，需要用户拍板 {tag('c')}查代码/配置得到的事实。</p>

<h2>1. 分类结构</h2>
<div class="box">
<p>{tag('u')}19 个 SKU 不变；同类礼包合成一张卡，多价位能切换；从原礼包进来时优先显示原来那一档。</p>
<p>{tag('s')}页面顶部 4 个页签，一个页签一类，代替原来 10 张卡一页两列堆在一起：</p>
<ul><li><b>常用</b>：速效治疗药水（2 档）、通用加速（3 档）</li>
<li><b>英雄</b>：异国美酒（3 档）、传奇信物（2 档）、英雄美酒、冒险阅历</li>
<li><b>船只</b>：船只材料、船只养成</li>
<li><b>海妖</b>：海妖驯养（2 档）、地牢药水（3 档）</li></ul>
<p>{tag('s')}船只、海妖各只有 2 张卡，页面下半截是空的。如果用户嫌空，可以把这两类合成「船只与海妖」，改成 3 个页签。</p>
<p>{tag('s')}从双倍券入口进来时，默认停在第一个有可用券的页签；从原礼包进来时，直接跳到那个礼包所在的页签。</p>
</div>
<div class="grid">{fig('S1', '常用｜从券入口进入的默认状态', L/'S1_常用_券入口默认_布局.png')}{fig('S3', '船只｜单档礼包，不显示箭头和圆点', L/'S3_船只_布局.png')}{fig('S4', '海妖｜含已售罄的档位', L/'S4_海妖_含售罄档_布局.png')}</div>

<h2>2. 非文字切档</h2>
<div class="box">
<p>{tag('c')}用的是 ItemObtain 礼包区现成的左右箭头贴图（img_ledger_anniu_jiantou2，节点 Arrow/Left、Arrow/Right）。现役 ItemObtain 的规则是只有 1 档就隐藏箭头，翻到最后一档后会回到第一档。</p>
<p>{tag('s')}专区里箭头夹在价格按钮两边，下面加档位圆点（亮的那个是当前档），去掉「切换档位」文字按钮。价格还是在按钮上，字号不变。</p>
<ul><li><b>单档</b>：不显示箭头和圆点。</li>
<li><b>首档 / 末档</b>：到头那一侧的箭头变灰，不回到另一头。这一点和 ItemObtain 现在的循环翻页不一样，因为专区圆点能看出档位顺序，循环反而容易看乱。如果用户要和 ItemObtain 保持一致，就改成循环、箭头都不变灰。</li>
<li><b>不能买的档</b>：已售罄或本周期已购买时，价格按钮变灰，下面写红字「已售罄」。箭头照常可以点，玩家能切到别的档。</li>
<li><b>链式礼包</b>：{tag('c')}2810002/06/30/40/43/45 买完后，酒馆特供原位置会顶出下一档（例如 2810003），这一档不在白名单。专区里这一档显示「已售罄」（本周期已买过），不会把下一档放进来。原入口的「可用双倍券」标识也要跟着消失。</li></ul>
<p>{tag('d')}切档后马上重新判断：有没有匹配面额的券、这一档是否解锁、是否还有限购次数。不满足就按钮变灰并写出原因。</p>
</div>
<div class="grid">{fig('S5', '切档状态对照：首档 / 中间档 / 末档 / 已售罄 / 单档', L/'S5_切档状态对照_布局.png')}</div>

<h2>3. 从原礼包跳进专区并定位</h2>
<div class="box">
<p>{tag('u')}点「双倍购买」后跳到专区，定位到原来的 SKU 和价位，这一步不扣钱也不扣券。引导弹窗沿用用户已经基本认可的那张，不重做。</p>
<p>{tag('d')}跳进来时自动打开目标页签，滚动到那张卡，选中原来那一档，卡片用金边高亮 + 「刚才的礼包」角标，大约 2 秒后淡出。之后玩家自己切档、切页签，都不会再跳回按 R 级推荐的默认档。</p>
<p>示例：在异国美酒获取途径窗点 $59.99 → 引导弹窗选「双倍购买」→ 专区打开「英雄」页签，异国美酒卡排在最前，停在 $59.99（3 个圆点中间那个）。</p>
</div>
<div class="grid">{fig('S2', '英雄｜从异国美酒 $59.99 跳进来，自动定位', L/'S2_英雄_从异国美酒59.99跳入_布局.png')}{fig('POPUP', '沿用的引导弹窗（用户已基本认可，没改）')}</div>

<h2>4. 原礼包入口分类（19 SKU）</h2>
<div class="box"><p>{tag('c')}以下来自配置（Pack.PackType、Pack__WeekSpecial、ItemObtain__ItemObtain）和客户端代码，<b>没有在实机上验证过</b>。B、C、D 用的是同一个 prefab（UIItemObtain.prefab 里嵌套的 UIIOPackContent.prefab），但 D 用的是竖排模式，所以出图按 3 组：A、B+C、D。</p></div>
<div class="wrap"><table><tr><th>组</th><th>界面 / 依据</th><th>页签或布局</th><th>SKU</th></tr>{rows}</table></div>

<h2>5. 各入口：标识位置 → 两个选项 → 跳进专区</h2>
<div class="box">
<p>原礼包上的标识由 Codex 在「道具与原礼包标识_v1」里出图。这里只给位置建议、点了以后怎么走，以及跳进专区定位到哪里。</p>
<p><b>A 酒馆特供</b>：{tag('s')}标识统一放在每张礼包卡的右上角（原来折扣角标旁边），每日、每周、每月三个页签用同一个样式和位置。只有白名单 SKU、而且玩家持有匹配的券时才显示。链式礼包买完、顶出下一档后，标识消失。点价格按钮弹出引导弹窗，选「双倍购买」后跳到对应页签和卡片（例如每周 2810043 → 常用 / 通用加速 / $9.99）。</p>
<p><b>B / C 获取途径窗（左右翻页）</b>：{tag('s')}标识不另外占位置，贴在价格按钮左上角，做成小券角标，跟着当前档显示或消失。窗口窄，按钮旁边再塞两个按钮会把价格挤小。C 翻到 4903008（$4.99）时不显示标识，点击直接走原来的购买。</p>
<p>点击后怎么走，{tag('s')}<b>推荐：沿用同一张引导弹窗，但获取途径窗里的「双倍购买」直接用券当场买，不跳专区。</b>理由：获取途径窗是玩家在缺东西时弹出来的（招募缺美酒、地牢缺体力），窗口里显示的已经是那个 SKU 和价位，跳到专区只是多走一步，还会打断原来的流程。买完留在原窗口，数量刷新后玩家能接着做原来的事。代价是和「双倍购买 = 跳专区」这条已定规则不一致，弹窗文案要改成「使用 1 张券购买，异国美酒 30 → 60」。如果用户坚持规则统一，就跳专区定位（见第 3 节示例），关掉专区后回到获取途径窗。</p>
<p><b>D 治疗药水获取途径窗（两档竖排）</b>：{tag('s')}两个槽各有自己的价格按钮，标识分别贴在各自的按钮上。两档都在白名单里，点击后的走法和 B/C 一样。</p>
</div>
<div class="grid">{fig('A1', 'A 酒馆特供：标识位置（每日 / 每周 / 每月统一）')}{fig('B1', 'B/C 获取途径窗：标识位置 + 4903008 不显示')}{fig('D1', 'D 治疗药水竖排：每档各自的标识')}</div>
<div class="box"><p><b>还缺现役截图</b>，已请 leader 安排人实机截取，放到 refs\\现役入口_20261109\\。截图到之后再出这三组图：①酒馆特供每日、每周、每月页签；②异国美酒获取途径窗；③地牢潮汐药水获取途径窗；④速效治疗药水获取途径窗（两档竖排）。</p></div>

<h2>6. 待用户拍板</h2>
<div class="box"><ul>
<li>是否改成 4 个页签（或者合成 3 个）。</li>
<li>首档和末档是箭头变灰（推荐），还是和 ItemObtain 一样循环翻页。</li>
<li>获取途径窗里的「双倍购买」是当场用券买（推荐），还是跳专区。</li>
<li>R 级对应的默认档位阈值还没定（之前就是待定项），这次没有自己定。</li>
</ul></div>
'''
    OUT.write_text(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>多倍券专区 v2</title><style>{css}</style></head><body><main>{body}</main></body></html>', encoding='utf-8')
    print(OUT, OUT.stat().st_size)

if __name__ == '__main__':
    build()
