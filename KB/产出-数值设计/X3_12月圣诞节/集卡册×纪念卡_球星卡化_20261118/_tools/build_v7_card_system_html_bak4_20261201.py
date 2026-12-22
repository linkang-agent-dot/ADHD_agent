# -*- coding: utf-8 -*-
"""生成《X3 球星卡 · 卡片体系 v7》单文件 HTML —— 12-01 重构为「纯广度」版。
用户 12-01 拍板：
  ①「收藏卡建议是不做升档，就是纯广度，多出来的就回收，回收可以换抽卡的道具」
  ② T1~T5 改为「卡的固定稀有度」（否：同卡多平行版本 / 整体取消档位）
  ③「抽奖的道具你可以参考现实球星卡的设计层级」
  ④「排行特卡拆两个，一个TOP20 一个TOP3，然后有一个抽奖特卡，不限量但是极难获取」
卡面铁律（11-24）：底图只用现役纪念卡 face1 真卡面；工艺 = 覆在卡面上的光效层/边框；禁 v6 透明人物分层/碎钻/黑金蚀刻。
数值：一套 12 张 = 普通 6 / 稀有 4 / 传说 2（11-24 套卡草案），满套 ≈ 拉满 2 张大富翁纪念卡（120% / 48,000）。
抽卡道具模拟：_tools/breadth_box_sim.py。深度图：_tools/make_depth_map.py。CSS/视差 JS：_tools/v7_assets/。
用法：python -X utf8 build_v7_card_system_html.py
"""
import base64, io, json, os, re, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
ASSETS = os.path.join(HERE, "v7_assets")
OUT_HTML = os.path.join(BASE, "球星卡_卡片体系_v7_单文件.html")
DESKTOP_HTML = r"C:\Users\linkang\Desktop\球星卡_卡片体系_v7.html"
FACE_DIR = r"C:\x3-project\client\Assets\Res\UI\Spirits\MemorialCardUpgrade"
PARALLAX_DEMO_URL = "https://demo.tap4fun.com/x3-card-depth-parallax_eaae434f/"
DEPTH_DIR = os.path.join(BASE, "效果图", "深度视差")
PX_FACE = r"Tiamat\img_memorial_card_111_face1.png"

# 一套 12 张（示意：圣诞系列角色未定，借现役卡面；已排除带南瓜/万圣元素的 luna/nightrose/hani/adina）
CARDS = [  # key, 路径, 名字, 稀有度 c/r/l
    ("tiamat", r"Tiamat\img_memorial_card_111_face1.png", "提亚马特", "l"),
    ("celeste", r"Celeste\celeste_t2_face1.png", "星璃", "l"),
    ("elina", r"Elina\elina_t2_face1.png", "艾琳娜", "r"),
    ("crystal", r"Crystal\crystal_t2_face1.png", "克里斯塔尔", "r"),
    ("liuliu", r"Liuliu\liuliu_t2_face1.png", "柳柳", "r"),
    ("marina", r"Marina\marina_t2_face1.png", "玛丽娜", "r"),
    ("samira", r"Samira\samira_t2_face1.png", "萨米拉", "c"),
    ("amina", r"Amina\img_memorial_card_101_face1.png", "阿米娜", "c"),
    ("elysia", r"Elysia\elysia_t2_face1.png", "爱丽希雅", "c"),
    ("frost", r"Frost\frost_t2_face1.png", "弗洛斯特", "c"),
    ("hopkins", r"Hopkins\hopkins_t2_face1.png", "霍普金斯", "c"),
    ("cleopatra", r"Cleopatra\cleopatra_t2_face1.png", "克娄巴特拉", "c"),
]
RAR = {  # 稀有度: 名, CSS 类, 单卡属性%(单兵种), 战力, 回收分, 卡面工艺
    "c": ("普通", "tier-t1", 4, 1600, 1, "现役卡面原样"),
    "r": ("稀有", "tier-t2", 6, 2400, 4, "Refractor 细线折光 + 银边"),
    "l": ("传说", "tier-t3 leg", 10, 4000, 15, "Prizm 棱镜 + 烫金箔边 + 全球编号 + 首发钢印"),
    "sp": ("特卡", "tier-t5", 0, 0, 100, "Superfractor 金漩涡 + 双层流光边框 + 金属铭牌 + 来源徽章 + 签名"),
}
MILE = [("集齐 6 张普通", "全兵种 +1%", 3000), ("集齐 4 张稀有", "全兵种 +1.5%", 4500), ("集齐全套 12 张", "全兵种 +4.4%", 13200)]
SERIAL = {"tiamat": "No.0213", "celeste": "No.0087"}
MARK = {"top3": "<i>♛</i>RANK<br>#1", "top20": "<i>❦</i>TOP<br>20", "lucky": "<i>✦</i>LUCKY"}
VCHIP = {"top3": "1 OF 1", "top20": "07 / 20", "lucky": "No.0042"}
T5_VARIANTS = [
    ("top3", "特卡 · TOP3", "1 OF 1 · 名次 #1~#3 各 1 张 · 金冠冕 + 金光最强"),
    ("top20", "特卡 · TOP20", "名次/20（04~20）· 铂金铭牌 + 月桂荣誉徽"),
    ("lucky", "特卡 · 抽奖", "全球顺序号 · 不限量极难 · 极光外圈 + 幸运纹章"),
]


