#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成美需单文件 HTML（英雄立绘/英雄卡 base64 内嵌，WebP 压缩）。"""
import base64
import io
import os
import sys
from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROLE = r"C:\x3-project\client\Assets\Res\UI\Spirits\Role"
OUT = r"C:\ADHD_agent\KB\产出-交互原型\X3_英雄系统\周年限定品质方案\X3_周年+万圣皮肤_美术需求_v0.1_单文件.html"


FRAMES = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图"


def _to_uri(p, max_h, quality=80):
    im = Image.open(p).convert('RGBA')
    if im.height > max_h:
        im = im.resize((round(im.width * max_h / im.height), max_h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format='WEBP', quality=quality, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/webp;base64,{b64}", im.size, len(buf.getvalue())


def emb(rel, max_h=760, quality=80):
    """读现役英雄资源 → 限高 → WebP → data URI"""
    p = os.path.join(ROLE, rel)
    if not os.path.exists(p):
        raise SystemExit(f"MISS {p}")
    return _to_uri(p, max_h, quality)


def emb_frame(rel, max_h=620, quality=78):
    """读首帧图产物；未生成则返回 None（页面显示占位卡）"""
    p = os.path.join(FRAMES, rel)
    if not os.path.exists(p):
        print(f"  [pending] {rel}")
        return None
    uri, size, nbytes = _to_uri(p, max_h, quality)
    print(f"  frame {rel:56s} {size} {nbytes/1024:.0f}KB")
    return uri


IMGS = {
    'samira':   ('FullLength/Role_F_17.png', 700),
    'frost':    ('FullLength/Role_F_43.png', 700),
    'adina':    ('FullLength/Role_F_22.png', 700),
    'nightrose':('FullLength/Role_F_42.png', 700),
    'willow_c': ('HeroCard/Role_C_14_Skin01.png', 420),
    'honey_c':  ('HeroCard/Role_C_36_Lv1.png', 420),
    'fletcher_c':('HeroCard/Role_C_30_Lv1.png', 420),
    'adina_c':  ('HeroCard/Role_C_22_Skin01.png', 420),
    'samira_c': ('HeroCard/Role_C_17_Skin02.png', 420),
}

D = {}
total = 0
for k, (rel, mh) in IMGS.items():
    uri, size, nbytes = emb(rel, max_h=mh)
    D[k] = uri
    total += nbytes
    print(f"  {k:12s} {rel:32s} {size} {nbytes/1024:.0f}KB")
print(f"英雄现役资源合计 {total/1024/1024:.2f}MB")

# ---- 首帧图产物（已出的嵌入，未出的显示占位卡）----
FRAME_FILES = {
    'f_samira':  "Samira_101703_周年海盗船长盛宴礼服_首帧_v1.png",
    'f_frost':   "Frost_104301_周年鎏金纪年夜宴礼服_首帧_v1.png",
    'f_adina':   "Adina_102202_万圣稻草人新娘_首帧_v1.png",
    'f_night':   "Nightrose_104201_万圣橙金礼服_首帧_v1.png",
    'f_sup_bg':  r"至尊_凌霜_鎏金纪年夜宴\至尊_主页背景层_鎏金纪年夜宴厅_首帧_v1.png",
    'f_sup_ch':  r"至尊_凌霜_鎏金纪年夜宴\至尊_人物层_凌霜至尊形态_首帧_v1_2x.png",
    'f_sup_sc':  r"至尊_凌霜_鎏金纪年夜宴\至尊_互动场景_露台敬酒_首帧_v1.png",
    'f_sup_sofa':r"至尊_凌霜_鎏金纪年夜宴\至尊_互动场景_露台沙发_首帧_v2.png",
}
print("首帧图：")
F = {k: emb_frame(v) for k, v in FRAME_FILES.items()}


def frame_card(key, title, meta, verdict_cls, verdict):
    """一张首帧图卡片；图未出则显示占位。"""
    if F.get(key):
        media = f'<img src="{F[key]}" alt="{title}">'
    else:
        media = ('<div class="pending">⏳<br>生成中<br><span>图到位后重跑 '
                 '<code>_gen_美需单文件.py</code> 即刷新</span></div>')
    return (f'<div class="fr"><div class="frimg">{media}</div>'
            f'<div class="frnm">{title}</div><div class="frmeta">{meta}</div>'
            f'<div class="frv {verdict_cls}">{verdict}</div></div>')


FRAME_SECTION = f"""
<h2>02 · First Frames<span class="cn">首帧图产物（＝美术主稿）</span></h2>
<p style="color:var(--tx2);font-size:14px">首帧图＝皮肤视频的第一帧，同时就是<b>美术主稿</b>——立绘／英雄卡／头像三件由它派生，视频由它驱动。
生成走 x3-media（gpt 图生图，参考图＝客户端官方立绘）。产物目录：
<code>KB\\产出-本地化与美术\\X3\\周年+万圣皮肤首帧图\\</code>（逐张状态见该目录 <code>_目录说明.md</code>）</p>

<h3>四款皮肤</h3>
<div class="frgrid">
{frame_card('f_samira', '赛米拉 · 海盗船长风盛宴礼服', '② $19.99 · 101703 · 9月周年', 'ok', '✅ 可用')}
{frame_card('f_frost', '凌霜 · 鎏金纪年夜宴礼服', '③ 约$500 · 104301 · 9月周年', 'ok', '✅ 可用')}
{frame_card('f_adina', '阿迪娜 · 南瓜祭稻草人新娘', '② $19.99 · 102202 · 10月万圣', 'ok', '✅ 可用')}
{frame_card('f_night', '夜玫瑰 · 万圣橙金礼服', '③ 约$500 · 104201 · 10月万圣', 'warn', '⚠️ 两处待定')}
</div>
<div class="note ok"><b>赛米拉 ✅ 海盗船长这个方向成了</b>：深蓝黑船长礼服外套＋<b>金流苏肩章</b>＋双排金扣＋胸前白蕾丝领饰＋香槟金绶带斜挎，下面接象牙白与香槟金的多层礼服裙带高开叉；<b>小三角帽斜戴＋金羽饰，没有压过脸</b>（这条最容易翻车，这版控住了）；周年语法也落在了实处——胸前<b>纪年钟盘胸针</b>、腰间<b>罗盘扣</b>、裙摆金线桂冠与星纹。身份全在（粉色长卷发＋侧编发／蓝眼／主人式微笑），举杯致辞＋另一手行引导礼，正是"典礼主人不是来宾"的姿态。1360×2048，白底干净。<br><b>避坑也过了</b>：没有骷髅旗／独眼罩／弯刀这类海盗匪气符号，读作船长的礼仪威严；也没撞她已有的「热浪尤物（夏日）」度假调性。</div>
<div class="note ok"><b>阿迪娜 ✅</b>：深肤色／高马尾／肌肉线条／金饰／红唇全保住；麦秸＋粗麻＋<b>外露缝线针脚</b>（稻草人的识别点做出来了）、南瓜灯冠、破纱裙、点着蜡烛的南瓜提灯，破损读作设计不是脏。</div>
<div class="note"><b>夜玫瑰 ⚠️</b>：方向对了——<b>黑眼罩保住</b>（当假面用完全成立）、恶魔角、橙金多层纱、蝙蝠金绣、玫瑰改琥珀橙，和她本体的黑红哥特礼服区分度非常明确，<b>彻底解决了撞本体的问题</b>。两处要定：① 裙摆太蓬，头身比偏离官方立绘的修长感 ② 脸在整图占比过小，派生 256 头像会糊。都是审美判断，说改就重摇。</div>

<div class="note ok"><b>凌霜 ✅ 四款里最稳的一张</b>：黑金礼服＋暗青底裙，<b>金线刺绣密到能看见走针</b>（桂冠叶纹／星纹／腰侧与裙摆的钟盘图案），<b>三层以上金点纱清楚可分层</b>（正是动态视频要的"能动的东西"），高开叉、黑长手套当武者痕迹、金桂冠发饰、举香槟杯＋另一手提裙边。身份全在（黑高马尾／绿眼／浓眉锐气），1152×2048，白底干净。<br>这张<b>画风比至尊人物层那张更贴 X3 官方立绘</b>——差别正在于它只喂了官方立绘一张 ref，没喂日系的周年主视觉，反证了"每张 ref 都会连画风一起被学走"这条规律。</div>

<h3>至尊（第④层排行榜旗舰）· 凌霜升格态 · 三层分开出</h3>
<p style="color:var(--tx2);font-size:14px"><b>场景与互动是第④层的唯一护城河</b>，前三层一件都不给。至尊主页是分层合成的，所以背景与人物各出一层；互动场景另算一张底板。</p>
<div class="frgrid">
{frame_card('f_sup_bg', '专属 UI 背板（ThemeStaticBg）', '满幅无人物 · 中央留角色位 · 也是循环视频首帧/降级图', 'ok', '✅ 可用')}
{frame_card('f_sup_ch', '至尊人物层（HeroDisplay）', '白底可抠 · 叠在背板上 · 已超分 1440×2560', 'ok', '✅ 画面已通过')}
{frame_card('f_sup_sc', '互动场景 v1（露台·敬酒）', '站姿留位版 · 已被 v2 取代，留档比对', 'warn', '⏹ 已取代')}
{frame_card('f_sup_sofa', '互动场景 v2（露台·沙发）', '坐姿版 · 中央大沙发，人物坐在沙发上', 't-ask', '⏳ 生成中')}
</div>
<div class="note ok"><b>背板 ✅</b>：上三分之一是罗马数字纪年钟盘＋星轨＋七芒星，两侧玻璃穹顶柱廊做纵深、象牙白金窗帘收边，<b>中央与中下干净留空</b>、地面金色星纹圆盘正落角色站位、底部压暗留给 UI 面板。<br>
<b>互动场景 ✅</b>：拱形金门开向夜空新月，<b>远景港口与帆船</b>（航海世界观没丢），香槟桶＋双水晶杯、黑金贵妃椅、烛台、地面星纹留位。构图逻辑对齐既有的「万圣魔女_专属互动场景」（浅舞台、摆件靠两侧、中央留人）。</div>
<div class="note"><b>人物层：画面已通过，只做了超分</b>：regalia 要素全中（肩后罗马数字钟盘光环、黑／象牙白双色超长拖尾、星纹密绣、七芒星肩饰），但两个问题——① <b>只有 720×1280</b>，其余皮肤图是 1152×2048，派生头像会糊；② <b>画风被带偏成日系</b>：喂了凌霜官方立绘＋周年主视觉两张 ref，而主视觉本身是日系厚涂，把身份 ref 压过去了，凌霜的锐气弱了。这条规律已写进 x3-media 的生图通则；但<b>用户拍板"可以，不用重出"</b>，所以只做了超分：<b>720×1280 → 1440×2560（精确 2 倍，画面一点没动）</b>。<br>
⚠️ 背景层与互动场景仍是 720×1280（低于 1080×1920 基准），上线前同样走超分，不重画。</div>
<div class="note"><b>命名残留说明</b>：<code>至尊_互动场景_露台敬酒</code> 出图时用的是旧口径（互动＝至尊独占）。该文件在<b>当前四层口径下仍属第④层独占</b>，但它同时也是凌霜这条主题血脉的场景——至尊是同一张皮肤的升级态，不是第二张皮。文件名暂不改以免断链。</div>
"""

HTML = """<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 周年庆 &amp; 万圣节皮肤 · 美术需求 v0.1</title>
<style>
:root{
  --bg:#0f1115; --card:#171a21; --card2:#1d2129; --line:#2b3140;
  --tx:#e6e9ef; --tx2:#a8b0be; --tx3:#6f7887;
  --gold:#d4af37; --gold2:#f0d894; --red:#c9484b; --grn:#5a9e6f; --blu:#5b8fc9;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);
  font:15px/1.75 "Segoe UI","PingFang SC","Microsoft YaHei",system-ui,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px 90px}
header{padding:52px 0 30px;border-bottom:1px solid var(--line);margin-bottom:34px}
.kicker{font-size:12px;letter-spacing:.22em;color:var(--gold);text-transform:uppercase}
h1{margin:12px 0 8px;font-size:34px;font-weight:650;letter-spacing:-.01em}
.sub{color:var(--tx2);font-size:14px}
.sub b{color:var(--tx)}
h2{margin:52px 0 8px;font-size:13px;letter-spacing:.16em;color:var(--gold);
  text-transform:uppercase;font-weight:600}
h2 .cn{display:block;font-size:23px;letter-spacing:-.01em;color:var(--tx);
  text-transform:none;margin-top:7px;font-weight:620}
h3{margin:34px 0 12px;font-size:18px;font-weight:620}
p{margin:10px 0}
a{color:var(--blu)}
code{background:#20242e;padding:2px 6px;border-radius:4px;font-size:12.5px;
  color:var(--gold2);font-family:Consolas,monospace}
.lead{font-size:17px;line-height:1.8;color:var(--tx);background:var(--card);
  border-left:3px solid var(--gold);padding:18px 22px;border-radius:0 8px 8px 0;margin:22px 0}
.tblwrap{overflow-x:auto;margin:18px 0;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;min-width:640px;font-size:13.5px}
th{background:#1a1e26;color:var(--tx2);font-weight:600;text-align:left;
  padding:11px 14px;border-bottom:1px solid var(--line);white-space:nowrap;font-size:12.5px}
td{padding:11px 14px;border-bottom:1px solid #23283300;border-top:1px solid var(--line);
  vertical-align:top}
tbody tr:nth-child(odd){background:#141821}
tbody tr:hover{background:#1b2130}
.tag{display:inline-block;padding:2px 9px;border-radius:20px;font-size:11.5px;
  font-weight:600;white-space:nowrap}
.t-todo{background:#3a2b1a;color:#e0b878}
.t-reuse{background:#1e3327;color:#7cc490}
.t-ai{background:#1c2b3a;color:#82b3dd}
.t-ask{background:#3a1e22;color:#dd8b8f}
.grid{display:grid;gap:20px;margin:22px 0}
.g2{grid-template-columns:repeat(auto-fit,minmax(330px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:20px 22px}
.card.hi{border-color:#4a3a1c;background:linear-gradient(180deg,#1c1a14,#171a21)}
.card h4{margin:0 0 4px;font-size:17px;font-weight:640}
.card .meta{font-size:12px;color:var(--tx3);margin-bottom:14px;
  padding-bottom:12px;border-bottom:1px solid var(--line)}
.card ul{margin:10px 0;padding-left:18px}
.card li{margin:7px 0;font-size:14px}
.price{display:inline-block;font-family:Consolas,monospace;font-weight:700;
  padding:2px 8px;border-radius:5px;font-size:13px}
.p19{background:#1c2b3a;color:#8cbde8}
.p99{background:#2f2612;color:var(--gold2)}
.hero{display:flex;gap:22px;align-items:flex-start;flex-wrap:wrap}
.hero img{background:#0b0d11;border:1px solid var(--line);border-radius:10px;
  display:block;max-width:100%;height:auto}
.hero .fig{flex:0 0 auto;text-align:center}
.hero .cap{font-size:11.5px;color:var(--tx3);margin-top:7px}
.hero .body{flex:1 1 320px;min-width:300px}
.clash{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));
  margin:18px 0}
.clash .it{background:var(--card2);border:1px solid var(--line);border-radius:10px;
  padding:14px;text-align:center}
.clash img{width:100%;max-width:150px;border-radius:8px;background:#0b0d11}
.clash .nm{font-size:13.5px;font-weight:620;margin-top:10px}
.clash .dt{font-size:11.5px;color:var(--tx3);margin-top:4px;line-height:1.6}
.bad{color:#dd8b8f} .good{color:#7cc490}
.note{background:#1a1520;border:1px solid #3a2430;border-left:3px solid var(--red);
  border-radius:0 8px 8px 0;padding:15px 19px;margin:20px 0;font-size:14px}
.note b{color:#e8a0a4}
.ok{background:#131d17;border:1px solid #24382b;border-left:3px solid var(--grn)}
.ok b{color:#8fd0a3}
details{background:var(--card);border:1px solid var(--line);border-radius:10px;
  padding:0 20px;margin:14px 0}
details[open]{padding-bottom:14px}
summary{cursor:pointer;padding:15px 0;font-weight:620;font-size:15px;
  list-style:none;display:flex;justify-content:space-between;align-items:center}
summary::-webkit-details-marker{display:none}
summary::after{content:"＋";color:var(--gold);font-size:17px}
details[open] summary::after{content:"－"}
.q{background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:20px 22px;margin:16px 0;border-top:2px solid var(--gold)}
.q .num{font-size:11.5px;letter-spacing:.15em;color:var(--gold);font-weight:700}
.q h4{margin:7px 0 10px;font-size:18px}
.rec{background:#131d17;border-radius:8px;padding:12px 15px;margin-top:13px;
  font-size:13.5px;border:1px solid #24382b}
.rec b{color:#8fd0a3}
.frgrid{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));margin:20px 0}
.fr{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:13px;text-align:center}
.frimg{background:#0b0d11;border-radius:9px;overflow:hidden;margin-bottom:11px}
.frimg img{width:100%;height:auto;display:block}
.pending{aspect-ratio:9/16;display:flex;flex-direction:column;align-items:center;justify-content:center;
  gap:7px;color:var(--tx3);font-size:22px;background:repeating-linear-gradient(45deg,#14171e,#14171e 11px,#181c24 11px,#181c24 22px)}
.pending span{font-size:11px;line-height:1.6;max-width:82%}
.frnm{font-size:13.5px;font-weight:640;line-height:1.5}
.frmeta{font-size:11.5px;color:var(--tx3);margin-top:5px;line-height:1.6}
.frv{margin-top:10px;font-size:12px;font-weight:600;padding:5px 9px;border-radius:6px;display:inline-block}
.frv.ok{background:#1e3327;color:#7cc490}
.frv.warn{background:#3a2b1a;color:#e0b878}
.frv.t-ask{background:#2a2f3a;color:#98a2b3}
footer{margin-top:70px;padding-top:22px;border-top:1px solid var(--line);
  color:var(--tx3);font-size:12.5px}
@media(prefers-color-scheme:light){
  :root{--bg:#faf9f7;--card:#fff;--card2:#f4f3f0;--line:#e2e0da;
    --tx:#1c1e22;--tx2:#5a616d;--tx3:#8c93a0;--gold:#9a7616;--gold2:#7d5f10}
  tbody tr:nth-child(odd){background:#faf9f6}
  tbody tr:hover{background:#f2f0ea}
  code{background:#f0eee8;color:#7d5f10}
  .hero img,.clash img{background:#f0eee8}
  .t-todo{background:#f7ecd8;color:#8a6215}.t-reuse{background:#e2f0e5;color:#2f6b41}
  .t-ai{background:#dfebf7;color:#2c5f8f}.t-ask{background:#f9e3e4;color:#8f3438}
  .p19{background:#dfebf7;color:#2c5f8f}.p99{background:#f7ecd8;color:#7d5f10}
  .note{background:#fdf2f2;border-color:#f0d5d6}.note b{color:#a33}
  .ok,.rec{background:#eef7f0;border-color:#d3e6d8}.ok b,.rec b{color:#2f6b41}
  .card.hi{background:linear-gradient(180deg,#fffcf3,#fff);border-color:#ecd9a8}
  .frimg{background:#f0eee8}
  .pending{background:repeating-linear-gradient(45deg,#f2f0ea,#f2f0ea 11px,#e9e6de 11px,#e9e6de 22px)}
  .frv.ok{background:#e2f0e5;color:#2f6b41}.frv.warn{background:#f7ecd8;color:#8a6215}
  .frv.t-ask{background:#eceef2;color:#5a616d}
}
:root[data-theme="dark"]{--bg:#0f1115;--card:#171a21;--card2:#1d2129;--line:#2b3140;
  --tx:#e6e9ef;--tx2:#a8b0be;--tx3:#6f7887;--gold:#d4af37;--gold2:#f0d894}
:root[data-theme="light"]{--bg:#faf9f7;--card:#fff;--card2:#f4f3f0;--line:#e2e0da;
  --tx:#1c1e22;--tx2:#5a616d;--tx3:#8c93a0;--gold:#9a7616;--gold2:#7d5f10}
</style>

<div class="wrap">
<header>
  <div class="kicker">X3 · Hero Skin Art Brief</div>
  <h1>周年庆 &amp; 万圣节皮肤 · 美术需求</h1>
  <div class="sub">v0.1 · 2026-08-07 · 先过方向，定了再转 GSheet 执行单给美术<br>
  配套方案：<b>X3_周年+万圣皮肤方案_v0.1.md</b>（角色/档位/定价论证在那边）</div>
</header>

<div class="lead">
<b>先看工作量：这 4 款皮肤，美术只需要各画 1 张主稿。</b><br>
游戏里一款皮肤要 4 件资产（全身立绘／英雄卡／头像／展示视频），但后三件不用分别出图——
立绘卡头像由脚本从主稿派生，展示视频走我方 AI 管线。
</div>

<h3>档位体系（2026-08-07 最终口径 · 四层）</h3>
<div class="tblwrap"><table>
<thead><tr><th>层</th><th>获取</th><th>皮肤表现</th><th>专属互动场景</th><th>专属 UI 背板</th></tr></thead>
<tbody>
<tr><td>① 老皮复用层</td><td>免费（七日活跃终奖）</td><td>存量老皮，零美术增量</td><td>❌</td><td>❌</td></tr>
<tr><td><b>② $19.99</b> 走量层</td><td>直购</td><td><b>静态视频</b>（呼吸＋一次眨眼）</td><td>❌</td><td>❌</td></tr>
<tr><td><b>③ 约 $500</b> 高品质层</td><td>活动投入门槛</td><td><b>动态视频</b>＋头像框＋头衔</td><td>❌</td><td>❌</td></tr>
<tr><td><b>④ $1000 排行榜</b>旗舰层</td><td>排行榜上榜</td><td>动态＋至尊徽记＋身份套装</td><td class="good">✅ <b>独占</b></td><td class="good">✅ <b>独占</b></td></tr>
</tbody></table></div>
<div class="note"><b>$99.99 双直购口径已作废</b>：中档回到「约 $500 活动投入门槛」。
<b>场景与互动是第④层唯一的护城河</b>，前三层一件都不给（上一版"四款都做互动"已废）。<br>
⚠️ <b>一个数要统一</b>：口头说的是"至尊 500 刀加排行榜"，文档顶部写的是 <b>$1000 排行榜</b>（＝汇报稿 v1.0 原口径）。本页按 $1000。若第④层门槛真是 $500，它与第③层投入量级持平、只靠多给场景互动区分，第③层会难卖。</div>

<h3>美术要交的东西</h3>
<div class="tblwrap"><table>
<thead><tr><th>类别</th><th>项数</th><th>谁做</th></tr></thead>
<tbody>
<tr><td><b>皮肤主稿</b>（一款一张全身图）</td><td>4 张</td><td>美术手绘 / 或走 AI 出图（见待确认①）</td></tr>
<tr><td>皮肤的立绘 + 英雄卡 + 头像</td><td>12 件</td><td class="good">脚本从主稿派生，<b>不占美术工时</b></td></tr>
<tr><td>展示视频（<b>四款都出</b>：②静态×2、③动态×2）</td><td>4 支</td><td class="good">我方 AI 视频管线（主稿需满足白底要求）</td></tr>
<tr><td>④独占：专属 UI 背板 ＋ 互动场景 ＋ 至尊人物层</td><td>3 张</td><td class="good">✅ <b>已出图</b>（见下一节）</td></tr>
<tr><td>④独占：互动视频（idle＋act）＋ 热区遮罩</td><td>2 支 + 1 张</td><td>AI 管线 / 遮罩脚本生成</td></tr>
<tr><td>头像框 / 聊天表情 / 头衔 / 礼包主视觉</td><td>共 10 项</td><td>2D，可 AI 直出，也可美术画</td></tr>
<tr><td>典藏标签图、皮肤卡片边框</td><td>0</td><td class="good">复用现成 ✅</td></tr>
</tbody></table></div>
<div class="note ok"><b>互动侧不再是排期风险</b>：只有第④层做场景后，视频总量从 16 支回落到 <b>6 支</b>（展示 4 ＋ 互动 2），
而互动侧的三张图已经出好了，缺口只剩 2 支互动视频 + 1 张遮罩。</div>

<div class="note ok">
<b>主稿三条硬要求</b>（不满足会卡住下游派生和视频抠像）：<br>
① <b>纯白底</b>——现役皮肤视频左半实测全是 252,252,252 白底，暗场/舞台底抠像会吃出黑边；<br>
② 角色<b>站姿完整、脚底锚定、水平居中</b>，占画高 <b>89~95%</b>（参照爱莉希雅官方立绘 <code>Role_F_40.png</code>＝95.2%）；<br>
③ <b>边缘干净</b>，尤其发丝；银白/浅色发不要压在浅色装饰上。
</div>

<h2>01 · Roster<span class="cn">四款皮肤：角色现状与主题</span></h2>
<p style="color:var(--tx2);font-size:14px">下面每张图是该英雄<b>现役的本体立绘</b>——即新皮肤要保住身份的锚（脸型、发色、气质），也是给美术的角色参考。</p>

<div class="card hi" style="margin-top:24px">
<div class="hero">
  <div class="fig"><img src="__SAMIRA__" alt="赛米拉 现役立绘" style="height:340px">
    <div class="cap">赛米拉 现役本体立绘<br>heroId 1017 · 96,796 人解锁</div></div>
  <div class="body">
    <h4>赛米拉 · 星光盛典主理人 <span class="price p19">$19.99</span></h4>
    <div class="meta">9 月周年庆 · 静态皮 · 新皮肤 ID 101703 · 传奇覆盖第一</div>
    <ul>
      <li><b>人设定位</b>：她是这场典礼的<b>主人，不是来宾</b>。姿态要有"主持人开场"的支配感——执礼手势／侧身引导／目光直给镜头，不是站着摆好衣服。</li>
      <li><b>服饰特征（≥2 点要做出来）</b>：① 香槟金主裙 + 象牙白内衬，肩线到腰的收束清楚；② 一件明确的<b>主理人身份件</b>（司仪缎带／执礼手套／钟盘胸针，挑一个做透，不要都堆）。</li>
      <li><b>视觉语法</b>：黑金／香槟金／象牙白 + 纪年钟盘／桂冠／七芒星／星轨。</li>
      <li class="bad"><b>避坑</b>：❌ 蛋糕、气球、彩带、"HAPPY ANNIVERSARY"字样这类廉价节庆符号；❌ 与她已有的「热浪尤物（夏日）」撞泳装／度假调性；❌ 配饰堆到看不清脸。</li>
      <li><b>不出视频</b>——这是 $19.99 与 $99.99 之间玩家一眼可见的分界线。</li>
    </ul>
  </div>
</div></div>

<div class="card hi">
<div class="hero">
  <div class="fig"><img src="__FROST__" alt="凌霜 现役立绘" style="height:340px">
    <div class="cap">凌霜 现役本体立绘<br>heroId 1043 · 21,704 人解锁</div></div>
  <div class="body">
    <h4>凌霜 · 鎏金纪年·夜宴礼服 <span class="price p99">$99.99</span> ★ 本期最重要一张</h4>
    <div class="meta">9 月周年庆 · 动态皮 · 新皮肤 ID 104301 · 她一款付费皮都没卖过，坑全空</div>
    <ul>
      <li><b>卖点＝反差</b>。凌霜现有形象全是武打线（伤痕累累／布鲁斯·李／武道冠军三款晋升皮），她<b>从没穿过礼服</b>。要让人一眼认出是凌霜（脸型、发色、眉眼的锐气保留），但轮廓、材质、气质全变。<b>保留一处武者痕迹</b>会让反差更有说服力（戴礼服手套但虎口有旧痕／站姿重心仍是武者的稳）。</li>
      <li><b>礼服做贵的三条</b>（调研 §9 结论）：<br>
        1. 贵感来自<b>刺绣密度和纱的层数</b>，不是靠加大件配饰。金线刺绣密到能看见走针，纱至少 3 层可辨；<br>
        2. 配色走安全区：蓝黑金／金深裙／红绸金，本期建议 <b>金深裙</b>（对齐周年黑金语法）；<br>
        3. <b>背面必须画完</b>——礼服翻车的重灾区就是背面偷懒。裙背、纱层收口、发与背线的关系都要给。</li>
      <li><b>动态友好</b>（视频要靠这些"能动的东西"）：裙摆纱层要<b>分层可飘</b>、有几缕独立发丝、金线有反光面。<b>不要</b>把裙摆画成一整块硬面。</li>
      <li class="bad"><b>避坑</b>：❌ 全身金光闪到看不清结构；❌ 大件羽饰／头冠盖过脸（脸在头像里要占画高 33~40%，配饰过大会被裁掉）；❌ 姿势过于外扩（举高手／平举到画幅边缘会在视频里甩出框，管线已踩过）。</li>
      <li><b>视频方向</b>（我方产）：执杯回望 → 呼吸带动纱层 → 一次目光给镜头，5~10s 无缝循环。<b>动作要小</b>，大动作会让循环失真。</li>
    </ul>
  </div>
</div></div>

<div class="card">
<div class="hero">
  <div class="fig"><img src="__ADINA__" alt="阿迪娜 现役立绘" style="height:340px">
    <div class="cap">阿迪娜 现役本体立绘<br>heroId 1022 · 28,629 人解锁</div></div>
  <div class="body">
    <h4>阿迪娜 · 南瓜祭·稻草人新娘 <span class="price p19">$19.99</span></h4>
    <div class="meta">10 月万圣节 · 静态皮 · 新皮肤 ID 102202</div>
    <ul>
      <li><b>和她已有形象拉开</b>：「丰收女生」是暖阳农收，这款是<b>月下献祭夜</b>。同一个"农"的底子，情绪整个翻转。</li>
      <li><b>特征（≥2 点）</b>：① 麦秸 + 粗麻 + 外露缝线（针脚要看得见，这是"稻草人"的识别点）；② 南瓜灯冠或提灯，一处暖光源打在脸上。</li>
      <li><b>配色</b>：麦黄／南瓜橙／暗紫，低光洁度、粗糙材质。</li>
      <li class="bad"><b>避坑</b>：❌ 做成血腥恐怖（节日商品不是恐怖片）；❌ 破损画成脏（"破纱"要有设计感，不是污渍）；❌ 撞"小红帽／糖果"梗——弗莱彻已有「糖杖小红帽」（那款是<b>圣诞</b>皮，不是万圣，但梗会重复）。</li>
    </ul>
  </div>
</div></div>

<div class="card hi">
<div class="hero">
  <div class="fig"><img src="__NIGHTROSE__" alt="夜玫瑰 现役立绘" style="height:340px">
    <div class="cap">夜玫瑰 现役本体立绘<br>heroId 1042 · 13,982 人解锁</div></div>
  <div class="body">
    <h4>夜玫瑰 · 暗夜血宴 <span class="price p99">$99.99</span></h4>
    <div class="meta">10 月万圣节 · 动态皮 · 新皮肤 ID 104201 · 同样一款付费皮都没卖过</div>
    <ul>
      <li><b>她的第一次</b>——形象定位要立得住：<b>血宴的女主人</b>，优雅先于恐怖。</li>
      <li><b>特征（≥2 点）</b>：① 深红丝绒 + 墨黑蕾丝的层叠（同样吃"层数=贵"这条）；② 一件血宴道具（高脚杯／烛台／一支垂落的玫瑰），挑一个做透。</li>
      <li><b>配色</b>：深红／墨黑／冷银。<b>金要克制</b>——金是 9 月周年的语法，10 月用冷银区分。</li>
      <li><b>动态友好</b>：裙摆分层、蕾丝边缘、可散落的花瓣（视频里做"花瓣缓落"），发丝要有几缕独立。</li>
      <li class="bad"><b>避坑</b>：❌ 獠牙／血渍等直白吸血鬼符号（走"血宴"的暗示，不走恐怖直给）；❌ 与她的晋升皮「圣光」撞白金调；❌ 大幅动作姿态。</li>
      <li><b>视频方向</b>：举杯 → 花瓣散落 → 抬眼，5~10s 无缝循环。</li>
    </ul>
  </div>
</div></div>

<div class="note ok" style="margin-top:26px">
<b>两期相邻错开检查（投放节奏 v0.2 要求，已过）</b>：9 月＝高光洁度黑金礼服；10 月＝低光洁度粗糙材质（麦秸／粗麻）+ 橙紫、深红。色系与材质都不撞。
</div>

__FRAME_SECTION__

<h2>03 · Why Not Them<span class="cn">为什么换掉柳柳：撞车的实物证据</span></h2>
<p style="color:var(--tx2);font-size:14px">下面是配置表里已经存在的皮肤实物图。<b>选角色前查这一步</b>，是这轮避开重复投放的关键。</p>

<div class="clash">
  <div class="it"><img src="__WILLOW__" alt="盛宴礼服·柳柳">
    <div class="nm bad">盛宴礼服·柳柳</div>
    <div class="dt">101401 · 标签 <b>1周年</b><br>备注「节庆-一周年」<br>
    <span class="bad">→ 真撞：周年礼服已经出过</span></div></div>
  <div class="it"><img src="__HONEY__" alt="万圣魔女·哈妮">
    <div class="nm bad">万圣魔女·哈妮</div>
    <div class="dt">103601 · 标签 传说<br>备注「节庆-万圣」· 71 人持有<br>
    <span class="bad">→ 万圣主题已被占</span></div></div>
  <div class="it"><img src="__FLETCHER__" alt="糖杖小红帽·弗莱彻">
    <div class="nm">糖杖小红帽·弗莱彻</div>
    <div class="dt">103001 · 标签 传说<br>备注 <b>「节庆-圣诞」</b><br>
    <span style="color:var(--tx2)">→ 是圣诞不是万圣；只是"小红帽"梗会重复</span></div></div>
  <div class="it"><img src="__ADINA_C__" alt="战斧女王·阿迪娜">
    <div class="nm good">战斧女王·阿迪娜</div>
    <div class="dt">102201 · 标签 史诗<br>备注「节庆-凛冬补给战」<br>
    <span class="good">→ 转稻草人新娘反差大</span></div></div>
  <div class="it"><img src="__SAMIRA_C__" alt="永恒誓约·赛米拉">
    <div class="nm good">永恒誓约·赛米拉</div>
    <div class="dt">101702 · 标签 传说<br>仅 35 人 / 0.036% 获取率<br>
    <span class="good">→ 高覆盖低转化，坑是空的</span></div></div>
</div>

<div class="note"><b>上一版我说错了一处，已改</b>：弗莱彻那款「糖杖小红帽」是<b>圣诞</b>皮（糖杖＝拐杖糖、小红帽＝圣诞红帽），不是万圣皮。
所以 10 月用弗莱彻<b>并不撞节日</b>；换阿迪娜的理由降级为「避免同角色第二顶小红帽 + 阿迪娜反差更大」，这条你可以否。</div>

<h2>04 · Deliverables<span class="cn">需求总表</span></h2>

<h3>9 月 · 周年庆（主题：鎏金纪年夜宴）</h3>
<div class="tblwrap"><table>
<thead><tr><th>#</th><th>资源项</th><th>主题一句话</th><th>状态</th></tr></thead>
<tbody>
<tr><td>1</td><td>赛米拉 皮肤主稿（$19.99 静态）</td><td>周年典礼的<b>主理人</b>——执礼开场、目光给镜头，黑金香槟礼服</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>2</td><td>凌霜 皮肤主稿（$99.99 动态）</td><td>武打女将<b>首次穿夜宴礼服</b>——刺绣密度 + 多层纱，反差是全部卖点</td><td><span class="tag t-todo">待出 · 最重要</span></td></tr>
<tr><td>3</td><td>周年头像框（节日款）</td><td>纪年钟盘 + 桂冠环，黑金</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>4</td><td>凌霜专属头像框（$99.99 配套）</td><td>与礼服同源的金线纱纹环，比节日款更华丽</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>5</td><td>周年聊天表情（一套）</td><td>举杯／撒金屑／钟盘倒数，黑金调</td><td><span class="tag t-ask">枚数待定</span></td></tr>
<tr><td>6</td><td>凌霜专属头衔</td><td>「鎏金纪年」类，金底黑边铭牌</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>7</td><td>三阶礼包主视觉 / tab 图</td><td>夜宴长桌与星轨，留价格与文案位</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>8</td><td>展示视频（凌霜）</td><td>执杯回望 + 呼吸带动纱层 + 一次目光给镜头</td><td><span class="tag t-ai">我方 AI 管线</span></td></tr>
<tr><td>9</td><td>典藏标签图（史诗／传说）</td><td>—</td><td><span class="tag t-reuse">复用现成</span></td></tr>
<tr><td>10</td><td>皮肤卡片边框（bg3／bg2）</td><td>—</td><td><span class="tag t-reuse">复用现成</span></td></tr>
</tbody></table></div>

<h3>10 月 · 万圣节</h3>
<div class="tblwrap"><table>
<thead><tr><th>#</th><th>资源项</th><th>主题一句话</th><th>状态</th></tr></thead>
<tbody>
<tr><td>1</td><td>阿迪娜 皮肤主稿（$19.99 静态）</td><td><b>稻草人新娘</b>——麦秸粗麻缝线、南瓜灯冠、破纱裙，从丰收转向献祭夜</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>2</td><td>夜玫瑰 皮肤主稿（$99.99 动态）</td><td><b>暗夜血宴</b>——哥特宴会女主，深红墨黑冷银，玫瑰与烛台</td><td><span class="tag t-todo">待出 · 最重要</span></td></tr>
<tr><td>3</td><td>万圣头像框（节日款）</td><td>南瓜灯 + 枯枝环，橙紫</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>4</td><td>夜玫瑰专属头像框</td><td>血红玫瑰 + 冷银烛台环</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>5</td><td>万圣聊天表情（一套）</td><td>南瓜鬼脸／蝙蝠／举杯（血色）</td><td><span class="tag t-ask">枚数待定</span></td></tr>
<tr><td>6</td><td>夜玫瑰专属头衔</td><td>「暗夜血宴」类，暗红底冷银边</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>7</td><td>三阶礼包主视觉 / tab 图</td><td>长桌烛光与南瓜堆，留价格文案位</td><td><span class="tag t-todo">待出</span></td></tr>
<tr><td>8</td><td>展示视频（夜玫瑰）</td><td>举杯 + 花瓣散落 + 抬眼</td><td><span class="tag t-ai">我方 AI 管线</span></td></tr>
</tbody></table></div>

<h3>配套件的主题方向</h3>
<div class="grid g2">
<div class="card"><h4>头像框 ×2 / 节日</h4>
<div class="meta">一款给三阶礼包第 2 阶，一款随 $99.99</div>
<p>节日款（钟盘+桂冠 / 南瓜灯+枯枝）与专属款（金线纱纹 / 血红玫瑰+冷银烛台）
<b>必须一眼能分出高低</b>——专属款更密、更亮、层次更多。</p></div>
<div class="card"><h4>聊天表情</h4>
<div class="meta">三阶礼包第 3 阶</div>
<p>动作要在小尺寸里读得懂（举杯、撒金屑、钟盘倒数 / 南瓜鬼脸、蝙蝠）。
每枚要出<b>动图 + 静态 icon 两份</b>，枚数直接乘工作量。</p></div>
<div class="card"><h4>头衔铭牌</h4>
<div class="meta">$99.99 配套</div>
<p>金底黑边 / 暗红底冷银边，<b>文字区留足</b>（多语言会变长）。</p></div>
<div class="card"><h4>三阶礼包主视觉</h4>
<div class="meta">tab 图 / 头图</div>
<p>夜宴长桌 + 星轨纵深 / 长桌烛光 + 南瓜堆，<b>中间留出价格与档位文案位</b>，
主体别放在会被 UI 压住的位置。</p></div>
</div>

<h2>05 · Decisions<span class="cn">两个待确认（会改美术工作量）</span></h2>

<div class="q">
<div class="num">DECISION 01</div>
<h4>4 张主稿走美术手绘还是 AI 出图？</h4>
<p>X3 已有跑通的<b>角色皮肤换装 AI 出图工作流</b>（世界杯足球宝贝案），能拿英雄现役立绘当锚生成新皮主稿；
头像框／表情／头衔／礼包主视觉这类纯 2D 也能 AI 端到端出成品。</p>
<p><b>走 AI</b>：省美术工时，但角色身份还原和"贵感"（刺绣密度）需要多轮迭代，$99.99 那两张风险更高。<br>
<b>走美术</b>：4 张主稿的工时，质量可控。</p>
<div class="rec"><b>建议</b>：$99.99 那两张（凌霜礼服／夜玫瑰血宴）<b>美术手绘</b>——它们卖的就是完成度，
而"完成度对不起价格"是调研里翻车的第一公约数；$19.99 的两张和全部 2D 配套件<b>走 AI</b>。</div>
</div>

<div class="q">
<div class="num">DECISION 02</div>
<h4>周年是第几年？→ 决定要不要多画一张典藏标签图</h4>
<p>配置表现有 7 个典藏标签：<code>title1=1周年</code> <code>title2=传说</code> <code>title3=史诗</code>
<code>title4=限定</code> <code>title5=至尊</code> <code>title6=夏日</code> <code>title7=黑金</code>。</p>
<p>沿用 <code>title2 传说</code> / <code>title3 史诗</code> → <b class="good">零美术</b>；
要打"2周年"这类专属标签 → <b>需美术新出一张 title 图</b>（"夏日"就是节日名当标签的先例）。</p>
<div class="rec">顺带：<b>聊天表情一套几枚</b>也要定（3 枚够用还是更多）——每枚两份资产，枚数直接乘工作量。</div>
</div>

<h2>06 · Specs<span class="cn">规格与命名（执行单用，方向定案后再交美术）</span></h2>

<details><summary>皮肤 ID 与文件命名（已按配置表实查）</summary>
<div class="tblwrap"><table>
<thead><tr><th>皮肤</th><th>heroId</th><th>新皮肤 ID</th><th>资源后缀</th></tr></thead>
<tbody>
<tr><td>赛米拉·星光盛典主理人</td><td>1017</td><td><b>101703</b>（现有 101701/101702）</td><td><code>Skin03</code></td></tr>
<tr><td>凌霜·鎏金纪年夜宴礼服</td><td>1043</td><td><b>104301</b>（现有只有晋升皮 10431/2/3）</td><td><code>Skin01</code></td></tr>
<tr><td>阿迪娜·稻草人新娘</td><td>1022</td><td><b>102202</b>（现有 102201）</td><td><code>Skin02</code></td></tr>
<tr><td>夜玫瑰·暗夜血宴</td><td>1042</td><td><b>104201</b>（现有只有晋升皮 10421/2）</td><td><code>Skin01</code></td></tr>
</tbody></table></div>
<p style="font-size:13px;color:var(--tx2)">短号 = heroId − 1000（1043 → 43）。</p>
</details>

<details><summary>四件资产规格（路径 / 尺寸 / 构图基准）</summary>
<div class="tblwrap"><table>
<thead><tr><th>资产</th><th>HeroSkin 列</th><th>路径（<code>client\\Assets\\Res\\</code>）</th><th>规格</th><th>构图基准</th></tr></thead>
<tbody>
<tr><td>全身立绘</td><td>col6 <code>DK_皮肤立绘</code></td><td><code>UI\\Spirits\\Role\\FullLength\\Role_F_&lt;短号&gt;_Skin&lt;nn&gt;.png</code></td><td>1024×1536 RGBA</td><td>角色占高 89~95%，居中，脚底锚定，底留 2~4%</td></tr>
<tr><td>英雄卡</td><td>col9 <code>DK_皮肤英雄卡</code></td><td><code>UI\\Spirits\\Role\\HeroCard\\Role_C_&lt;短号&gt;_Skin&lt;nn&gt;.png</code></td><td>308×420 RGBA</td><td>半身（头顶~腰），四边出血撑满</td></tr>
<tr><td>头像</td><td>col5 <code>DK_皮肤头像</code></td><td><code>...\\Character Portraits\\Img_C_H_&lt;短号&gt;_Skin&lt;nn&gt;.png</code></td><td>256×256 RGBA</td><td><b>脸占画高 33~40%</b>，圆形柔边+肩线平切</td></tr>
<tr><td>展示视频</td><td>col20 <code>DK_皮肤视频</code></td><td><code>Video\\VideoRes\\HeroSkin\\&lt;名&gt;_sbs.mp4</code></td><td>SBS <b>1216×1080</b>，0.6~3.3MB，h264 无音轨</td><td>仅 $99.99 两款</td></tr>
</tbody></table></div>
<p style="font-size:13px;color:var(--tx2)">后三件由 <code>hero_skin_derive.py</code> 从主稿派生；视频落库必须走
<code>client\\Tools\\VideoTools\\compress_video.py</code>（对齐 pre-commit 视频校验钩子）。</p>
</details>

<details><summary>配套件规格（头像框 / 头衔 / 表情 / 礼包图）</summary>
<div class="tblwrap"><table>
<thead><tr><th>资源</th><th>尺寸</th><th>备注</th></tr></thead>
<tbody>
<tr><td>头像框</td><td>256×256 RGBA</td><td>透空内径 Ø165（容差150–180，<b>必须真透空</b>）；单边环厚 45（容差40–55）；环外径 ~248 留 2~4px 边；左右对称</td></tr>
<tr><td>头衔铭牌</td><td>752×192</td><td>另需 ItemIcons 小图标</td></tr>
<tr><td>聊天表情</td><td>动图 GIF + 静态 icon 256×256</td><td>⚠️ GIF 的 LSD 背景色索引必须 == GCE 透明色索引，否则游戏里显灰底</td></tr>
<tr><td>礼包 tab / 主视觉</td><td>跟复用源同尺寸</td><td>尺寸<b>不要假设统一值</b>，取被替换的那张现役图的实际尺寸</td></tr>
</tbody></table></div>
</details>

<details><summary>配置落地要点（美术不用管，配表时别漏）</summary>
<div class="tblwrap"><table>
<thead><tr><th>项</th><th>内容</th></tr></thead>
<tbody>
<tr><td><b>要动两张表</b></td><td><code>Hero__HeroSkin</code> 加皮肤行 <b>＋</b> <code>Hero__Hero</code> 的皮肤列表列加新皮肤 ID。⚠️<b>凌霜 1043 / 夜玫瑰 1042 这一列现在是空的</b>（她们没有任何付费皮），漏加会影响英雄界面／创建部队界面的皮肤 list 显示</td></tr>
<tr><td>⚠️ <b>赛米拉的 101703 已被预留</b></td><td><code>Hero__Hero</code> 里赛米拉的皮肤列表已写 <code>101701|101702|101703|101704</code>，但 HeroSkin 表只存在 101701/101702 —— <b>101703 是别人预留的位</b>，占用前先确认没和其它需求撞（弗莱彻 103002/103003、哈妮 103602/103603 同样有预留）</td></tr>
<tr><td>兵种 → 属性必须匹配</td><td>实查：<b>赛米拉/夜玫瑰=射手(220002)、凌霜/阿迪娜=斗士(220003)</b>（1=猎人 2=射手 3=斗士）。克隆行最容易漏改这处，白给一个用不上的加成</td></tr>
<tr><td>属性数值梯度</td><td>线上实数：传说档 <code>10000</code>(=+100%)、史诗档 <code>5000</code>(=+50%)；虚战力 = 属性数值 ×10~12</td></tr>
<tr><td>典藏标签</td><td><code>title2=传说</code>（$99.99）／<code>title3=史诗</code>（$19.99）；卡片边框 <code>bg2</code>/<code>bg3</code>。均复用现成</td></tr>
</tbody></table></div>
</details>

<details><summary>⚠️ 两处要程序/客户端先确认的</summary>
<ol>
<li><b>$19.99 静态皮不出 Spine 也不出视频</b> → 客户端在皮肤预览／英雄详情里会走 <code>DK_Fullbody</code> 静态立绘降级显示。
这条链路要先确认真的正常（<b>现役静态皮都还配着 Spine，没有"纯静态"先例</b>）。</li>
<li><b>活动界面展示皮肤要配两处</b>：<code>HeroSkin.col20</code> 只管英雄详情页，活动界面（开箱／大奖展示）读的是
<code>ActvOnline.col50 DK_视频</code>，<b>只配一处另一处不生效</b>（马戏节踩过）。</li>
</ol>
</details>

<footer>
X3 · 周年庆 &amp; 万圣节皮肤美术需求 v0.1 · 2026-08-07<br>
配套：<b>X3_周年+万圣皮肤方案_v0.1.md</b>（档位/定价/拍板）·
<b>X3_皮肤品质三层化_外显稀缺度调研</b> §9 礼服专题 ·
<b>X3_皮肤投放节奏_一页纸_v0.2</b><br>
图片＝配置表实查后从客户端 <code>Res\\UI\\Spirits\\Role\\</code> 取的现役资源，已全部 base64 内嵌，单文件可转发。
</footer>
</div>
"""

HTML = HTML.replace('__FRAME_SECTION__', FRAME_SECTION)

for key, val in [('__SAMIRA__', 'samira'), ('__FROST__', 'frost'), ('__ADINA__', 'adina'),
                 ('__NIGHTROSE__', 'nightrose'), ('__WILLOW__', 'willow_c'),
                 ('__HONEY__', 'honey_c'), ('__FLETCHER__', 'fletcher_c'),
                 ('__ADINA_C__', 'adina_c'), ('__SAMIRA_C__', 'samira_c')]:
    HTML = HTML.replace(key, D[val])

tmp = OUT + '.tmp'
with open(tmp, 'w', encoding='utf-8') as f:
    f.write(HTML)
os.replace(tmp, OUT)
print(f"\nOK -> {OUT}\n     {os.path.getsize(OUT)/1024/1024:.2f}MB")
assert '__' not in HTML.split('<style>')[0], "占位符未全部替换"
print("占位符全部替换 ✅")