def b64(path, max_w, q):
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, format="WEBP", quality=q)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def b64_png(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def card(face, rar, name="", cls="", extra="", variant=""):
    css = RAR[rar][1]
    chip = VCHIP.get(variant) or SERIAL.get(face, "") if rar in ("l", "sp") else ""
    if rar == "sp":
        chip = VCHIP.get(variant, "1 OF 1")
    vcls = f" v-{variant}" if variant else ""
    return f"""<div class="card-3d {cls} {css}{vcls}" data-tilt data-rar="{rar}" {extra}>
      <img class="art" data-face="{face}" alt="{name}">
      <div class="foil-layer"></div><div class="glare-layer"></div><div class="fx-ring"></div><div class="fx-inner"></div>
      <div class="ov">
        <div class="ov-top"><span class="serial-stamp">{chip}</span><span class="first-stamp">2026.12 · 1ST</span></div>
        <div class="sig-plate"><span class="sig-to">SIGNED FOR</span><span class="sig-name sig-s1">Captain Lin</span></div>
      </div>
      <div class="src-mark">{MARK.get(variant, '')}</div>
      <div class="lock-txt">未收录</div>
    </div>"""


def wall():
    items = [("samira", "c"), ("elina", "r"), ("tiamat", "l")]
    out = []
    for f, r in items:
        n, _, pct, pw, rec, craft = RAR[r]
        out.append(f"<div class='wall-item'>{card(f, r, n)}<div class='wall-meta'><b><span>{n}</span><span>+{pct}%</span></b><span>{craft}</span></div></div>")
    out.append(f"<div class='wall-item active-tier'>{card('tiamat', 'sp', '特卡', variant='top3')}<div class='wall-meta'><b><span>特卡 TOP3</span><span>外观</span></b><span>{RAR['sp'][5]}</span></div></div>")
    return "".join(out)


def slots():
    out = []
    for grp, label in (("l", "传说 · 2 张"), ("r", "稀有 · 4 张"), ("c", "普通 · 6 张")):
        cells = "".join(f"<div class='slot' data-k='{k}' data-r='{r}'>{card(k, r, n, 'sm')}<div class='slot-name'>{n}</div></div>"
                        for k, _, n, r in CARDS if r == grp)
        out.append(f"<div class='rar-group g-{grp}'><div class='rar-h'>{label} <span class='dim'>单卡 +{RAR[grp][2]}% 单兵种 · 重复回收 {RAR[grp][4]} 分</span></div><div class='slots s-{grp}'>{cells}</div></div>")
    return "".join(out)


def rar_rows():
    rows = []
    for r in ("c", "r", "l", "sp"):
        n, _, pct, pw, rec, craft = RAR[r]
        cnt = {"c": 6, "r": 4, "l": 2, "sp": "TOP3 / TOP20 / 抽奖"}[r]
        attr = f"<b>+{pct}%</b><div class='dim'>战力 {pw:,}</div>" if pct else "<b>0</b><div class='dim'>纯外观 + 荣誉（⑧ 第 9 题）</div>"
        num = {"c": "—", "r": "—", "l": "全球顺序号", "sp": "TOP3 1 OF 1 · TOP20 名次/20 · 抽奖顺序号"}[r]
        rows.append(f"<tr><td style='white-space:nowrap'><span class='tier-dot {RAR[r][1].split()[0].replace('tier-', '')}'></span><b>{n}</b></td><td>{cnt}</td><td>{craft}</td><td>{num}</td>"
                    f"<td class='num'>{attr}</td><td class='num'>{rec}</td></tr>")
    return "\n".join(rows)


def main():
    faces = {k: b64(os.path.join(FACE_DIR, p), 420, 82) for k, p, _, _ in CARDS}
    px = {"color": b64(os.path.join(FACE_DIR, PX_FACE), 510, 86),
          "depth": b64_png(os.path.join(DEPTH_DIR, "tiamat_face1_depth.png")),
          "mask": b64_png(os.path.join(DEPTH_DIR, "tiamat_face1_depth_framemask.png"))}
    css = io.open(os.path.join(ASSETS, "v7.css"), encoding="utf-8").read() + EXTRA_CSS
    pxjs = io.open(os.path.join(ASSETS, "parallax.js"), encoding="utf-8").read().replace("%%PX_JSON%%", json.dumps(px))
    spx = io.open(os.path.join(ASSETS, "spx.html"), encoding="utf-8").read().replace("%%PX_DEMO_URL%%", PARALLAX_DEMO_URL)
    face_btns = "".join(f"<button class='btn{' on' if k == 'tiamat' else ''}' data-face-btn='{k}'>{n}</button>" for k, _, n, _ in CARDS[:6])
    trio = "".join(f"<div class='wall-item'>{card('tiamat', 'sp', n, variant=v)}<div class='wall-meta'><b><span>{n}</span><span>外观</span></b><span>{d}</span></div></div>" for v, n, d in T5_VARIANTS)
    html = TEMPLATE
    repl = {"%%CSS%%": css, "%%FACES_JSON%%": json.dumps(faces), "%%RAR_ROWS%%": rar_rows(), "%%WALL%%": wall(),
            "%%SLOTS%%": slots(), "%%STUDIO_CARD%%": card("tiamat", "l", "主舞台", "big", 'id="bigCard"', variant="top3"),
            "%%FACE_BTNS%%": face_btns, "%%SPX%%": spx, "%%PXJS%%": pxjs, "%%T5_TRIO%%": trio,
            "%%CARDS_JSON%%": json.dumps({k: r for k, _, _, r in CARDS})}
    for k, v in repl.items():
        html = html.replace(k, v)
    assert "%%" not in html, re.findall(r"%%\w+%%", html)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    shutil.copyfile(OUT_HTML, DESKTOP_HTML)
    print("OK", OUT_HTML, os.path.getsize(OUT_HTML) // 1024, "KB")


EXTRA_CSS = r"""
/* ===== 12-01 纯广度版 ===== */
.tier-t3.leg .first-stamp{visibility:visible}
.tier-dot.t1{background:#8aa9c8}
.rar-group{margin-bottom:12px}.rar-h{font-size:13px;font-weight:800;color:var(--gold2);margin:0 0 6px}
.g-l .rar-h{color:#f6c56a}.g-r .rar-h{color:#cfd8e6}.g-c .rar-h{color:#9fb6cf}
.slots.s-l{grid-template-columns:repeat(2,minmax(0,150px))}.slots.s-r{grid-template-columns:repeat(4,minmax(0,1fr))}.slots.s-c{grid-template-columns:repeat(6,minmax(0,1fr))}
@media(max-width:820px){.slots.s-c{grid-template-columns:repeat(3,minmax(0,1fr))}.slots.s-r{grid-template-columns:repeat(2,minmax(0,1fr))}}
.slot{cursor:pointer}
.wall4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:16px}
@media(max-width:860px){.wall4{grid-template-columns:repeat(2,minmax(0,1fr))}}
.boxes{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
@media(max-width:900px){.boxes{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.boxes{grid-template-columns:1fr}}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;display:flex;flex-direction:column;gap:6px;font-size:12.5px;color:#d8cbb6}
.box h4{margin:0;font-size:15px;color:var(--gold2)}.box .px{font-size:20px;font-weight:800;color:var(--gold2)}
.box .art-box{height:92px;border-radius:10px;display:grid;place-items:center;font:800 13px/1.2 Georgia,serif;letter-spacing:1px;color:#1b1206;text-align:center}
.b1 .art-box{background:linear-gradient(135deg,#d9c7a2,#a88a5a)}
.b2 .art-box{background:linear-gradient(135deg,#9fd0ff,#cfe6ff 40%,#7aa6d8);box-shadow:inset 0 0 0 3px #e8f2ff}
.b3 .art-box{background:linear-gradient(135deg,#7a5212,#ffe9a8 35%,#b07a22 60%,#fff3c4);box-shadow:inset 0 0 0 3px #3a2408}
.b4 .art-box{background:radial-gradient(circle at 50% 40%,#3a2608,#120b04 75%);color:#ffe6a6;box-shadow:0 0 0 3px #f6d27a,0 0 18px rgba(255,205,110,.6)}
.odds{display:flex;height:9px;border-radius:5px;overflow:hidden;margin:2px 0}
.odds i{display:block;height:100%}.odds .oc{background:#8aa9c8}.odds .or{background:#cfd8e6}.odds .ol{background:#f6c56a}
.calc{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:13px;color:var(--muted)}
.calc .inp{width:110px}
"""

TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 球星卡｜卡片体系 v7</title>
<style>%%CSS%%</style>
</head>
<body>
<nav class="topnav"><div class="topnav-inner">
  <div class="brand"><span class="pill">v7 纯广度</span><span>X3 圣诞｜球星卡 · 卡片体系</span></div>
  <div class="nav-links">
    <a href="#s1">① 体系</a><a href="#s2">② 稀有度卡面</a><a href="#s3">③ 属性</a><a href="#sbox">④ 抽卡道具</a>
    <a href="#st5">⑤ 特卡</a><a href="#spx">⑥ 深度视差</a><a href="#s5">⑦ 落地</a><a href="#s6" class="cta">⑧ 拍板</a>
  </div>
</div></nav>

<div class="wrap">
<header class="hero">
  <div class="hero-tag">2026-12-01 重构 · 纯广度（不升档）· 单文件 · 只读查证零改动</div>
  <h1>球星卡 v7：一套 12 张，稀有度出生就定，重复卡回收换抽卡道具</h1>
  <p class="lead">按你 12-01 定的：<b>不做升档，只拼广度</b>；原来的 T1~T5 变成<b>卡的固定稀有度</b>（普通 / 稀有 / 传说 + 特卡）；多出来的卡<b>全部回收</b>，回收分只能换抽卡道具；抽卡道具<b>照现实球星卡产品线分 4 层</b>。数值全部 <span class="badge b-gold">建议·待定</span>。</p>
  <div class="kpi-grid">
    <div class="kpi"><div class="k-label">一套卡</div><div class="k-val">12 张</div><div class="k-sub">普通 6 / 稀有 4 / 传说 2 + 特卡；2 期大富翁 = 1 套</div></div>
    <div class="kpi"><div class="k-label">满套战力</div><div class="k-val">≈ 48,000</div><div class="k-sub">= 拉满 2 张大富翁纪念卡（120% / 48,000）</div></div>
    <div class="kpi"><div class="k-label">抽卡道具</div><div class="k-val">4 层</div><div class="k-sub">补给包 / 典藏礼盒 / 珍藏盒 / 至尊盒</div></div>
    <div class="kpi"><div class="k-label">重复卡</div><div class="k-val" style="color:var(--green)">全回收</div><div class="k-sub">回收分最多换到典藏礼盒，刷不出特卡</div></div>
  </div>
</header>

<section id="s1">
  <div class="sec-head"><h2><span class="sec-num">1</span>体系一张图</h2><span class="sec-sub">闭环：道具 → 卡 → 重复回收 → 道具</span></div>
  <div class="flow-box">
  <svg viewBox="0 0 1160 260" width="100%" style="min-width:880px;display:block" font-family="Microsoft YaHei">
    <defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1L10 5L0 9z" fill="#d9a85a"/></marker></defs>
    <g font-size="13">
    <rect x="10" y="20" width="210" height="110" rx="12" fill="#362614" stroke="#7a5c34"/>
    <text x="115" y="48" text-anchor="middle" fill="#ffe5ad" font-weight="800" font-size="15">抽卡道具 4 层</text>
    <text x="115" y="72" text-anchor="middle" fill="#ece2d0" font-size="12">补给包 · 典藏礼盒</text>
    <text x="115" y="92" text-anchor="middle" fill="#ece2d0" font-size="12">珍藏盒 · 至尊盒</text>
    <text x="115" y="114" text-anchor="middle" fill="#857662" font-size="11.5">每个道具开 1 张</text>
    <line x1="222" y1="70" x2="290" y2="70" stroke="#d9a85a" stroke-width="1.6" marker-end="url(#a)"/>
    <rect x="292" y="20" width="250" height="110" rx="12" fill="#22170d" stroke="#f4c977"/>
    <text x="417" y="48" text-anchor="middle" fill="#ffe5ad" font-weight="800" font-size="15">开出 1 张卡</text>
    <text x="417" y="74" text-anchor="middle" fill="#ece2d0" font-size="12.5">没有 → 收录（点亮格子）</text>
    <text x="417" y="96" text-anchor="middle" fill="#ece2d0" font-size="12.5">已有 → 自动转回收分</text>
    <text x="417" y="118" text-anchor="middle" fill="#857662" font-size="11.5">普 1 · 稀 4 · 传 15 · 特卡 100</text>
    <line x1="544" y1="50" x2="612" y2="50" stroke="#d9a85a" stroke-width="1.6" marker-end="url(#a)"/>
    <rect x="614" y="14" width="260" height="72" rx="12" fill="#22170d" stroke="#f4c977"/>
    <text x="744" y="42" text-anchor="middle" fill="#ffe5ad" font-weight="800">卡按稀有度给固定属性</text>
    <text x="744" y="66" text-anchor="middle" fill="#b4a48d" font-size="12">普 4% · 稀 6% · 传 10%（单兵种）</text>
    <line x1="876" y1="50" x2="930" y2="50" stroke="#d9a85a" stroke-width="1.6" marker-end="url(#a)"/>
    <rect x="932" y="14" width="218" height="72" rx="12" fill="#22170d" stroke="#f4c977"/>
    <text x="1041" y="42" text-anchor="middle" fill="#ffe5ad" font-weight="800">集齐里程（全兵种）</text>
    <text x="1041" y="66" text-anchor="middle" fill="#b4a48d" font-size="12">普通 / 稀有 / 全套</text>
    <rect x="614" y="120" width="260" height="66" rx="12" fill="#1c2a20" stroke="#5ad08b"/>
    <text x="744" y="146" text-anchor="middle" fill="#8af0b4" font-weight="800">回收分 → 只换补给包 / 典藏礼盒</text>
    <text x="744" y="168" text-anchor="middle" fill="#b4a48d" font-size="12">10 分 / 40 分；换不到珍藏盒、至尊盒</text>
    <line x1="544" y1="110" x2="612" y2="150" stroke="#5ad08b" stroke-width="1.6" marker-end="url(#a)"/>
    <path d="M614 176 C 420 240, 200 230, 115 134" fill="none" stroke="#5ad08b" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#a)"/>
    <rect x="932" y="120" width="218" height="66" rx="12" fill="#2b1420" stroke="#c28bff"/>
    <text x="1041" y="146" text-anchor="middle" fill="#e0c2ff" font-weight="800">特卡 3 种（🔒）</text>
    <text x="1041" y="168" text-anchor="middle" fill="#b4a48d" font-size="12">榜 TOP3 · 榜 TOP20 · 抽奖</text>
    <text x="300" y="250" fill="#b4a48d" font-size="12.5">抽奖特卡只在珍藏盒 / 至尊盒里判定 ⇒ 回收分永远刷不出特卡。老纪念卡（45 组，LV 喂张数）原样不动。</text>
    </g>
  </svg>
  </div>
  <div class="carry">
    <div class="keep"><h4>✔ 这版定下的</h4><ul>
      <li>不升档：拿到即收录，同一张卡没有第二个版本</li><li>T1~T5 → 固定稀有度：普通 / 稀有 / 传说 / 特卡</li>
      <li>重复全部回收，回收分只换抽卡道具（闭环）</li><li>卡面工艺沿用 12-01 那套，改成标稀有度</li></ul></div>
    <div class="drop"><h4>✘ 作废的</h4><ul>
      <li>T1~T5 逐档升级、「只算最高档」、按档位转回收分 10/30/100/300</li><li>系列木桶（齐 T2/T3/T4）→ 改成集齐普通 / 稀有 / 全套</li>
      <li>效果图里的「升档弹窗」「T1~T5 档位阶梯」</li><li>同一张卡做多个平行版本、整体取消档位（12-01 用户否）</li></ul></div>
  </div>
</section>

<section id="s2">
  <div class="sec-head"><h2><span class="sec-num">2</span>稀有度卡面：一眼分得出普通 / 稀有 / 传说 / 特卡</h2><span class="sec-sub">底图全部 = 现役 face1 真卡面；工艺只是覆层 + 边框</span></div>
  <div class="studio">
    <div class="stage">%%STUDIO_CARD%%<div class="note" style="text-align:center;margin-top:12px">👆 鼠标在卡面上滑 = 手机倾斜看光效（示意，正式 Shader 由 TA 做）</div></div>
    <div class="ctrl">
      <div style="font-size:16px;font-weight:700;color:var(--gold2)">同一张卡面，换稀有度看工艺</div>
      <div class="ctrl-row"><span class="ctrl-label">稀有度</span>
        <button class="btn" data-st="c">普通</button><button class="btn" data-st="r">稀有</button><button class="btn on" data-st="l">传说</button>
        <button class="btn" data-st="top3">特卡 TOP3</button><button class="btn" data-st="top20">特卡 TOP20</button><button class="btn" data-st="lucky">特卡 抽奖</button></div>
      <div class="ctrl-row"><span class="ctrl-label">卡面</span>%%FACE_BTNS%%</div>
      <div class="ctrl-row"><span class="ctrl-label">签名</span><input id="inpSig" class="inp" value="Captain Lin" maxlength="18"><span class="dim">只在特卡上（⑧ 第 2 题）</span></div>
      <div class="spec" id="spec"></div>
      <div class="note">示意卡面借现役纪念卡；圣诞系列 12 个角色未定。稀有度只看卡面工艺，不再有「同一张卡升档」。</div>
    </div>
  </div>
  <div class="wall4">%%WALL%%</div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>稀有度</th><th>一套几张</th><th>卡面工艺（参照真实球星卡）</th><th>编号</th><th style="text-align:right">单卡属性<br><span class="dim">单兵种</span></th><th style="text-align:right">重复回收分</th></tr></thead>
    <tbody>%%RAR_ROWS%%</tbody>
  </table></div>
  <div class="carry" style="margin-top:12px">
    <div class="keep"><h4>工艺怎么对应（12-01 那套原样平移）</h4><ul>
      <li><b>普通</b> = 卡面原样（原 T1）</li>
      <li><b>稀有</b> = Topps Chrome <b>Refractor</b>：细密彩虹斜线，只在随倾斜扫过的亮带里显形 + 银色镀铬边（原 T2）</li>
      <li><b>传说</b> = Panini <b>Prizm</b>：三角棱镜格 + 光源放射光束 + 整卡随倾斜转色 + 烫金箔边 + 全球编号 + 首发钢印（原 T3，钢印从原 T4 挪来）</li>
      <li><b>特卡</b> = Topps <b>Superfractor 1/1</b>：金漩涡 + 全息 + 双层流光边框 + 金属铭牌 + 来源徽章 + <b>签名</b></li></ul></div>
    <div class="drop"><h4>铁律核对</h4><ul>
      <li>全部是覆在 face1 上的光效层或边框，不抠人物、不分层</li>
      <li>没用 v6 的碎钻 / 黑金蚀刻；Cracked Ice 碎冰和碎钻观感太近，没用（⑧ 第 14 题）</li>
      <li>特卡的金漩涡会给人物整体染一层金色，透明度压在 50%，人物仍看得清</li></ul></div>
  </div>
</section>

<section id="s3">
  <div class="sec-head"><h2><span class="sec-num">3</span>属性：卡按稀有度给固定值 + 集齐里程</h2><span class="sec-sub">点格子 = 收录 / 取消；满套对标拉满 2 张大富翁纪念卡</span></div>
  <div class="sandbox">
    <div>
      <div class="presets">
        <button class="btn" data-preset="f2p">只用免费（平均 10 张）</button>
        <button class="btn" data-preset="mid">缺 1 张传说</button>
        <button class="btn" data-preset="full">集齐全套</button>
        <button class="btn" data-preset="none">清空</button>
      </div>
      %%SLOTS%%
      <div class="rule" id="ruleBox" style="grid-template-columns:repeat(3,minmax(0,1fr))">
        <div data-m="c"><b>集齐 6 张普通</b>全兵种 +1%（3,000）</div>
        <div data-m="r"><b>集齐 4 张稀有</b>全兵种 +1.5%（4,500）</div>
        <div data-m="all"><b>集齐全套 12 张</b>全兵种 +4.4%（13,200）+ 称号</div>
      </div>
    </div>
    <div class="panel">
      <div class="pv"><span>已收录</span><b id="oOwn">0/12</b></div>
      <div class="pv"><span>单卡属性合计（单兵种）</span><b id="oSingle">0%</b></div>
      <div class="pv"><span>集齐里程（全兵种）</span><b id="oMile">0%</b></div>
      <div class="pv"><span>总战力</span><b id="oPower">0</b></div>
      <div><div class="bar"><i id="barMe" style="width:0"></i></div><div class="note" style="margin-top:4px">本套</div></div>
      <div><div class="bar ref"><i style="width:100%"></i></div><div class="note" style="margin-top:4px">锚点：拉满 2 张大富翁纪念卡 = 48,000</div></div>
      <div class="note" id="oCmp">—</div>
    </div>
  </div>
  <div class="tbl-wrap" style="margin-top:12px"><table>
    <thead><tr><th>属性来源</th><th>张数</th><th style="text-align:right">每张 / 每项</th><th style="text-align:right">合计</th><th style="text-align:right">战力</th></tr></thead>
    <tbody>
      <tr><td>普通卡</td><td>6</td><td class="num">单兵种 +4%</td><td class="num">24%</td><td class="num">9,600</td></tr>
      <tr><td>稀有卡</td><td>4</td><td class="num">单兵种 +6%</td><td class="num">24%</td><td class="num">9,600</td></tr>
      <tr><td>传说卡</td><td>2</td><td class="num">单兵种 +10%</td><td class="num">20%</td><td class="num">8,000</td></tr>
      <tr><td>里程：集齐普通</td><td>—</td><td class="num">全兵种 +1%</td><td class="num">—</td><td class="num">3,000</td></tr>
      <tr><td>里程：集齐稀有</td><td>—</td><td class="num">全兵种 +1.5%</td><td class="num">—</td><td class="num">4,500</td></tr>
      <tr><td>里程：集齐全套</td><td>—</td><td class="num">全兵种 +4.4%</td><td class="num">—</td><td class="num">13,200</td></tr>
      <tr><td><b>满套合计</b></td><td>12</td><td class="num"></td><td class="num">单兵种 68% + 全兵种 6.9%</td><td class="num"><b>47,900 ≈ 48,000</b></td></tr>
      <tr><td>特卡</td><td>—</td><td class="num">0（推荐，⑧ 第 9 题）</td><td class="num">—</td><td class="num">—</td></tr>
    </tbody></table></div>
  <p class="note">口径照现役纪念卡：单兵种 1% ≈ 400 战力，全兵种 1% ≈ 3,000 战力。卡的属性占 57%，里程占 43%：缺卡也有属性，但集齐全套那一下最值钱，「差 1 张」的动力最强。</p>
</section>

<section id="sbox">
  <div class="sec-head"><h2><span class="sec-num">4</span>抽卡道具：照现实球星卡产品线分 4 层</h2><span class="sec-sub">用户 12-01：「抽奖的道具你可以参考现实球星卡的设计层级」</span></div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>现实产品线（Topps / Panini）</th><th>一份有什么</th><th>保底</th><th style="text-align:right">大致价格</th><th style="text-align:right">相对 Retail</th></tr></thead>
    <tbody>
      <tr><td><b>Retail 零售包</b></td><td>1 包 4~12 张</td><td>无，平行版 / 折光版看运气</td><td class="num">$5~10</td><td class="num">1×</td></tr>
      <tr><td><b>Blaster 礼盒</b></td><td>6~8 包</td><td>常带 1 张零售专属平行版，大奖基本靠运气</td><td class="num">$25~40</td><td class="num">≈ 5×</td></tr>
      <tr><td><b>Hobby 盒</b></td><td>12~24 包</td><td>每盒保底 1~2 张 hit（签名 / 球衣 / 编号卡）</td><td class="num">$100~300</td><td class="num">≈ 30×</td></tr>
      <tr><td><b>Hobby Case</b></td><td>8~12 盒</td><td>加一张 case hit（整箱才有的稀有插卡）</td><td class="num">$1,000~3,000</td><td class="num">≈ 300×</td></tr>
      <tr><td><b>高端盒</b>（Flawless / National Treasures）</td><td>1 盒 8~10 张</td><td>张张都是签名 / 实物 / 低编号；1/1 概率明显更高</td><td class="num">$800~2,500+</td><td class="num">≈ 200~500×</td></tr>
    </tbody></table></div>
  <p class="note">价格是近几年美国市场的大致零售价，只用来看量级，没逐个核。规律：越往上，保底越硬、hit 越多、1/1 越容易出，价格按几倍到几十倍跳。</p>
  <div class="boxes" style="margin-top:14px">
    <div class="box b1"><div class="art-box">补给卡包<br>RETAIL</div><h4>① 补给卡包</h4><div class="px">免费 / 回收 10 分</div>
      <div class="odds"><i class="oc" style="width:70%"></i><i class="or" style="width:25%"></i><i class="ol" style="width:5%"></i></div>
      <div>普通 70% · 稀有 25% · 传说 5%</div><div>保底：无 · 特卡：<b>不判定</b></div><div class="dim">阶段奖 / 拼图 / 集市（每套约 28 个，接现役大富翁免费渠道）</div></div>
    <div class="box b2"><div class="art-box">典藏礼盒<br>BLASTER</div><h4>② 典藏礼盒</h4><div class="px">$4.99 / 回收 40 分</div>
      <div class="odds"><i class="oc" style="width:55%"></i><i class="or" style="width:42%"></i><i class="ol" style="width:3%"></i></div>
      <div>普通 55% · 稀有 42% · 传说 3%</div><div>保底：无 · 特卡：<b>不判定</b></div><div class="dim">中R 入口价；回收分最高只换到这一层</div></div>
    <div class="box b3"><div class="art-box">珍藏盒<br>HOBBY</div><h4>③ 珍藏盒</h4><div class="px">$19.99</div>
      <div class="odds"><i class="or" style="width:80%"></i><i class="ol" style="width:20%"></i></div>
      <div>稀有 80% · 传说 20%</div><div>保底：<b>必出稀有及以上</b>（= Hobby 保底 hit）</div><div>特卡：<b>1/10,000</b></div><div class="dim">只能付费买，回收分换不到</div></div>
    <div class="box b4"><div class="art-box">至尊盒<br>FLAWLESS</div><h4>④ 至尊盒</h4><div class="px">$99.99</div>
      <div class="odds"><i class="ol" style="width:100%"></i></div>
      <div>传说 100%；<b>两张传说都有了 → 改出一张你还没有的卡</b></div><div>特卡：<b>1/1,000</b>（珍藏盒的 10 倍）</div><div class="dim">只能付费买；每期限购建议 5 个</div></div>
  </div>
  <p class="note">每个道具都只开 1 张：守 11-24「一箱只开 1 张，保底做在箱子上」。分层靠概率、保底和特卡判定拉开，不靠张数（⑧ 第 3 题可改成高档盒开多张）。价格档用现有 PackPrice（$4.99 / $19.99 / $99.99），只是建议。</p>

  <div class="g4" style="margin-top:14px">
    <div class="rc"><h3>回收兑换比例</h3>
      <ul><li>回收分：普通 1 · 稀有 4 · 传说 15 · 特卡（同卡重复）100</li>
        <li><b>补给卡包 = 10 分</b>：10 张普通重复，或 3 张稀有，或 1 张传说就换 1 个</li>
        <li><b>典藏礼盒 = 40 分</b>：回收分最多换到这一层</li>
        <li>珍藏盒、至尊盒<b>不开放兑换</b> ⇒ 回收分永远碰不到特卡判定</li></ul></div>
    <div class="rc"><h3>为什么刷不起来（防循环算法）</h3>
      <div class="big">最坏情况：12 张都有了，开出来全是重复。开 1 个道具平均回收多少分，除以它的兑换价 = <b>循环比 r</b>。</div>
      <ul><li>补给卡包：0.70×1 + 0.25×4 + 0.05×15 = <b>2.45 分</b> ÷ 10 = <b>r 0.245</b></li>
        <li>典藏礼盒：0.55×1 + 0.42×4 + 0.03×15 = <b>2.68 分</b> ÷ 40 = <b>r 0.067</b></li>
        <li>r &lt; 1 就会越滚越少：1 个道具最多再滚出 r/(1−r) 个，补给包 ≈ 0.32 个、典藏礼盒 ≈ 0.07 个</li>
        <li>上线后只要守住「改概率或回收分时，r 要小于 0.5」，就刷不起来</li></ul></div>
    <div class="rc"><h3>花多少钱能集齐（模拟 2 万局）</h3>
      <div class="big">先开 28 个免费补给包，再只买一种盒子，直到集齐 12 张：</div>
      <ul><li>只用免费 + 回收：集齐率 <b>10%</b>，平均收录 10.3 / 12</li>
        <li>只买典藏礼盒：中位 <b>$160</b> · P75 $399 · P90 $689</li>
        <li>只买珍藏盒：中位 <b>$160</b> · P75 $300 · P90 $460</li>
        <li>只买至尊盒：中位 <b>$200</b> · P75 $300 · P90 $500</li>
        <li>锚点：现役拉满 2 张大富翁纪念卡的现金部分 ≈ <b>$340</b>（成就礼包 12 张）⇒ <b>P75 ≈ 锚点</b>，运气好比现在便宜，运气差会更贵</li></ul>
      <div class="note">脚本 <code>_tools\breadth_box_sim.py</code>；概率、价格一改就重跑。</div></div>
    <div class="rc"><h3>抽奖特卡在哪生效</h3>
      <ul><li><b>只在珍藏盒（1/10,000）和至尊盒（1/1,000）里判定</b>：每开 1 个盒子额外判一次，中了就多送 1 张，不挤掉本次开出的卡</li>
        <li>不放进补给包、典藏礼盒 ⇒ 免费和回收分都碰不到，特卡只和真金白银挂钩</li>
        <li>假设一期全区开 5 万个珍藏盒 + 5,000 个至尊盒（未核）→ 约 5 + 5 = <b>10 张</b></li>
        <li>不设硬保底；概率必须在开盒界面公示</li></ul>
      <div class="calc" style="margin-top:8px">珍藏盒全区开 <input class="inp" id="lkA" value="50000"> 个 · 至尊盒 <input class="inp" id="lkB" value="5000"> 个 · 我买珍藏盒 <input class="inp" id="lkM" value="20"> 个</div>
      <div class="spec" id="lkOut" style="margin-top:8px"></div></div>
  </div>
</section>

<section id="st5">
  <div class="sec-head"><h2><span class="sec-num">5</span>特卡：TOP3 / TOP20 / 抽奖</h2><span class="sec-sub">🔒 用户 12-01：「排行特卡拆两个，一个TOP20 一个TOP3，然后有一个抽奖特卡，不限量但是极难获取」</span></div>
  <div class="t5trio">%%T5_TRIO%%</div>
  <div class="g4">
    <div class="rc"><h3>外观：同一个华丽基底 + 来源标记 <span class="badge b-rec">推荐</span></h3>
      <div class="big">华丽度 <b>TOP3 &gt; TOP20 = 抽奖</b>，抽奖换一套<b>极光色相</b>，最「特别」。</div>
      <ul><li><b>TOP3</b>：金冠冕徽章 + 金光最强 + 1 OF 1 金铭牌</li><li><b>TOP20</b>：月桂荣誉徽 + 铂金铭牌</li>
        <li><b>抽奖</b>：幸运纹章 + 极光外圈 + 翡翠铭牌。不限量，比 TOP3 华丽会冲淡榜首荣誉；但「极难」值得炫，所以色相独一份</li>
        <li>特卡 = 本套某张卡的特卡版：TOP3 / TOP20 获奖人从 12 张里<b>自选</b>，抽奖特卡随机；同时点亮对应卡格</li></ul></div>
    <div class="rc"><h3>排行榜 <span class="badge b-rec">推荐</span></h3>
      <ul><li><b>排什么</b>：本期「集卡积分」= 每开 1 张按稀有度计分，重复也算（普 1 · 稀 3 · 传 10）。不封顶，不会同分；按收录张数排的话，12 张封顶，满了只能比时间</li>
        <li><b>范围</b>：跨服组（同现役跨服榜分组）</li>
        <li><b>发几张</b>：每组每期 1~3 名各 1 张 TOP3，4~20 名各 1 张 TOP20，共 20 张；<b>不叠拿</b></li>
        <li><b>编号</b>：TOP3 <code>1 OF 1</code> + 名次徽；TOP20 <code>名次 / 20</code>；抽奖 = 全球顺序号</li></ul></div>
  </div>
</section>

%%SPX%%

<section id="s5">
  <div class="sec-head"><h2><span class="sec-num">7</span>落地底座：复用纪念卡，新增开盒和回收</h2><span class="sec-sub">实查 <code>C:\x3-project</code> @ local/df-20261118，只读</span></div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>要素</th><th>复用现成</th><th>要新加</th><th>粗估</th></tr></thead>
    <tbody>
      <tr><td><b>卡 & 稀有度属性</b></td><td>每张卡 = <code>MemorialCard</code> 一组，只用 <code>MemorialCardLevel</code> 1 级行（属性按稀有度配）</td><td>纯配表</td><td>配置</td></tr>
      <tr><td><b>拿到即收录 / 重复转回收分</b></td><td>首张入手自动升 1 级（<code>UnlockAutoMemorialCard</code>）</td><td>重复不再攒张数，改为按稀有度加回收分；存档加回收分字段（<code>[BsonModel]</code> 整包下行，不改 proto）</td><td>服务端 ~0.5d</td></tr>
      <tr><td><b>4 层抽卡道具</b></td><td>道具表 / 礼包表</td><td>新开盒逻辑：按层级概率出卡；至尊盒要读玩家收录状态（Reward 随机组做不到）；珍藏 / 至尊盒加特卡独立判定</td><td>服务端 ~1.5d</td></tr>
      <tr><td><b>回收分兑换</b></td><td>现有兑换商店配置</td><td>回收分作兑换货币，只上补给包 / 典藏礼盒两行</td><td>配置 + 服务端 ~0.5d</td></tr>
      <tr><td><b>全球编号</b></td><td>共享 Redis（<code>ACRedisKeys.cs:10-28</code>）</td><td>传说 / 抽奖特卡按卡 INCR 发号</td><td>服务端 ~0.5d</td></tr>
      <tr><td><b>集齐里程</b></td><td>纪念卡已是属性来源（<code>GetNumericData</code>）</td><td>按收录数算 3 条全兵种加成</td><td>服务端 ~1d</td></tr>
      <tr><td><b>集卡积分榜</b></td><td>现役跨服活动榜</td><td>开卡时加积分；☠ 内容表本服榜要在 <code>ServerActivityRankMeta</code> 按 ActvType 放行，否则不结算</td><td>服务端 ~1d</td></tr>
      <tr><td><b>卡面工艺 + 深度视差</b></td><td>卡图节点 + VideoRoot</td><td>Refractor / Prizm / Superfractor Shader + 视差（见 ⑥）</td><td>TA ~3d · 客户端 ~2.5d</td></tr>
      <tr><td><b>界面</b></td><td>纪念卡册列表 / 详情 / 获得弹窗</td><td>球星卡页签、按稀有度分区的系列页、开盒选择页、新卡收录 / 回收弹窗</td><td>客户端 ~5~6d</td></tr>
    </tbody></table></div>
  <p class="note">合计粗估：服务端 ~5d + 客户端 ~8d + TA ~3d（未请程序评估）。线上是不是所有大区共用一套 Redis，落地前要核。</p>
</section>

<section id="s6">
  <div class="sec-head"><h2><span class="sec-num">8</span>一键拍板（已预选推荐；旧题已按 12-01 重排）</h2><span class="sec-sub">点完复制发我</span></div>
  <div class="dec" id="decBox"></div>
  <div class="out" id="decOut"></div>
  <div class="act"><button class="btn on" id="btnCopy">📋 复制拍板结论</button><span class="tip" id="tip">已复制，粘贴发我即可</span></div>
</section>
</div>

<script>
const FACE = %%FACES_JSON%%;
const CRAR = %%CARDS_JSON%%;
document.querySelectorAll('img[data-face]').forEach(i => i.src = FACE[i.dataset.face]);
document.querySelectorAll('[data-tilt]').forEach(c => { c.style.setProperty('--mx','64%'); c.style.setProperty('--my','34%'); c.style.setProperty('--rb','140deg'); });
document.querySelectorAll('[data-tilt]').forEach(card => {
  card.addEventListener('mousemove', e => {
    const r = card.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
    card.style.transform = `rotateX(${((0.5 - y) * 20).toFixed(1)}deg) rotateY(${((x - 0.5) * 20).toFixed(1)}deg) scale(1.03)`;
    card.style.setProperty('--mx', (x*100).toFixed(1)+'%'); card.style.setProperty('--my', (y*100).toFixed(1)+'%');
    card.style.setProperty('--bgx', (x*100).toFixed(1)+'%'); card.style.setProperty('--bgy', (y*100).toFixed(1)+'%');
    card.style.setProperty('--rb', (x*360).toFixed(0)+'deg');
  });
  card.addEventListener('mouseleave', () => { card.style.transform = ''; });
});
// 卡墙自晃
(function(){ const cs=[...document.querySelectorAll('.wall-item .card-3d')]; let hov=null; cs.forEach(c=>{c.addEventListener('mouseenter',()=>hov=c);c.addEventListener('mouseleave',()=>hov=null);});
  function tick(t){ const x=.5+.32*Math.sin(t/1400), y=.45+.2*Math.sin(t/1100+1); cs.forEach(c=>{ if(c===hov||window.__freeze) return; c.style.setProperty('--mx',(x*100).toFixed(1)+'%'); c.style.setProperty('--my',(y*100).toFixed(1)+'%'); c.style.setProperty('--bgx',(x*100).toFixed(1)+'%'); c.style.setProperty('--rb',(x*360).toFixed(0)+'deg'); }); requestAnimationFrame(tick);} requestAnimationFrame(tick); })();
// 主舞台
const SPEC = {
  c:'<b>普通</b>：现役卡面原样 · 单兵种 +4% · 重复回收 1 分',
  r:'<b>稀有 · Refractor</b>：细密彩虹斜线，只在随倾斜扫过的亮带里显形；银色镀铬边 · +6% · 重复回收 4 分',
  l:'<b>传说 · Prizm</b>：三角棱镜格 + 光源放射光束，倾斜时整卡变色；烫金箔边 + 全球编号 No.0213 + 首发钢印 · +10% · 重复回收 15 分',
  top3:'<b>特卡 TOP3</b>：Superfractor 金漩涡 + 全息；双层流光边框；1 OF 1 金铭牌 + 金冠冕；签名；专属卡背 + 开卡演出；视差最强档',
  top20:'<b>特卡 TOP20</b>：同一个华丽基底；铂金铭牌 07 / 20 + 月桂荣誉徽；签名',
  lucky:'<b>特卡 抽奖</b>：同一个华丽基底换极光外圈；翡翠铭牌 No.0042 + 幸运纹章；签名；只在珍藏盒 / 至尊盒里判定'};
const CLS = {c:'tier-t1',r:'tier-t2',l:'tier-t3 leg',top3:'tier-t5 v-top3',top20:'tier-t5 v-top20',lucky:'tier-t5 v-lucky'};
const CHIP = {c:'',r:'',l:'No.0213',top3:'1 OF 1',top20:'07 / 20',lucky:'No.0042'};
const big = document.getElementById('bigCard');
function setBig(t){
  big.className = 'card-3d big ' + CLS[t];
  big.querySelector('.serial-stamp').textContent = CHIP[t];
  big.querySelector('.src-mark').innerHTML = {top3:'<i>♛</i>RANK<br>#1',top20:'<i>❦</i>TOP<br>20',lucky:'<i>✦</i>LUCKY'}[t] || '';
  document.querySelectorAll('[data-st]').forEach(b => b.classList.toggle('on', b.dataset.st === t));
  document.getElementById('spec').innerHTML = SPEC[t];
}
document.querySelectorAll('[data-st]').forEach(b => b.addEventListener('click', () => setBig(b.dataset.st)));
document.querySelectorAll('[data-face-btn]').forEach(b => b.addEventListener('click', () => {
  big.querySelector('img.art').src = FACE[b.dataset.faceBtn];
  document.querySelectorAll('[data-face-btn]').forEach(x => x.classList.toggle('on', x === b));
}));
document.getElementById('inpSig').addEventListener('input', e => document.querySelectorAll('.sig-name').forEach(n => n.textContent = e.target.value || 'Captain Lin'));
setBig('l');

// 属性沙盘
const PCT={c:4,r:6,l:10}, PW_S=400, PW_A=3000, REF=48000;
const own = {}; Object.keys(CRAR).forEach(k => own[k] = true);
function render(){
  let single=0,n=0,cnt={c:0,r:0,l:0};
  document.querySelectorAll('.slot').forEach(sl=>{ const k=sl.dataset.k, r=sl.dataset.r; sl.classList.toggle('off',!own[k]); if(own[k]){single+=PCT[r];n++;cnt[r]++;} });
  const m = {c:cnt.c===6, r:cnt.r===4, all:n===12};
  const mile = (m.c?1:0)+(m.r?1.5:0)+(m.all?4.4:0);
  const power = single*PW_S + mile*PW_A;
  document.getElementById('oOwn').textContent=n+'/12';
  document.getElementById('oSingle').textContent='+'+single+'%';
  document.getElementById('oMile').textContent='+'+mile.toFixed(1)+'%';
  document.getElementById('oPower').textContent=power.toLocaleString();
  document.getElementById('barMe').style.width=Math.min(100,power/REF*100)+'%';
  document.getElementById('oCmp').textContent='≈ '+(power/24000).toFixed(2)+' 张满级大富翁纪念卡（1 张 = 24,000）';
  document.querySelectorAll('#ruleBox div').forEach(d=>d.classList.toggle('lit', m[d.dataset.m]));
}
document.querySelectorAll('.slot').forEach(sl=>sl.addEventListener('click',()=>{own[sl.dataset.k]=!own[sl.dataset.k];render();}));
const PRESETS={f2p:['tiamat','celeste'], mid:['celeste'], full:[], none:Object.keys(CRAR)};
document.querySelectorAll('[data-preset]').forEach(b=>b.addEventListener('click',()=>{
  Object.keys(CRAR).forEach(k=>own[k]=true);
  if(b.dataset.preset==='f2p'){own.celeste=false;own.marina=false;}
  else (PRESETS[b.dataset.preset]||[]).forEach(k=>own[k]=false);
  document.querySelectorAll('[data-preset]').forEach(x=>x.classList.toggle('on',x===b)); render();}));
render();

// 抽奖特卡计算
(function(){ const f=()=>{const A=+document.getElementById('lkA').value||0,B=+document.getElementById('lkB').value||0,M=+document.getElementById('lkM').value||0;
  const e=A/10000+B/1000, hit=1-Math.pow(1-1/10000,M);
  document.getElementById('lkOut').innerHTML='全区一期预计出 <b>'+e.toFixed(1)+' 张</b>抽奖特卡（珍藏盒 '+(A/10000).toFixed(1)+' + 至尊盒 '+(B/1000).toFixed(1)+'）· 我买 '+M+' 个珍藏盒至少中 1 张 <b>'+(hit*100).toFixed(2)+'%</b>（$'+(M*19.99).toFixed(0)+'）';};
  ['lkA','lkB','lkM'].forEach(i=>document.getElementById(i).addEventListener('input',f)); f(); })();

// 拍板题
const Q = [
 ['卡面','1. 稀有度怎么对应工艺',['普通原样 / 稀有 Refractor / 传说 Prizm + 编号 + 首发钢印 / 特卡 Superfractor','把编号挪到稀有']],
 ['卡面','2. 签名放哪',['只上特卡（三种都印获奖人名字）','传说也印签名']],
 ['道具','3. 每个道具开几张',['一律 1 张（守 11-24「一箱只开 1 张」），分层靠概率和保底','高档盒开多张（照现实 Hobby / 高端盒），推翻 11-24 那条']],
 ['道具','4. 道具分几层、价格',['4 层：补给包 免费/回收 · 典藏礼盒 $4.99 · 珍藏盒 $19.99 · 至尊盒 $99.99','3 层：去掉至尊盒','珍藏盒 $9.99、至尊盒 $49.99（更便宜，集齐成本约降一半）']],
 ['道具','5. 回收分',['普 1 / 稀 4 / 传 15 / 特卡 100；补给包 10 分、典藏礼盒 40 分；最高只换到典藏礼盒','也开放换珍藏盒（回收分会间接摸到特卡，不推荐）']],
 ['道具','6. 抽奖特卡在哪判定',['只在珍藏盒 1/10,000、至尊盒 1/1,000（全区一期约 10 张）','所有道具都判定（免费也有极小概率）']],
 ['道具','7. 至尊盒保底',['必出传说；两张传说都有了 → 改出一张还没有的卡','只保底传说（可能重复）']],
 ['属性','8. 属性怎么分',['卡：普 4% / 稀 6% / 传 10%（单兵种）+ 里程：集齐普通 / 稀有 / 全套 全兵种 +1% / +1.5% / +4.4%，满套 ≈ 48,000','卡给 100%，里程只给称号']],
 ['属性','9. 特卡属性',['不额外加（纯外观 + 荣誉，点亮对应卡格）','额外 +2% 单兵种']],
 ['视差','10. 深度视差给谁',['稀有起都会动（每套 6 张深度图）','只有传说和特卡','不分稀有度，拿到就会动（12 张深度图）']],
 ['视差','11. 老纪念卡补不补深度图',['不补','补（45 组 ≈ 3 天美术）']],
 ['内容','12. 解锁内容按稀有度',['普通只有卡面；稀有 + 回忆 1；传说 + 回忆 1 + 动态卡面','都只有卡面']],
 ['特卡','13. 编号',['传说全球顺序号；特卡 TOP3 1 OF 1 · TOP20 名次/20 · 抽奖顺序号','全部用全球顺序号']],
 ['卡面','14. Cracked Ice 碎冰纹',['不用（和 v6 碎钻观感太近）','可以用']],
 ['特卡','15. 三种特卡华丽度',['TOP3 > TOP20 = 抽奖（抽奖换极光色相）','TOP3 > TOP20 > 抽奖','抽奖最华丽']],
 ['特卡','16. 排行按什么排',['集卡积分（每开 1 张按稀有度计分，重复也算）','收录张数（12 张封顶，满了比时间）']],
 ['特卡','17. 榜的范围',['跨服组','本服']],
 ['特卡','18. TOP3 叠拿 TOP20？',['不叠：1~3 名 TOP3，4~20 名 TOP20，每组每期 20 张','叠拿']],
 ['特卡','19. 抽奖特卡保底',['不设硬保底 + 开盒界面公示概率','设软保底']],
 ['特卡','20. 同一张抽奖特卡重复',['转 100 回收分','重复也保留，按顺序号收藏']],
 ['回收','21. 重复卡怎么回收',['拿到就自动转回收分（不进背包）；兑换做成总览 / 系列页里的弹窗，不单开一屏','先留在背包标「重复 ×N」，系列页一键回收']],
];
const box=document.getElementById('decBox');
box.innerHTML = Q.map((q,i)=>'<div class="dq"><div class="dq-t">'+q[1]+'</div><div class="dq-o">'+q[2].map((o,j)=>'<label class="opt"><input type="radio" name="q'+i+'" value="'+o+'"'+(j===0?' checked':'')+'>'+(j===0?'⭐ ':'')+o+'</label>').join('')+'</div></div>').join('');
function dec(){ document.getElementById('decOut').textContent='【球星卡 v7 纯广度版 拍板】\n'+Q.map((q,i)=>q[1]+'：'+document.querySelector('input[name="q'+i+'"]:checked').value).join('\n'); }
box.querySelectorAll('input').forEach(i=>i.addEventListener('change',dec)); dec();
document.getElementById('btnCopy').addEventListener('click',async()=>{
  const t=document.getElementById('decOut').textContent;
  try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();}
  const tip=document.getElementById('tip'); tip.classList.add('show'); setTimeout(()=>tip.classList.remove('show'),2200);
});
%%PXJS%%
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
