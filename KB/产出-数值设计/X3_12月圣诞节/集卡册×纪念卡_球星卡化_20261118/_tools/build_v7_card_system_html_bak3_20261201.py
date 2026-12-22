# -*- coding: utf-8 -*-
"""生成《X3 球星卡 · 卡片体系 v7》单文件 HTML（版式+卡面风格=v2，内容=只定卡片体系不谈获取）。
- 11-24 用户：「保留 v2 风格，v6 卡面太丑」⇒ 卡面=现役纪念卡真卡面(client MemorialCardUpgrade/*face1)+v2 轻折光/烫金编号/签名，不再用 v6 分层折光。
- 图片只嵌一次（JS 字典），每档只加一个可见元素（v2「单一质变」口径）。
- 数值锚点实查 C:\\x3-project\\gdconfig\\tsv\\MemorialCard__MemorialCardLevel.tsv（local/df-20261118 @58a3eb22553）。
用法：python -X utf8 build_v7_card_system_html.py
"""
import base64, io, os, re, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
V6_HTML = os.path.join(BASE, "球星卡_新系统体系_折光版_v6_单文件.html")
OUT_HTML = os.path.join(BASE, "球星卡_卡片体系_v7_单文件.html")
DESKTOP_HTML = r"C:\Users\linkang\Desktop\球星卡_卡片体系_v7.html"

FACE_DIR = r"C:\x3-project\client\Assets\Res\UI\Spirits\MemorialCardUpgrade"
# 系列示意用的 6 张现役纪念卡卡面（只是示意，圣诞系列角色未定）
FACES = [
    ("tiamat", r"Tiamat\img_memorial_card_111_face1.png", "提亚马特"),
    ("elina", r"Elina\elina_t2_face1.png", "艾琳娜"),
    ("crystal", r"Crystal\crystal_t2_face1.png", "克里斯塔尔"),
    ("celeste", r"Celeste\celeste_t2_face1.png", "星璃"),
    ("samira", r"Samira\samira_t2_face1.png", "萨米拉"),
    ("amina", r"Amina\img_memorial_card_101_face1.png", "阿米娜"),
]


def b64(path, max_w, q, trim=False):
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    if trim and im.mode == "RGBA" and im.getbbox():
        im = im.crop(im.getbbox())
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=q)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# ---------- 体系数据（全部「建议·待定」，锚点见 tsv） ----------
TIERS = [
    # key, 名, 英文, 工艺, 编, 签名, 解锁内容, 单卡属性%, 战力, 重复回收分, 角色
    ("t1", "T1 普卡", "BASE", "现役卡面原样", "无编", "—", "卡面", 2, 800, 10, "广度 · 点亮图鉴"),
    ("t2", "T2 折光", "REFRACTOR", "+ Refractor 细线折光 · 银边", "无编", "—", "—", 4, 1600, 30, "首个质变"),
    ("t3", "T3 棱镜编号", "PRIZM · NUMBERED", "折光升级为 Prizm 棱镜 · 金箔边 + 全球编号", "全球顺序号 No.0xx", "—", "+ 回忆 1 + 第二卡面", 7, 2800, 100, "中大R 主力"),
    ("t4", "T4 签名", "AUTO · 1ST", "+ 首发钢印 + 签名", "全球顺序号 No.0xx", "玩家签名", "+ 动态卡面", 10, 4000, 300, "超R 毕业"),
    ("t5", "T5 1/1 特卡", "SUPERFRACTOR 1/1", "Superfractor 金漩涡全卡 + 双层流光边框 + 金属铭牌 + 来源徽章 + 专属卡背/开卡演出", "TOP3 1/1 · TOP20 名次/20 · 抽奖顺序号", "玩家签名", "同 T4", 12, 4800, None, "3 种：榜 TOP3 / 榜 TOP20 / 抽奖"),
]


T5_VARIANTS = [
    ("top3", "T5 · TOP3 特卡", "1 OF 1 · 名次 #1~#3 各 1 张 · 金冠冕 + 金光最强"),
    ("top20", "T5 · TOP20 特卡", "名次/20（04~20）· 铂金铭牌 + 月桂荣誉徽"),
    ("lucky", "T5 · 抽奖特卡", "全球顺序号 · 不限量极难 · 极光外圈 + 幸运纹章"),
]


def tier_rows():
    out = []
    for k, n, en, craft, ed, sig, unlock, pct, power, rec, role in TIERS:
        rec_s = f"+{rec}" if rec is not None else "不会重复"
        out.append(
            f"<tr><td><span class='tier-dot {k}'></span><b>{n}</b><div class='dim'>{en}</div></td>"
            f"<td>{craft}</td><td>{ed}</td><td>{sig}</td><td>{unlock}</td>"
            f"<td class='num'><b>+{pct}%</b><div class='dim'>战力 {power:,}</div></td>"
            f"<td class='num'>{rec_s}</td><td>{role}</td></tr>")
    return "\n".join(out)


CHIP = {"t1": "", "t2": "", "t3": "No.017", "t4": "No.003", "t5": "1 OF 1"}
ADDS = {"t1": "现役卡面原样", "t2": "+ Refractor 细线折光", "t3": "折光 → Prizm 棱镜编号版", "t4": "+ 首发钢印 + 玩家签名", "t5": "→ Superfractor 1/1 全套"}


MARK = {"top3": "<i>♛</i>RANK<br>#1", "top20": "<i>❦</i>TOP<br>20", "lucky": "<i>✦</i>LUCKY"}
VCHIP = {"top3": "1 OF 1", "top20": "07 / 20", "lucky": "No.0042"}


def card(face, tier, name="", cls="", extra="", variant=""):
    """v2 风格卡：真卡面 + 轻折光 + 烫金编号/首发钢印/签名（逐档出现）。"""
    chip = VCHIP.get(variant) or CHIP.get(tier, '')
    vcls = f" v-{variant}" if variant else ""
    return f"""<div class="card-3d {cls} tier-{tier}{vcls}" data-tilt {extra}>
      <img class="art" data-face="{face}" alt="{name}">
      <div class="foil-layer"></div><div class="glare-layer"></div><div class="fx-ring"></div><div class="fx-inner"></div>
      <div class="ov">
        <div class="ov-top"><span class="serial-stamp">{chip}</span><span class="first-stamp">2026.12 · 1ST</span></div>
        <div class="sig-plate"><span class="sig-to">SIGNED FOR</span><span class="sig-name sig-s1">Captain Lin</span></div>
      </div>
      <div class="src-mark">{MARK.get(variant, '')}</div>
      <div class="lock-txt">未拥有</div>
    </div>"""


def wall_items():
    out = []
    for k, n, en, craft, edn, sig, unlock, pct, power, rec, role in TIERS:
        out.append(f"""<div class="wall-item{' active-tier' if k == 't4' else ''}">{card('tiamat', k, n, variant='top3' if k == 't5' else '')}
        <div class="wall-meta"><b><span>{n}</span><span>+{pct}%</span></b><span>{ADDS[k]}</span></div></div>""")
    return "".join(out)


def series_slots():
    out = []
    for i, (key, _, name) in enumerate(FACES):
        btns = "".join(f"<button class='tb' data-t='{t}'>{'无' if t == '0' else t.upper()}</button>" for t in ("0", "t1", "t2", "t3", "t4", "t5"))
        out.append(f"<div class='slot' data-i='{i}'>{card(key, 't1', name, 'sm')}<div class='slot-name'>{name}</div><div class='tbar'>{btns}</div></div>")
    return "".join(out)


PARALLAX_DEMO_URL = "https://demo.tap4fun.com/x3-card-depth-parallax_eaae434f/"
# 12-01 深度视差：真卡面 face1 + AI 深度图（make_depth_map.py 生成，MiDaS 初稿未人工修）
DEPTH_DIR = os.path.join(BASE, "效果图", "深度视差")
PX_FACE = r"Tiamat\img_memorial_card_111_face1.png"


def b64_png(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def main():
    import json
    faces = {k: b64(os.path.join(FACE_DIR, rel), 420, 82) for k, rel, _ in FACES}
    px = {
        "color": b64(os.path.join(FACE_DIR, PX_FACE), 510, 86),
        "depth": b64_png(os.path.join(DEPTH_DIR, "tiamat_face1_depth.png")),
        "mask": b64_png(os.path.join(DEPTH_DIR, "tiamat_face1_depth_framemask.png")),
    }
    face_btns = "".join(f"<button class='btn{' on' if k == 'tiamat' else ''}' data-face-btn='{k}'>{n}</button>" for k, _, n in FACES)
    html = TEMPLATE
    repl = {
        "%%FACES_JSON%%": json.dumps(faces),
        "%%TIER_ROWS%%": tier_rows(),
        "%%WALL%%": wall_items(),
        "%%SLOTS%%": series_slots(),
        "%%STUDIO_CARD%%": card("tiamat", "t4", "主舞台", "big", 'id="bigCard"', variant="top3"),
        "%%T5_TRIO%%": "".join(f"<div class='wall-item'>{card('tiamat', 't5', n, variant=v)}<div class='wall-meta'><b><span>{n}</span><span>+12%</span></b><span>{d}</span></div></div>" for v, n, d in T5_VARIANTS),
        "%%FACE_BTNS%%": face_btns,
        "%%PX_JSON%%": json.dumps(px),
        "%%PX_DEMO_URL%%": PARALLAX_DEMO_URL,
    }
    for k, v in repl.items():
        html = html.replace(k, v)
    assert "%%" not in html, re.findall(r"%%\w+%%", html)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    shutil.copyfile(OUT_HTML, DESKTOP_HTML)
    print("OK", OUT_HTML, os.path.getsize(OUT_HTML) // 1024, "KB")
    print("OK", DESKTOP_HTML)


TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 球星卡｜卡片体系 v7</title>
<style>
:root{--bg:#0f0c09;--bg2:#17120d;--card:#1d1610;--card2:#241b13;--line:#3e2f1f;--line-hi:#7a5c34;--gold:#f4c977;--gold2:#ffe5ad;
--text:#ece2d0;--muted:#b4a48d;--dim:#857662;--green:#5ad08b;--red:#f26d61;--blue:#6eb5ff;--purple:#c28bff;--panel:#1d1610;--panel2:#241b13}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1200px 600px at 80% -10%,rgba(212,150,58,.14),transparent 60%),radial-gradient(900px 500px at 10% 10%,rgba(160,92,40,.10),transparent 55%),var(--bg);
color:var(--text);font:15px/1.6 "Microsoft YaHei","PingFang SC",-apple-system,sans-serif;overflow-x:hidden}
code{background:rgba(244,201,119,.1);color:var(--gold2);padding:1px 5px;border-radius:4px;font-size:12.5px}
.topnav{position:sticky;top:0;z-index:60;background:rgba(15,12,9,.9);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.topnav-inner{max-width:1220px;margin:0 auto;padding:10px 18px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;color:var(--gold2);font-size:15px}
.pill{background:linear-gradient(135deg,#c68d38,#f4c977);color:#191208;font-size:11px;font-weight:800;padding:2px 8px;border-radius:99px}
.nav-links{display:flex;gap:6px;flex-wrap:wrap}
.nav-links a{font-size:13px;color:var(--muted);padding:5px 10px;border-radius:8px;border:1px solid transparent;text-decoration:none}
.nav-links a:hover{color:var(--gold2);background:var(--card2);border-color:var(--line)}
.nav-links a.cta{background:rgba(244,201,119,.14);color:var(--gold2);border-color:var(--line-hi);font-weight:600}
.wrap{max-width:1220px;margin:0 auto;padding:26px 18px 90px}
.hero{background:linear-gradient(145deg,#211810,#16100b);border:1px solid var(--line-hi);border-radius:16px;padding:24px 28px;box-shadow:0 20px 50px rgba(0,0,0,.45)}
.hero-tag{display:inline-flex;font-size:12px;color:var(--gold);background:rgba(244,201,119,.1);border:1px solid rgba(244,201,119,.3);border-radius:99px;padding:3px 12px;margin-bottom:10px}
.hero h1{margin:0 0 8px;font-size:26px;color:var(--gold2);line-height:1.3}
.lead{margin:0;font-size:14.5px;color:#dfd2be;max-width:980px}
.lead b{color:var(--gold2)}
.kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:18px}
@media(max-width:860px){.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:13px 15px}
.k-label{font-size:12px;color:var(--muted)}.k-val{font-size:23px;font-weight:800;color:var(--gold2);margin:3px 0 1px}
.k-sub{font-size:12px;color:var(--dim);line-height:1.45}
section{margin-top:38px;scroll-margin-top:68px}
.sec-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:8px;margin-bottom:16px}
.sec-head h2{margin:0;font-size:21px;color:var(--gold);display:flex;align-items:center;gap:10px}
.sec-num{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,#c68d38,#f4c977);color:#161008;font-size:13px;font-weight:800}
.sec-sub{font-size:13px;color:var(--muted)}
.tbl-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:10px 12px;border-bottom:1px solid rgba(255,255,255,.06);text-align:left;vertical-align:top}
th{background:#261d14;color:var(--gold);font-weight:700;white-space:nowrap}
tr:last-child td{border-bottom:none}td.num{text-align:right;white-space:nowrap}
.dim{color:var(--dim);font-size:11.5px}
.badge{display:inline-block;font-size:11.5px;font-weight:700;padding:2px 8px;border-radius:99px;white-space:nowrap}
.b-rec{background:rgba(90,208,139,.16);color:#7aeaa7;border:1px solid rgba(90,208,139,.4)}
.b-warn{background:rgba(242,109,97,.16);color:#ff988e;border:1px solid rgba(242,109,97,.4)}
.b-info{background:rgba(110,181,255,.16);color:#9bceff;border:1px solid rgba(110,181,255,.35)}
.b-gold{background:rgba(244,201,119,.16);color:var(--gold2);border:1px solid rgba(244,201,119,.4)}
.tier-dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:7px;vertical-align:middle}
.tier-dot.t1{background:#8aa9c8}.tier-dot.t2{background:linear-gradient(135deg,#ff4f8b,#ffd84a,#4fe0ff,#a46bff)}
.tier-dot.t3{background:linear-gradient(135deg,#ffa95c,#6effe0)}.tier-dot.t4{background:linear-gradient(135deg,#2a1d0c,#f2c36b)}
.tier-dot.t5{background:conic-gradient(#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff,#ff3c6e)}
.flow-box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;overflow-x:auto}
.carry{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
@media(max-width:760px){.carry{grid-template-columns:1fr}}
.carry>div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 15px;font-size:13px}
.carry h4{margin:0 0 6px;font-size:13.5px}
.carry ul{margin:0;padding-left:18px;color:#d8cbb6}.carry li{margin:2px 0}
.carry .keep h4{color:var(--green)}.carry .drop h4{color:#ff988e}

/* ===== v2 卡片（现役真卡面 + 轻折光 + 烫金编号/签名） ===== */
.card-3d{width:100%;aspect-ratio:680/1024;border-radius:14px;position:relative;transform-style:preserve-3d;transition:transform .12s ease-out,box-shadow .2s;
  box-shadow:0 18px 38px rgba(0,0,0,.6);cursor:grab;user-select:none;overflow:hidden;border:2px solid #725530;background:#1a130d}
.card-3d.big{width:270px}
.card-3d img.art{width:100%;height:100%;object-fit:cover;display:block}
.foil-layer{position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .25s;mix-blend-mode:color-dodge;
  background:repeating-linear-gradient(125deg,rgba(255,80,140,.25) 0%,rgba(255,210,80,.28) 14%,rgba(70,255,190,.25) 28%,rgba(80,180,255,.28) 42%,rgba(200,110,255,.25) 56%,rgba(255,80,140,.25) 70%),
  radial-gradient(circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.65),transparent 55%);
  background-size:220% 220%,100% 100%;background-position:var(--bgx,50%) var(--bgy,50%),center}
.glare-layer{position:absolute;inset:0;pointer-events:none;opacity:0;background:radial-gradient(circle at var(--mx,50%) var(--my,50%),rgba(255,250,235,.55),transparent 48%);mix-blend-mode:overlay}
.ov{position:absolute;inset:0;pointer-events:none;display:flex;flex-direction:column;justify-content:space-between;padding:10px}
.ov-top{display:flex;justify-content:space-between;align-items:center;gap:4px}
.serial-stamp{font-family:Consolas,"Courier New",monospace;font-weight:800;font-size:12px;color:#ffe8a6;background:linear-gradient(135deg,rgba(38,20,10,.9),rgba(90,46,16,.9));
  border:1px solid #f7c56a;padding:2px 7px;border-radius:6px;letter-spacing:1px;text-shadow:0 1px 4px rgba(0,0,0,.8);visibility:hidden}
.first-stamp{font-size:10px;font-weight:800;color:#191007;background:linear-gradient(135deg,#ffd778,#f29d38);padding:2px 6px;border-radius:5px;box-shadow:0 2px 8px rgba(242,157,56,.45);visibility:hidden}
.sig-plate{border-top:1px solid rgba(255,215,130,.35);padding:6px 6px 2px;display:flex;flex-direction:column;align-items:flex-end;visibility:hidden;
  background:linear-gradient(180deg,transparent,rgba(12,8,5,.8));border-radius:0 0 8px 8px}
.sig-to{font-size:9px;color:rgba(255,226,170,.75);letter-spacing:.8px}
.sig-name{color:#fff3cf;text-shadow:0 2px 10px rgba(255,195,80,.65),0 1px 2px #000;line-height:1.15;font-size:16px}
.big .sig-name{font-size:24px}.big .serial-stamp{font-size:13px}
.sig-s1{font-family:"Segoe Script","Brush Script MT","KaiTi",cursive;font-style:italic}
.sig-s2{font-family:Georgia,"Times New Roman",serif;font-weight:700;letter-spacing:2px}
.sig-s3{font-family:"Microsoft YaHei",sans-serif;font-weight:800;letter-spacing:1.5px;text-transform:uppercase}
.lock-txt{position:absolute;inset:0;display:none;place-items:center;color:#d8cbb6;font-size:13px;font-weight:700;background:rgba(10,8,6,.55)}
/* 逐档：每档只多一样东西（12-01 工艺拉开：T2 Refractor 细线折光 / T3 Prizm 棱镜编号版 / T5 Superfractor 1/1） */
@property --spin{syntax:'<angle>';inherits:true;initial-value:0deg}
@keyframes spin{to{--spin:360deg}}
@keyframes flow{to{background-position:0 0,140px 0,0 140px}}
@keyframes plateShine{0%,60%{background-position:-120% 0}100%{background-position:220% 0}}
.fx-ring,.fx-inner{position:absolute;pointer-events:none;display:none}
/* ---- T2 Refractor：细密彩虹斜线，只在随倾斜移动的亮带里显形；银色镀铬边 ---- */
.tier-t2{border:2px solid #d8dde4;box-shadow:0 18px 40px rgba(0,0,0,.6),0 0 16px rgba(220,230,245,.35)}
.tier-t2 .foil-layer{opacity:.6;mix-blend-mode:color-dodge;
  background:repeating-linear-gradient(112deg,rgba(255,70,140,.55) 0 1.5px,rgba(255,215,70,.55) 1.5px 3px,rgba(70,255,190,.55) 3px 4.5px,rgba(80,160,255,.55) 4.5px 6px,rgba(190,100,255,.55) 6px 7.5px,transparent 7.5px 9px);
  background-size:auto;
  -webkit-mask-image:linear-gradient(112deg,transparent calc(var(--mx,50%) - 22%),#000 calc(var(--mx,50%) - 4%),#000 calc(var(--mx,50%) + 4%),transparent calc(var(--mx,50%) + 22%));
          mask-image:linear-gradient(112deg,transparent calc(var(--mx,50%) - 22%),#000 calc(var(--mx,50%) - 4%),#000 calc(var(--mx,50%) + 4%),transparent calc(var(--mx,50%) + 22%))}
.tier-t2 .glare-layer{opacity:.55}
/* ---- T3/T4 Prizm 棱镜：三角棱镜格底纹 + 从光源放射的彩色光束，整体色相随倾斜旋转；烫金箔边 ---- */
.tier-t3,.tier-t4{border:3px solid transparent;
  background:linear-gradient(#1a130d,#1a130d) padding-box,linear-gradient(135deg,#7a5212,#ffe9a8 22%,#b07a22 40%,#fff6cf 55%,#9a6416 75%,#ffe1a0) border-box;
  box-shadow:0 18px 44px rgba(0,0,0,.6),0 0 22px rgba(255,200,100,.35)}
.tier-t3 .foil-layer,.tier-t4 .foil-layer{opacity:.72;mix-blend-mode:color-dodge;filter:hue-rotate(var(--rb,0deg)) saturate(1.3);
  background:
   linear-gradient(60deg,transparent 48.5%,rgba(255,255,255,.55) 50%,transparent 51.5%) 0 0/26px 45px,
   linear-gradient(-60deg,transparent 48.5%,rgba(255,255,255,.55) 50%,transparent 51.5%) 0 0/26px 45px,
   linear-gradient(0deg,transparent 47%,rgba(255,255,255,.4) 50%,transparent 53%) 0 0/26px 22.5px,
   repeating-conic-gradient(from 0deg at var(--mx,50%) var(--my,50%),rgba(255,60,120,.42) 0 3deg,rgba(255,210,60,.42) 3deg 6deg,rgba(60,255,190,.42) 6deg 9deg,rgba(70,160,255,.42) 9deg 12deg,rgba(190,90,255,.42) 12deg 15deg,rgba(0,0,0,0) 15deg 30deg);
  -webkit-mask-image:radial-gradient(circle at var(--mx,50%) var(--my,50%),#000 0,rgba(0,0,0,.6) 30%,rgba(0,0,0,.15) 70%);
          mask-image:radial-gradient(circle at var(--mx,50%) var(--my,50%),#000 0,rgba(0,0,0,.6) 30%,rgba(0,0,0,.15) 70%)}
.tier-t3 .glare-layer,.tier-t4 .glare-layer{opacity:.9}
.tier-t3 .serial-stamp,.tier-t4 .serial-stamp{visibility:visible}
.tier-t4 .first-stamp,.tier-t5 .first-stamp,.tier-t4 .sig-plate,.tier-t5 .sig-plate{visibility:visible}
/* ---- T5 Superfractor 1/1：全卡金色漩涡 + 全息、烫金内边 + 流光彩虹外圈（带粒子）、1 OF 1 金属铭牌 ---- */
.tier-t5{border:none;box-shadow:0 22px 60px rgba(0,0,0,.7),0 0 34px rgba(255,205,110,.55),0 0 70px rgba(150,120,255,.35)}
.tier-t5 .foil-layer{opacity:.5;mix-blend-mode:color-dodge;
  background:
   repeating-conic-gradient(from var(--rb,0deg) at 50% 56%,rgba(255,214,120,.46) 0 2deg,rgba(255,170,60,0) 2deg 6deg),
   repeating-radial-gradient(circle at 50% 56%,rgba(255,236,170,.18) 0 1.5px,transparent 1.5px 9px);
  -webkit-mask-image:radial-gradient(circle at var(--mx,50%) var(--my,50%),#000 0,rgba(0,0,0,.5) 40%,rgba(0,0,0,.2) 85%);
          mask-image:radial-gradient(circle at var(--mx,50%) var(--my,50%),#000 0,rgba(0,0,0,.5) 40%,rgba(0,0,0,.2) 85%)}
.tier-t5 .glare-layer{opacity:1;mix-blend-mode:color-dodge;
  background:radial-gradient(circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.55),transparent 30%),
   conic-gradient(from var(--rb,0deg) at var(--mx,50%) var(--my,50%),rgba(255,60,140,.2),rgba(255,220,70,.22),rgba(255,180,90,.16),rgba(70,150,255,.2),rgba(200,90,255,.2),rgba(255,60,140,.2))}
.tier-t5 .fx-ring{display:block;inset:0;padding:7px;border-radius:inherit;
  background:radial-gradient(circle,#fff 0 1.1px,rgba(255,255,255,0) 1.8px) 0 0/14px 14px,
   radial-gradient(circle,rgba(255,240,190,.95) 0 1.4px,rgba(255,240,190,0) 2.2px) 7px 0/22px 22px,
   conic-gradient(from var(--spin),#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff,#ff3c6e);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
          mask:linear-gradient(#000 0 0) content-box exclude,linear-gradient(#000 0 0);
  animation:spin 4s linear infinite,flow 3s linear infinite}
.tier-t5 .fx-inner{display:block;inset:7px;border-radius:9px;border:3px solid transparent;
  background:linear-gradient(135deg,#8a5a14,#fff2c2 25%,#c48a2c 45%,#fffbe2 60%,#a26a18) border-box;
  -webkit-mask:linear-gradient(#000 0 0) padding-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
          mask:linear-gradient(#000 0 0) padding-box exclude,linear-gradient(#000 0 0);
  box-shadow:0 0 10px rgba(255,215,130,.8)}
.tier-t5 .ov{padding:16px}
.tier-t5 .serial-stamp{visibility:visible;font-family:Georgia,"Times New Roman",serif;font-size:13px;letter-spacing:2px;color:#2b1a05;border:1px solid #fff6d6;
  padding:3px 10px;border-radius:4px;text-shadow:0 1px 0 rgba(255,255,255,.6);
  background:linear-gradient(100deg,#b8862e,#fff3c8 30%,#d9a646 45%,#fffbe8 50%,#c8922f 60%,#f6d78a) 0 0/100% 100%,#d9a646;
  box-shadow:0 2px 8px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.8),inset 0 -1px 0 rgba(90,50,0,.5);position:relative;overflow:hidden}
.tier-t5 .serial-stamp::after{content:"";position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%,rgba(255,255,255,.85) 50%,transparent 70%) 0 0/60% 100% no-repeat;animation:plateShine 3.2s ease-in-out infinite}
.big.tier-t5 .serial-stamp{font-size:15px}
/* T5 专属卡背示意 */
.t5back{width:150px;aspect-ratio:680/1024;border-radius:12px;position:relative;overflow:hidden;flex-shrink:0;
  background:radial-gradient(circle at 50% 45%,#3a2608,#120b04 70%);box-shadow:0 12px 30px rgba(0,0,0,.6),0 0 22px rgba(255,205,110,.4)}
.t5back::before{content:"";position:absolute;inset:0;padding:6px;border-radius:inherit;background:conic-gradient(from var(--spin),#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff,#ff3c6e);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask:linear-gradient(#000 0 0) content-box exclude,linear-gradient(#000 0 0);animation:spin 4s linear infinite}
.t5back::after{content:"";position:absolute;inset:22%;border-radius:50%;background:repeating-conic-gradient(rgba(255,214,120,.7) 0 4deg,transparent 4deg 9deg);
  -webkit-mask:radial-gradient(circle,transparent 38%,#000 40%,#000 64%,transparent 66%);mask:radial-gradient(circle,transparent 38%,#000 40%,#000 64%,transparent 66%);animation:spin 9s linear infinite}
.t5back b{position:absolute;inset:0;display:grid;place-items:center;font:700 22px Georgia,serif;color:#ffe6a6;letter-spacing:2px;text-shadow:0 0 12px rgba(255,200,90,.9)}
.src-mark{display:none;position:absolute;left:14px;bottom:14px;width:50px;height:50px;border-radius:50%;place-items:center;text-align:center;
  font:800 9px/1.05 Georgia,serif;letter-spacing:.5px;z-index:3;pointer-events:none}
.big .src-mark{width:64px;height:64px;font-size:11px;left:20px;bottom:20px}
.tier-t5.v-top3 .src-mark,.tier-t5.v-top20 .src-mark,.tier-t5.v-lucky .src-mark{display:grid}
.v-top3 .src-mark{color:#3a2003;background:radial-gradient(circle at 35% 30%,#fffbe6,#f6d27a 45%,#b47a1e 80%);box-shadow:0 0 0 2px #fff3c4,0 0 16px rgba(255,210,110,.95),0 3px 8px rgba(0,0,0,.6)}
.v-top3 .src-mark i{display:block;font-style:normal;font-size:20px;line-height:1}
.big .v-top3 .src-mark i,.big.v-top3 .src-mark i{font-size:26px}
.v-top20 .src-mark{color:#1d2633;background:radial-gradient(circle at 35% 30%,#ffffff,#d6dde8 45%,#7d8a9c 85%);box-shadow:0 0 0 2px #eef3fa,0 0 12px rgba(200,220,255,.8),0 3px 8px rgba(0,0,0,.6)}
.v-top20 .src-mark i{display:block;font-style:normal;font-size:15px;line-height:1;color:#3d6b3a}
.v-lucky .src-mark{color:#fff;background:radial-gradient(circle at 35% 30%,#d9fff0,#38c99a 40%,#5b2fa8 90%);box-shadow:0 0 0 2px #c9ffe9,0 0 16px rgba(120,255,210,.9),0 3px 8px rgba(0,0,0,.6);text-shadow:0 1px 2px rgba(0,0,0,.6)}
.v-lucky .src-mark i{display:block;font-style:normal;font-size:19px;line-height:1}
/* TOP20 = 铂金铭牌；抽奖 = 极光外圈 + 翡翠铭牌 */
.tier-t5.v-top20 .serial-stamp{background:linear-gradient(100deg,#8b96a6,#ffffff 30%,#aeb9c8 45%,#ffffff 50%,#9aa6b6 60%,#e6ebf2);color:#1b2330}
.tier-t5.v-lucky .serial-stamp{background:linear-gradient(100deg,#1f8f6c,#c9ffe9 30%,#38c99a 45%,#eafff6 50%,#3aa985 60%,#9fe9cf);color:#082a1f}
.tier-t5.v-lucky .fx-ring{background:radial-gradient(circle,#fff 0 1.1px,rgba(255,255,255,0) 1.8px) 0 0/14px 14px,
   radial-gradient(circle,rgba(200,255,235,.95) 0 1.4px,rgba(200,255,235,0) 2.2px) 7px 0/22px 22px,
   conic-gradient(from var(--spin),#2bffb4,#2bd7ff,#7a5cff,#ff5cd6,#2bffb4)}
.tier-t5.v-lucky{box-shadow:0 22px 60px rgba(0,0,0,.7),0 0 34px rgba(80,255,200,.45),0 0 70px rgba(140,90,255,.4)}
.tier-t5.v-top3{box-shadow:0 22px 60px rgba(0,0,0,.7),0 0 40px rgba(255,205,110,.75),0 0 90px rgba(255,170,60,.45)}
.t5trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;max-width:820px;margin:0 auto 14px}
@media(max-width:620px){.t5trio{grid-template-columns:1fr}}
.calc{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:13px;color:var(--muted)}
.calc input{width:110px}
.craft{display:grid;grid-template-columns:1fr auto;gap:16px;align-items:center;margin-top:14px}
@media(max-width:860px){.craft{grid-template-columns:1fr}}
.slot.off .card-3d{filter:grayscale(1) brightness(.5)}.slot.off .lock-txt{display:grid}
.slot.off .foil-layer,.slot.off .glare-layer,.slot.off .ov{display:none}
.slot-name{font-size:12px;color:var(--gold2);text-align:center;font-weight:700}

/* 主舞台 */
.studio{display:grid;grid-template-columns:330px 1fr;gap:22px;background:var(--card);border:1px solid var(--line-hi);border-radius:16px;padding:20px;align-items:center;margin-bottom:16px}
@media(max-width:860px){.studio{grid-template-columns:1fr}}
.stage{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:440px;perspective:1000px;
  background:radial-gradient(circle at 50% 45%,rgba(244,201,119,.12),rgba(10,8,6,.8) 70%);border-radius:14px;border:1px solid var(--line);padding:18px}
.ctrl{display:flex;flex-direction:column;gap:12px}
.ctrl-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ctrl-label{width:76px;font-size:13px;color:var(--muted);flex-shrink:0}
.inp{background:#120e0a;color:var(--gold2);border:1px solid var(--line-hi);border-radius:8px;padding:6px 10px;font-size:13px;width:170px}
.spec{background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:13px;color:#d8cbb6}
.spec b{color:var(--gold2)}

/* 5 档墙 */
.wall5{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;margin-bottom:16px}
@media(max-width:1060px){.wall5{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:620px){.wall5{grid-template-columns:repeat(2,minmax(0,1fr))}}
.wall-item{background:var(--card);border:1px solid var(--line);border-radius:15px;padding:10px;display:flex;flex-direction:column;gap:9px;perspective:900px}
.wall-item.active-tier{border-color:var(--gold);box-shadow:0 0 22px rgba(245,202,120,.16)}
.wall-meta{display:flex;flex-direction:column;gap:2px;padding:0 2px}
.wall-meta b{font-size:13.5px;color:var(--gold2);display:flex;justify-content:space-between}
.wall-meta span{font-size:11.5px;color:var(--muted)}

/* 系列沙盘 */
.sandbox{display:grid;grid-template-columns:1fr 330px;gap:18px}
@media(max-width:960px){.sandbox{grid-template-columns:1fr}}
.slots{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}
@media(max-width:820px){.slots{grid-template-columns:repeat(3,minmax(0,1fr))}}
.slot{display:flex;flex-direction:column;gap:6px;perspective:800px}
.tbar{display:flex;gap:2px;flex-wrap:wrap}
.tb{flex:1;min-width:0;border:1px solid var(--line);background:var(--bg2);color:var(--muted);font-size:10.5px;padding:3px 0;border-radius:5px;cursor:pointer}
.tb.on{background:linear-gradient(135deg,#c98c35,#f5cc7b);color:#160f05;border-color:#ffe3a3;font-weight:800}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.btn{border:1px solid var(--line-hi);background:var(--card2);color:var(--text);border-radius:9px;padding:6px 12px;font-size:13px;font-weight:700;cursor:pointer}
.btn:hover{color:var(--gold2)}.btn.on{background:linear-gradient(135deg,#c98c35,#f5cc7b);color:#160f05}
.panel{background:var(--card);border:1px solid var(--line-hi);border-radius:14px;padding:14px 16px;display:flex;flex-direction:column;gap:10px}
.pv{display:flex;justify-content:space-between;align-items:baseline;font-size:13px;color:var(--muted)}
.pv b{font-size:19px;color:var(--gold2)}
.bar{height:10px;border-radius:99px;background:#2a2016;overflow:hidden}
.bar i{display:block;height:100%;background:linear-gradient(90deg,#c98c35,#ffe5ad);transition:width .25s}
.bar.ref i{background:#6d5a44}
.note{font-size:12px;color:var(--dim);line-height:1.5}
.rule{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
@media(max-width:760px){.rule{grid-template-columns:repeat(2,minmax(0,1fr))}}
.rule div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:9px 11px;font-size:12.5px;color:var(--muted)}
.rule div b{display:block;color:var(--gold2);font-size:14px}
.rule div.lit{border-color:var(--green);background:rgba(90,208,139,.08)}

/* 规则四宫格 */
.g4{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
@media(max-width:760px){.g4{grid-template-columns:1fr}}
.rc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.rc h3{margin:0 0 8px;font-size:16px;color:var(--gold2);display:flex;justify-content:space-between;gap:8px;align-items:center}
.rc .big{font-size:14px;color:var(--text);margin-bottom:8px}
.rc .big b{color:var(--gold)}
.rc ul{margin:0;padding-left:18px;font-size:13px;color:#d8cbb6}.rc li{margin:3px 0}

/* 拍板 */
.dec{background:var(--card);border:1px solid var(--line-hi);border-radius:15px;padding:14px 18px}
.dq{padding:10px 0;border-bottom:1px dashed rgba(255,255,255,.08);display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.dq:last-of-type{border-bottom:none}
.dq-t{font-weight:800;color:var(--gold2);font-size:14px;min-width:170px}
.dq-o{display:flex;gap:8px;flex-wrap:wrap;flex:1}
.opt{flex:1;min-width:220px;background:var(--bg2);border:1px solid var(--line);border-radius:9px;padding:8px 11px;cursor:pointer;display:flex;gap:7px;align-items:flex-start;font-size:12.5px}
.opt:has(input:checked){background:rgba(90,208,139,.13);border-color:var(--green);color:#eafff2;font-weight:700}
.opt input{accent-color:var(--green);margin-top:3px}
.out{margin-top:12px;background:#0d0a07;border:1px solid var(--line-hi);border-radius:9px;padding:10px 12px;font-size:12.5px;color:var(--gold2);font-family:Consolas,"Microsoft YaHei",monospace;white-space:pre-wrap}
.act{margin-top:10px;display:flex;gap:12px;align-items:center}
.tip{font-size:12.5px;color:var(--green);opacity:0;transition:.25s}.tip.show{opacity:1}
/* ===== ⑤ 深度视差 ===== */
.px-studio{grid-template-columns:360px 1fr}
@media(max-width:860px){.px-studio{grid-template-columns:1fr}}
.px-stage{touch-action:none;cursor:crosshair}
.px-card{width:290px;max-width:100%;aspect-ratio:680/1024;position:relative;border-radius:10px;overflow:hidden;
  box-shadow:0 22px 40px rgba(0,0,0,.65);transform:rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));will-change:transform;background:#120d09}
.px-card canvas,.px-card img{position:absolute;inset:0;width:100%;height:100%;display:block}
.px-studio + .g4{margin-top:4px}
</style>
</head>
<body>
<nav class="topnav"><div class="topnav-inner">
  <div class="brand"><span class="pill">v7 卡片体系</span><span>X3 圣诞｜球星卡 · 先定卡片体系（不谈获取）</span></div>
  <div class="nav-links">
    <a href="#s1">① 体系一张图</a><a href="#s2">② 5 档卡</a><a href="#s3">③ 系列 & 属性</a>
    <a href="#s4">④ 编 · 签名 · 重复卡</a><a href="#st5">T5 特卡 <span class="pill">新</span></a><a href="#spx">⑤ 深度视差 <span class="pill">新</span></a><a href="#s5">⑥ 落地底座</a><a href="#s6" class="cta">⑦ 一键拍板</a>
  </div>
</div></nav>

<div class="wrap">
<header class="hero">
  <div class="hero-tag">2026-11-24 · 接 v2（版式 + 卡面风格）· 单文件 · 只读查证零改动 ｜ 12-01 加 ⑤ 深度视差（卡面会动的立体感）</div>
  <h1>球星卡卡片体系 v7：一期 6 张角色卡 × 5 档，用档位代替等级</h1>
  <p class="lead">按你 11-23/24 的定调：<b>去掉 LV1~7 喂张数</b>，拿到哪档就是哪档；<b>编</b>做进去，但<b>不设 /10 /50 印量</b>（保 11-18 口径）；获取 / 保底先不谈，留接口；T5 特卡的来源（TOP3 / TOP20 / 抽奖）12-01 用户已定。数值全部 <span class="badge b-gold">建议·待定</span>，锚点是现役纪念卡真表。</p>
  <div class="kpi-grid">
    <div class="kpi"><div class="k-label">一期卡池</div><div class="k-val">6 张角色卡</div><div class="k-sub">圣诞女英雄 / 海妖；1 期 = 1 个系列</div></div>
    <div class="kpi"><div class="k-label">档位</div><div class="k-val">T1 → T5</div><div class="k-sub">同角色只留最高档；T5 特卡 3 种：TOP3 / TOP20 / 抽奖</div></div>
    <div class="kpi"><div class="k-label">整套满 T4 战力</div><div class="k-val">≈ 36,000</div><div class="k-sub">现役顶配纪念卡 LV6 = 24,000（1033 钓鱼大师，+60% 猎人攻击）→ 1.5 张</div></div>
    <div class="kpi"><div class="k-label">技术底座</div><div class="k-val" style="color:var(--green)">复用纪念卡</div><div class="k-sub">档位 = 现有 <code>level</code> 字段；零 proto · 服务端部署 + DLC</div></div>
  </div>
</header>

<section id="s1">
  <div class="sec-head"><h2><span class="sec-num">1</span>体系一张图</h2><span class="sec-sub">实线 = 本次定的体系；虚线 = 获取阶段再定，只留接口</span></div>
  <div class="flow-box">
  <svg viewBox="0 0 1160 250" width="100%" style="min-width:880px;display:block" font-family="Microsoft YaHei">
    <defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1L10 5L0 9z" fill="#d9a85a"/></marker>
    <marker id="ad" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1L10 5L0 9z" fill="#857662"/></marker></defs>
    <g font-size="13">
    <rect x="10" y="20" width="170" height="84" rx="12" fill="#2a1e12" stroke="#857662" stroke-dasharray="5 4"/>
    <text x="95" y="52" text-anchor="middle" fill="#b4a48d" font-weight="700">获取（下一步）</text>
    <text x="95" y="74" text-anchor="middle" fill="#857662" font-size="12">抽卡包 · 整盒</text><text x="95" y="92" text-anchor="middle" fill="#857662" font-size="12">保底高档随机包</text>
    <line x1="182" y1="62" x2="238" y2="62" stroke="#857662" stroke-dasharray="5 4" marker-end="url(#ad)"/>

    <rect x="240" y="14" width="250" height="96" rx="12" fill="#362614" stroke="#7a5c34"/>
    <text x="365" y="42" text-anchor="middle" fill="#ffe5ad" font-weight="800" font-size="15">拿到 1 张「角色 × 档位」卡</text>
    <text x="365" y="66" text-anchor="middle" fill="#ece2d0" font-size="12.5">比已有档高 → 直接升到该档</text>
    <text x="365" y="86" text-anchor="middle" fill="#ece2d0" font-size="12.5">同档或更低 → 转「回收分」</text>

    <line x1="492" y1="44" x2="560" y2="44" stroke="#d9a85a" stroke-width="1.6" marker-end="url(#a)"/>
    <line x1="492" y1="88" x2="560" y2="150" stroke="#d9a85a" stroke-width="1.6" marker-end="url(#a)"/>

    <rect x="562" y="14" width="250" height="62" rx="12" fill="#22170d" stroke="#f4c977"/>
    <text x="687" y="40" text-anchor="middle" fill="#ffe5ad" font-weight="800">单卡：T1→T5 永久属性</text>
    <text x="687" y="62" text-anchor="middle" fill="#b4a48d" font-size="12">+ 工艺 / 内容 / 编 / 签名逐档解锁</text>
    <line x1="814" y1="44" x2="880" y2="44" stroke="#d9a85a" stroke-width="1.6" marker-end="url(#a)"/>

    <rect x="882" y="14" width="266" height="62" rx="12" fill="#22170d" stroke="#f4c977"/>
    <text x="1015" y="40" text-anchor="middle" fill="#ffe5ad" font-weight="800">系列：6 张最低档 = 系列档</text>
    <text x="1015" y="62" text-anchor="middle" fill="#b4a48d" font-size="12">齐 T2 / T3 / T4 各给一次全兵种加成</text>

    <rect x="562" y="122" width="250" height="62" rx="12" fill="#1c2a20" stroke="#5ad08b"/>
    <text x="687" y="148" text-anchor="middle" fill="#8af0b4" font-weight="800">回收分（重复卡唯一去处）</text>
    <text x="687" y="170" text-anchor="middle" fill="#b4a48d" font-size="12">T1 10 · T2 30 · T3 100 · T4 300</text>
    <line x1="562" y1="168" x2="182" y2="96" stroke="#857662" stroke-dasharray="5 4" marker-end="url(#ad)"/>
    <text x="300" y="150" fill="#857662" font-size="12">攒满兑保底包（获取阶段定阈值）</text>

    <rect x="882" y="122" width="266" height="62" rx="12" fill="#2b1420" stroke="#c28bff" stroke-dasharray="5 4"/>
    <text x="1015" y="148" text-anchor="middle" fill="#e0c2ff" font-weight="800">T5 特卡 · 3 种（🔒 12-01）</text>
    <text x="1015" y="170" text-anchor="middle" fill="#b4a48d" font-size="12">榜 TOP3 · 榜 TOP20 · 极低概率抽奖</text>
    <line x1="1015" y1="122" x2="1015" y2="80" stroke="#c28bff" stroke-dasharray="5 4" marker-end="url(#ad)"/>

    <text x="240" y="232" fill="#b4a48d" font-size="12.5">老纪念卡（45 组，LV1~6 喂张数）原样不动；新卡放纪念卡里的新页签「典藏卡」，同一个入口。</text>
    </g>
  </svg>
  </div>
  <div class="carry">
    <div class="keep"><h4>✔ 从 v2 / v6 带过来的</h4><ul>
      <li>v2：卡面风格整套保留 —— 现役卡面不重画 + 轻折光 + 烫金编号 + 玩家签名 + 首发钢印 <code>2026.12·1ST</code></li>
      <li>v2：真全球号（共享 Redis）· 零 proto 走 BSON · 签名锁定获得时的名字</li>
      <li>v5/v6：分 5 档 · 最高档覆盖 · 系列木桶（只取体系，<b>不取 v6 的卡面效果</b>）</li></ul></div>
    <div class="drop"><h4>✘ 这版拿掉的</h4><ul>
      <li>v2 的 LV1~7 喂张数升级（你 11-23 已改为分档）</li><li>v6 的分层折光 / 碎钻 / 黑金蚀刻卡面</li>
      <li>v6 的 /99 · /50 · /10 印量 → 改「全球顺序号」，不绝版、不和 11-18「不做多少编」冲突</li>
      <li>v5/v6 的核心卡槽 + 收藏家等级 → 新模块偏重，放到后续版本再议（见 ⑦ 第 4 题）</li></ul></div>
  </div>
</section>

<section id="s2">
  <div class="sec-head"><h2><span class="sec-num">2</span>5 档卡：每升一档只多一样东西</h2><span class="sec-sub">12-01 拉开工艺：T2 Refractor → T3 Prizm 棱镜编号版 → T5 Superfractor 1/1（底图仍是现役 face1）</span></div>
  <div class="studio">
    <div class="stage">%%STUDIO_CARD%%<div class="note" style="text-align:center;margin-top:12px">👆 鼠标在卡面上滑 = 手机倾斜看折光（示意，正式 Shader 由 TA 做）</div></div>
    <div class="ctrl">
      <div style="font-size:16px;font-weight:700;color:var(--gold2)">同一张卡，每升一档只多一样东西</div>
      <div class="ctrl-row"><span class="ctrl-label">档位</span>
        <button class="btn" data-st="t1">T1 普卡</button><button class="btn" data-st="t2">T2 Refractor</button><button class="btn" data-st="t3">T3 Prizm 编号</button>
        <button class="btn on" data-st="t4">T4 签名</button><button class="btn" data-st="t5">T5 1/1</button></div>
      <div class="ctrl-row"><span class="ctrl-label">卡面</span>%%FACE_BTNS%%</div>
      <div class="ctrl-row"><span class="ctrl-label">签名</span><input id="inpSig" class="inp" value="Captain Lin" maxlength="18">
        <button class="btn on" data-sig="sig-s1">花体</button><button class="btn" data-sig="sig-s2">衬线</button><button class="btn" data-sig="sig-s3">铭文</button></div>
      <div class="spec" id="spec"></div>
      <div class="note">卡面 = 现役纪念卡原图（client <code>MemorialCardUpgrade/*_face1</code>），不重画；圣诞系列角色未定，这里借现有卡示意。</div>
    </div>
  </div>
  <div class="wall5">%%WALL%%</div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>12-01 工艺拉开</th><th>参照真实球星卡</th><th>底纹</th><th>色相</th><th>反光方式</th><th>边框</th><th>卡面铁律</th></tr></thead>
    <tbody>
      <tr><td><b>T2 Refractor</b></td><td>Topps Chrome Refractor</td><td>细密彩虹斜线</td><td>固定七彩，偏冷</td><td>一条亮带随倾斜扫过，只有亮带里看得到线</td><td>银色镀铬</td><td><span class="badge b-rec">不冲突</span> 覆在真卡面上的光效层</td></tr>
      <tr><td><b>T3 Prizm</b>（+ 编号）</td><td>Panini Prizm</td><td>三角棱镜格</td><td>随倾斜整卡转色</td><td>从光源点放射的彩色光束，格子逐个亮灭</td><td>烫金箔</td><td><span class="badge b-rec">不冲突</span> 覆层；不用 Cracked Ice（见下）</td></tr>
      <tr><td><b>T4</b></td><td>On-card Auto</td><td colspan="4">沿用 T3 棱镜，只多首发钢印 + 签名</td><td><span class="badge b-rec">不冲突</span></td></tr>
      <tr><td><b>T5 Superfractor 1/1</b></td><td>Topps Superfractor 1/1</td><td>全卡金色漩涡 + 同心光环</td><td>金色为主，叠一层随光源转的全息彩虹</td><td>整卡跟着光源走，最亮处接近白金</td><td>烫金内边 + 流光彩虹外圈，粒子沿边跑</td><td><span class="badge b-rec">不冲突</span> 覆层 + 边框；人物不抠</td></tr>
    </tbody></table></div>
  <div class="craft">
    <div class="spec">
      <b>每档只多一样东西，怎么算：</b>T3 的「一样」= 「<b>棱镜编号版</b>」。真实球星卡里，编号就是印在更高级平行版上的（Prizm /99 那种），所以材质升级和编号一起出现算一样东西。<span class="badge b-gold">建议</span> 备选：把编号挪到 T4，和签名一起（T3 只换材质），见 ⑦ 第 10 题。<br><br>
      <b>T5 一眼贵好几档，靠 6 样一起出现：</b>① 全卡金色漩涡（Superfractor）② 全息彩虹跟随光源 ③ 烫金内边 + 流光彩虹外圈 ④ 外圈粒子流光 ⑤ 1 OF 1 金属铭牌（定时划过高光）⑥ 专属卡背 + 开卡演出（右图）。另外：深度视差在 T5 固定开到最强档（4%、机型允许就用 24 步）。T5 只从排行榜 / 极低概率抽奖来，所以把它算成「一样东西：特卡全套」。<br><br>
      <b>开卡演出（建议）：</b>卡背朝上落下 → 外圈流光转一圈 → 翻面（复用 <code>UIHeartDiary</code> 飞入的 DOTween）→ 1 OF 1 铭牌砸下 → 视差自动轻晃 2 秒。<br><br>
      <b style="color:#ff988e">⚠ 和铁律擦边的，没用、等你定：</b>Cracked Ice 碎冰纹看起来和 v6 被否的「碎钻」很接近，这次没用；如果要用，见 ⑦ 第 11 题。另外，T5 的金色漩涡会给人物整体染一层金色，透明度压在 50%，人物仍能看清；不抠人物、不分层。
    </div>
    <div style="display:flex;flex-direction:column;align-items:center;gap:6px"><div class="t5back"><b>1 / 1</b></div><div class="note">T5 专属卡背（示意）</div></div>
  </div>
  <div class="tbl-wrap" style="margin-top:14px"><table>
    <thead><tr><th>档位</th><th>工艺</th><th>编</th><th>签名</th><th>逐档解锁内容</th><th style="text-align:right">单卡属性<br><span class="dim">单兵种攻/防</span></th><th style="text-align:right">重复回收分</th><th>定位</th></tr></thead>
    <tbody>%%TIER_ROWS%%</tbody>
  </table></div>
  <p class="note">属性口径照现役纪念卡：单兵种攻击 1% ≈ 400 战力（1033 钓鱼大师 LV6 = 6000 / 24000）。解锁内容直接用纪念卡现成的内容类型（回忆 / 第二卡面 / 动态卡面），不新增内容种类；每张卡要做 1 段回忆 + 1 张第二卡面 + 1 段动态，比现役纪念卡（2 回忆 + 2 动态）轻。</p>
</section>

<section id="s3">
  <div class="sec-head"><h2><span class="sec-num">3</span>系列 & 属性：点一点，看整套给多少</h2><span class="sec-sub">每张卡下面点档位；灰色 = 没拿到</span></div>
  <div class="sandbox">
    <div>
      <div class="presets">
        <button class="btn" data-preset="f2p">小R：3 张 T1</button>
        <button class="btn" data-preset="mid">中R：全 T2 + 2 张 T3</button>
        <button class="btn" data-preset="whale">超R：全 T4</button>
        <button class="btn" data-preset="top">榜一：全 T4 + 1 张 T5</button>
      </div>
      <div class="slots">%%SLOTS%%</div>
      <div class="rule" id="ruleBox">
        <div data-r="t1"><b>齐 6 张</b>点亮系列 · 无加成</div>
        <div data-r="t2"><b>全 ≥T2</b>全兵种攻击 +1%</div>
        <div data-r="t3"><b>全 ≥T3</b>全兵种攻击 +1%（累计 2%）</div>
        <div data-r="t4"><b>全 ≥T4</b>全兵种攻击 +2%（累计 4%）</div>
      </div>
      <p class="note">系列档 = 6 张里最低那张的档位（木桶）：差一张 T3 就卡住整套，补短板的动力最强。全兵种攻击 1% ≈ 3,000 战力（现役「所有水手攻击」600 = 18,000 战力）。</p>
    </div>
    <div class="panel">
      <div class="pv"><span>6 张单卡属性合计</span><b id="oSingle">0%</b></div>
      <div class="pv"><span>系列档 / 全兵种加成</span><b id="oSeries">— / 0%</b></div>
      <div class="pv"><span>总战力</span><b id="oPower">0</b></div>
      <div><div class="bar"><i id="barMe" style="width:0"></i></div><div class="note" style="margin-top:4px">本系列</div></div>
      <div><div class="bar ref"><i style="width:44%"></i></div><div class="note" style="margin-top:4px">现役 1 张顶配纪念卡 LV6 = 24,000</div></div>
      <div class="note" id="oCmp">—</div>
      <div class="note" style="border-top:1px dashed rgba(255,255,255,.08);padding-top:8px">防膨胀：整套满 T4 ≈ 1.5 张顶配纪念卡。每期新系列都是独立加成、老系列不贬值；若一年后嫌高，再上「核心卡槽」收口（⑦ 第 4 题）。</div>
    </div>
  </div>
</section>

<section id="s4">
  <div class="sec-head"><h2><span class="sec-num">4</span>编 · 签名 · 重复卡 · 特卡</h2><span class="sec-sub">四条规则，每条一句话</span></div>
  <div class="g4">
    <div class="rc"><h3>编：全球顺序号 <span class="badge b-rec">推荐</span></h3>
      <div class="big">T3 / T4 每出一张，按<b>该角色该档</b>的全服顺序印 <code>No.017</code>；T5 印 <code>1 / 1</code>。</div>
      <ul><li>不设印量上限 → 不会「抽光了」，后来的人也能拿到</li><li>No.001 = 全服第一个拿到的人，名录前 10 可查</li><li>编只给荣誉，不加属性（加属性 = 先付钱的人永远更强）</li></ul></div>
    <div class="rc"><h3>签名 & 首发钢印</h3>
      <div class="big">T4 / T5 印玩家名字；名字<b>锁定在拿到那一刻</b>，改名不变。</div>
      <ul><li>3 套签名字体可选（花体 / 衬线 / 烫金）</li><li>第一期系列卡全部带 <code>2026.12 · 1ST</code> 钢印，以后各期只印期号</li></ul></div>
    <div class="rc"><h3>同角色多档 & 重复卡</h3>
      <div class="big">一个角色只占 1 格，<b>只算最高档</b>；同档或更低档的卡全部转回收分。</div>
      <ul><li>回收分：T1 10 · T2 30 · T3 100 · T4 300</li><li>回收分只记账，兑什么（保底高档随机包）在获取阶段定</li><li>T4 → 再抽到 T4 也转分，不会「白抽」</li></ul></div>
    <div class="rc"><h3>T5 特卡：3 种来源 <span class="badge b-gold">🔒 12-01 用户定</span></h3>
      <div class="big"><b>榜 TOP3</b> · <b>榜 TOP20</b> · <b>抽奖特卡</b>（不限量、极难）。三种属性相同，只差外观和编号。</div>
      <ul><li>原来的「只发跨服榜前三、每期 3 张」作废</li><li>细则（排什么、发几张、概率、重复）见下面「T5 特卡细则」，拍板在 ⑦ 第 12~20 题</li></ul></div>
  </div>
</section>

<section id="st5">
  <div class="sec-head"><h2><span class="sec-num">4+</span>T5 特卡细则：TOP3 / TOP20 / 抽奖</h2><span class="sec-sub">🔒 用户 12-01：「排行特卡拆两个，一个TOP20 一个TOP3，然后有一个抽奖特卡，不限量但是极难获取」</span></div>
  <div class="t5trio">%%T5_TRIO%%</div>
  <div class="g4">
    <div class="rc"><h3>外观：同一个华丽基底 + 来源标记 <span class="badge b-rec">推荐</span></h3>
      <div class="big">华丽度 <b>TOP3 &gt; TOP20 = 抽奖</b>，但抽奖换一套<b>极光色相</b>，最「特别」。</div>
      <ul><li><b>TOP3</b>：金冠冕徽章 + 金光最强 + 1 OF 1 金铭牌 —— 榜首是付费和竞争的顶点，必须一眼最贵</li>
        <li><b>TOP20</b>：月桂荣誉徽 + 铂金铭牌 —— 同一个基底，金属换成铂金，降半档</li>
        <li><b>抽奖</b>：幸运纹章 + 极光外圈 + 翡翠铭牌 —— 不限量，比 TOP3 华丽就会冲淡榜首荣誉；但「极难」本身值得炫，所以色相独一份</li></ul></div>
    <div class="rc"><h3>编号</h3>
      <ul><li><b>TOP3</b>：<code>1 OF 1</code> + 名次徽 #1 / #2 / #3（每期每个名次只有 1 张）</li>
        <li><b>TOP20</b>：<code>名次 / 20</code>，例如 <code>07 / 20</code>（名次就是编号）</li>
        <li><b>抽奖</b>：全球顺序号 <code>No.0042</code>（不限量，和 T3/T4 编号同一套发号）</li></ul></div>
    <div class="rc"><h3>排行榜 <span class="badge b-rec">推荐</span></h3>
      <ul><li><b>排什么</b>：本期「集卡积分」= 每开 1 张卡按档计分，重复卡也算（T1 1 · T2 3 · T3 10 · T4 30）。积分没有上限，不会一堆人同分；按卡档总分排的话，大家都满档后只能比谁先达成</li>
        <li><b>范围</b>：跨服组（和现役跨服榜同一套分组）</li>
        <li><b>发几张</b>：每组每期 1~3 名各 1 张 TOP3，4~20 名各 1 张 TOP20，共 20 张；获奖人<b>自选</b>本期 6 个角色之一的特卡</li>
        <li><b>不叠拿</b>：TOP3 不再拿 TOP20，名额顺延给 4~20 名</li></ul></div>
    <div class="rc"><h3>抽奖特卡 <span class="badge b-rec">推荐</span></h3>
      <ul><li><b>判定</b>：每开 1 张卡，另外独立判一次，抽中就额外送 1 张，不挤掉本抽的普通卡；角色从本期 6 个里随机</li>
        <li><b>概率</b>：按「全区一期约出 10 张」反推。<b>假设</b>一期 5,000 人参与、人均 60 抽 = 30 万抽（未核，获取阶段定价后用真数据重算）→ <b>约 1/30,000（0.0033%）</b></li>
        <li><b>保底</b>：不设硬保底（用户定「极难」）；抽卡界面必须<b>公示概率</b>：国内要求公示随机抽取概率，苹果审核指南 3.1.1 要求披露随机道具概率，韩国 2024-03 起也有概率公示义务</li>
        <li><b>重复</b>：同角色已有抽奖特卡 → 转 1,000 回收分；不同角色照常收下</li>
        <li><b>属性</b>：三种都算 T5，+12%，只差外观；同角色有多张 T5，属性只算一次，外观可以切换展示</li></ul>
      <div class="calc" style="margin-top:10px">全区一期总抽数 <input class="inp" id="lkN" value="300000"> 目标张数 <input class="inp" id="lkK" value="10"> 个人抽数 <input class="inp" id="lkM" value="400"></div>
      <div class="spec" id="lkOut" style="margin-top:8px"></div></div>
  </div>
</section>

<section id="spx">
  <div class="sec-head"><h2><span class="sec-num">5</span>深度视差：卡面会动的立体感</h2><span class="sec-sub">12-01 新增 · 参考 <a href="%%PX_DEMO_URL%%" target="_blank" style="color:var(--gold)">X3 卡片视差陈列台 demo ↗</a></span></div>
  <div class="studio px-studio">
    <div class="stage px-stage" id="pxStage">
      <div class="px-card" id="pxCard"><canvas id="pxCanvas"></canvas><img id="pxStill" alt="提亚马特 face1" hidden></div>
      <div class="note" style="text-align:center;margin-top:12px" id="pxHint">👆 鼠标在这块区域里移动 = 手机倾斜；不动时自动轻晃</div>
    </div>
    <div class="ctrl">
      <div style="font-size:16px;font-weight:700;color:var(--gold2)">同一张真卡面，多一张灰度深度图就能「看进去」</div>
      <div class="ctrl-row"><span class="ctrl-label">看效果</span>
        <button class="btn on" data-pxm="0">⭐ T2 立体折光</button><button class="btn" data-pxm="1">只折光（原 T2）</button>
        <button class="btn" data-pxm="2">T1 原样</button><button class="btn" data-pxm="3">看深度图</button></div>
      <div class="ctrl-row"><span class="ctrl-label">视差强度</span><input type="range" id="pxStr" min="0" max="6" step=".1" value="3" style="width:170px;accent-color:#d1a56d"><b id="pxStrV" style="color:var(--gold2);font-size:13px">3.0%</b><span class="dim" id="pxStrHint">建议 2%~4%</span></div>
      <div class="ctrl-row"><span class="ctrl-label">画质</span>
        <button class="btn" data-pxq="24">旗舰 24 步</button><button class="btn on" data-pxq="12">中端 12 步</button><button class="btn" data-pxq="8">低端 8 步</button>
        <span class="dim">FPS <b id="pxFps" style="color:var(--gold2)">—</b></span></div>
      <div class="spec">怎么做到的：每个像素沿倾斜方向「往深处走」几步，找到被前景挡住的位置再取色；越亮 = 越近，人物和尾鳍就跟背景错开。<b>卡框在深度图里涂成焦平面灰，倾斜时框不动</b>。</div>
      <div class="note">卡面 = 现役纪念卡 <code>Tiamat/img_memorial_card_111_face1.png</code> 原图（不分层、不抠人物）；深度图 = 本地 AI（MiDaS）30 秒出的初稿，<b>没有人工修</b>，所以头发边缘偶尔会拉丝 —— 正式版美术修过就没有了。生成工具 <code>_tools\make_depth_map.py</code>。</div>
    </div>
  </div>

  <div class="g4">
    <div class="rc"><h3>挂哪档：并入 T2，改叫「立体折光」 <span class="badge b-rec">推荐</span></h3>
      <div class="big">T2 原来多的是「折光」；现在多的还是<b>一样东西：卡面跟着手机倾斜动起来</b>（立体 + 折光同一个 Shader、同一个倾斜输入）。</div>
      <ul><li>T1 → T2 是<b>第一个质变</b>，最该让人一眼想要；中R 也拿得到，吸引力铺得最广</li>
        <li>T3~T5 照旧各多一样（Prizm 棱镜编号版 / 钢印签名 / Superfractor 1/1），逐档规则不破；T5 视差固定最强档</li>
        <li>用的是真卡面 + 深度图，<b>不是 v6 的透明人物分层</b>，卡面风格铁律不动</li></ul></div>
    <div class="rc"><h3>备选</h3>
      <div class="big"><b>B. T5 独占</b>：只有特卡会动 —— 最稀有，但全服没几个人看得到，深度图做了也大多用不上。</div>
      <div class="big"><b>C. 不挂档</b>：新卡只要拿到，大图就会动 —— T1 也会动，T2 的折光就显得弱，档位动力变小。</div>
      <ul><li>不推荐放 T4：T4 已解锁动态卡面（视频），视频播放时视差要关掉，两者重叠</li></ul></div>
    <div class="rc"><h3>在哪些界面开</h3>
      <ul>
        <li><span class="badge b-rec">开</span> 详情大图 <code>UIMemorialCard</code>（主战场，陀螺仪驱动）</li>
        <li><span class="badge b-rec">开</span> 获得弹窗 <code>UIMemorialCardNew</code>（自动轻晃 2 秒，提示「倾斜手机」）</li>
        <li><span class="badge b-rec">开</span> 个人信息页珍藏卡位（以后做展示时直接复用）</li>
        <li><span class="badge b-warn">静态</span> 纪念卡册列表 / 卡池弹窗（<code>isSmall</code> 小图，按 demo 建议不让多卡同时跑）</li>
        <li><span class="badge b-warn">关</span> 动态卡面（视频）播放中、iOS 审核替身卡、开包多卡结算</li></ul></div>
    <div class="rc"><h3>美术：每张卡 +1 张深度图</h3>
      <div class="big">AI 出初稿 30 秒 → 人工修 20~40 分钟 → 真机看一眼。<b>约 0.5 小时 / 张，一期 6 张 ≈ 半天</b>。</div>
      <ul><li>修什么：头发 / 手指边缘、脸要比身体近一点、框统一涂焦平面灰、背景大块抹平去噪</li>
        <li>规格：340×512 8bit 灰度 PNG（约 30 KB），越亮越近；导入关 sRGB、Clamp、Bilinear、无 Mipmap</li>
        <li>第二卡面要不要也会动 = 再 +1 张 / 卡（⑦ 第 9 题）</li></ul></div>
  </div>

  <div class="tbl-wrap" style="margin-top:14px"><table>
    <thead><tr><th>程序增量</th><th>做法（实查 <code>UIMemorialCardTemplate.cs</code>，只读）</th><th>粗估</th></tr></thead>
    <tbody>
      <tr><td><b>视差 Shader</b></td><td>照 demo 的射线步进 + 补洞 + 折光扫光写 uGUI Shader；保留 Stencil / <code>UNITY_UI_CLIP_RECT</code>（RectMask2D 能裁）；步数按画质传</td><td>TA ~2d</td></tr>
      <tr><td><b>视差组件</b></td><td>在卡图 <code>Root/Animation/Img</code> 下加子节点 <code>ParallaxRoot</code>（和现有 <code>VideoRoot</code> 平级），挂一个 MaskableGraphic 组件，读同一张 face1 Sprite 的 UV + 深度图。<b>不改 Img 的材质</b>（代码注释明确警告：TFWImage 改 material 会牵连全局）</td><td>客户端 ~1.5d</td></tr>
      <tr><td><b>倾斜输入</b></td><td>客户端目前<b>没有任何地方用陀螺仪</b>，要新写：<code>Input.gyro</code> → 加速度计兜底 → PC / 编辑器用拖拽；临界阻尼弹簧平滑（同 demo）</td><td>客户端 ~0.5d</td></tr>
      <tr><td><b>接入卡模板</b></td><td><code>Refresh()</code> 里：非 <code>mIsSmall</code> + 新系统卡 + 档位 ≥ T2 + 配了深度图 → 开；<code>PlayConfiguredDynamic</code> 时关、<code>StopConfiguredDynamic</code> 后再开 —— <b>和 VideoRoot 互斥，不冲突</b></td><td>客户端 ~0.5d</td></tr>
      <tr><td><b>配置</b></td><td><code>MemorialCard</code> 加一列深度图 DK（只客户端读）+ DK 注册</td><td>配置</td></tr>
    </tbody>
  </table></div>

  <div class="tbl-wrap" style="margin-top:14px"><table>
    <thead><tr><th>机型档（直接用现有 <code>GameQuality.Quality</code>）</th><th>视差</th><th>每像素采样</th><th>说明</th></tr></thead>
    <tbody>
      <tr><td>VeryHigh</td><td>射线步进 24 步</td><td class="num">≤ ~50</td><td>补洞取 3 行</td></tr>
      <tr><td>High</td><td>射线步进 12 步 <span class="badge b-rec">默认</span></td><td class="num">≤ ~33</td><td>demo 的「移动端推荐」</td></tr>
      <tr><td>Medium</td><td>射线步进 8 步</td><td class="num">≤ ~20</td><td>demo 的「极省电」</td></tr>
      <tr><td>Low（<code>IsLowestQuality</code>）</td><td>朴素偏移（2 次采样）或只留折光</td><td class="num">2~3</td><td>轮廓会轻微拉伸，低端机看不出</td></tr>
    </tbody>
  </table></div>
  <p class="note">只在单张大图上跑：手机上一张大卡约 70~100 万像素 × 12 步，单卡一帧开销很小；省电三条：手机不动就停止重画、界面关掉就停、切到动态卡面就停。画质改了监听 <code>GameQuality.QualityChanged</code> 自动换档。合计粗估：<b>TA ~2d + 客户端 ~2.5d + 美术 0.5h / 张</b>（未请程序评估）。</p>
</section>

<section id="s5">
  <div class="sec-head"><h2><span class="sec-num">6</span>落地底座：大部分直接复用纪念卡</h2><span class="sec-sub">实查 <code>C:\x3-project</code> @ local/df-20261118（58a3eb22553），只读</span></div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>体系要素</th><th>复用现成</th><th>要新加</th><th>粗估</th></tr></thead>
    <tbody>
      <tr><td><b>卡 & 档位属性</b></td><td>每张卡 = <code>MemorialCard</code> 一组；T1~T5 = <code>MemorialCardLevel</code> 1~5 级行（最高级本来就是配表决定）</td><td>纯配表</td><td>配置</td></tr>
      <tr><td><b>拿到即到档</b></td><td>存档已有 <code>level</code> + <code>number</code>（<code>MemorialCardMeta.cs:94-187</code>）</td><td>现在升级要扣张数；新增「按档直接置级 + 低档转回收分」一个方法</td><td>服务端 ~0.5d</td></tr>
      <tr><td><b>逐档解锁内容</b></td><td><code>UnlockContents</code> 枚举 1~5（回忆 / 第二卡面 / 动态）</td><td>无</td><td>配置</td></tr>
      <tr><td><b>全球顺序号</b></td><td>GameServer ↔ CenterServer 共享 Redis（<code>ACRedisKeys.cs:10-28</code>）</td><td>按「卡×档」INCR 发号 + 前 10 名录</td><td>服务端 ~0.5d</td></tr>
      <tr><td><b>编号 / 签名 / 回收分存档</b></td><td><code>[BsonModel]</code> 整包下行（<code>MemorialCardData.cs</code>）</td><td>新增字段，不改 proto、不升 MESSAGE_VERSION</td><td>服务端 ~0.5d</td></tr>
      <tr><td><b>系列木桶加成</b></td><td>纪念卡已是属性来源（<code>GetNumericData</code>）</td><td>按系列最低档算一条全兵种加成</td><td>服务端 ~1d</td></tr>
      <tr><td><b>卡面工艺</b></td><td>立绘复用皮肤透明图</td><td>1 套折光 Shader（陀螺仪 / 无陀螺仪扫光）+ 5 档框</td><td>TA ~1d</td></tr>
      <tr><td><b>界面</b></td><td>纪念卡册列表 / 详情 / 获得弹窗</td><td>「典藏卡」页签、详情页显示档位/编号/签名、系列进度条</td><td>客户端 ~4~5d</td></tr>
      <tr><td><b>深度视差</b>（12-01 新增，见 ⑤）</td><td>卡图节点 + VideoRoot 现成；画质分档用 <code>GameQuality</code></td><td>视差 Shader + ParallaxRoot 组件 + 陀螺仪输入 + 每卡 1 张深度图</td><td>TA ~2d · 客户端 ~2.5d · 美术 0.5h/张</td></tr>
    </tbody>
  </table></div>
  <p class="note">合计粗估：服务端 ~2.5d + 客户端 ~4~5d + TA 1d（未请程序评估）。获取侧（卡包、保底、榜）另算。落地前要核一句：线上是不是所有大区共用一套 Redis，不是就编号前加区标。</p>
</section>

<section id="s6">
  <div class="sec-head"><h2><span class="sec-num">7</span>一键拍板（已预选推荐）</h2><span class="sec-sub">点完复制发我，定了就出配置表草稿</span></div>
  <div class="dec">
    <div class="dq"><div class="dq-t">1. 档位数</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d1" value="5 档（T5 = 榜 TOP3 / TOP20 / 抽奖 3 种）" checked>⭐ 5 档，T5 = 榜 TOP3 / TOP20 / 抽奖 3 种</label>
      <label class="opt"><input type="radio" name="d1" value="4 档（折光和编号合成一档）">4 档（T2 折光和 T3 编号合成一档）</label></div></div>
    <div class="dq"><div class="dq-t">2. 编怎么做</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d2" value="T3/T4 全球顺序号，不设印量；T5 1/1" checked>⭐ T3/T4 全球顺序号，不设印量；T5 1/1</label>
      <label class="opt"><input type="radio" name="d2" value="v6 印量 /99 /50 /10（会抽光）">v6 印量 /99 /50 /10（会抽光，和 11-18 口径冲突）</label>
      <label class="opt"><input type="radio" name="d2" value="只有 T5 1/1，其他不编号">只有 T5 1/1，其他不编号</label></div></div>
    <div class="dq"><div class="dq-t">3. 同角色多档</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d3" value="只算最高档，重复转回收分" checked>⭐ 只算最高档，重复转回收分</label>
      <label class="opt"><input type="radio" name="d3" value="每档各占一格、属性叠加">每档各占一格、属性叠加（格子 ×5）</label></div></div>
    <div class="dq"><div class="dq-t">4. 属性怎么生效</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d4" value="拿到永久生效 + 系列木桶加成（同现役纪念卡）" checked>⭐ 永久生效 + 系列木桶（同现役纪念卡）</label>
      <label class="opt"><input type="radio" name="d4" value="加 3~6 个核心卡槽，只有上槽卡给强词条">加核心卡槽（新模块，客户端 +3~4d）</label></div></div>
    <div class="dq"><div class="dq-t">5. 放在哪</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d5" value="纪念卡里新页签「典藏卡」" checked>⭐ 纪念卡里新页签「典藏卡」</label>
      <label class="opt"><input type="radio" name="d5" value="独立新系统新入口">独立新系统、新入口</label></div></div>
    <div class="dq"><div class="dq-t">6. 一期几张</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d6" value="6 张（女英雄/海妖）" checked>⭐ 6 张（女英雄 / 海妖）</label>
      <label class="opt"><input type="radio" name="d6" value="9 张">9 张（美术 ×1.5）</label></div></div>
    <div class="dq"><div class="dq-t">7. 深度视差挂哪档</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d7" value="并入 T2，改叫「立体折光」" checked>⭐ 并入 T2「立体折光」（中R 起就能看到）</label>
      <label class="opt"><input type="radio" name="d7" value="T5 独占">T5 独占（只有特卡会动）</label>
      <label class="opt"><input type="radio" name="d7" value="不挂档，拿到就会动">不挂档，拿到就会动</label></div></div>
    <div class="dq"><div class="dq-t">8. 视差范围</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d8" value="只做新系统卡（每期 6 张深度图）" checked>⭐ 只做新系统卡（每期 6 张深度图）</label>
      <label class="opt"><input type="radio" name="d8" value="老纪念卡也补（45 组，约 3 天美术）">老纪念卡也补（45 组 ≈ 3 天美术）</label></div></div>
    <div class="dq"><div class="dq-t">9. 第二卡面也会动？</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d9" value="只做 face1，第二卡面静态" checked>⭐ 只做 face1，第二卡面静态</label>
      <label class="opt"><input type="radio" name="d9" value="第二卡面也做（深度图 ×2）">第二卡面也做（深度图 ×2）</label></div></div>
    <div class="dq"><div class="dq-t">10. 编号放哪档</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d10" value="T3 = Prizm 棱镜编号版（材质+编号算一样）" checked>⭐ T3 = Prizm 棱镜编号版（材质 + 编号算一样）</label>
      <label class="opt"><input type="radio" name="d10" value="T3 只换材质，编号挪到 T4 和签名一起">T3 只换材质，编号挪到 T4 和签名一起</label></div></div>
    <div class="dq"><div class="dq-t">11. Cracked Ice 碎冰纹</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d11" value="不用（和 v6 碎钻观感太近）" checked>⭐ 不用（和 v6 碎钻观感太近）</label>
      <label class="opt"><input type="radio" name="d11" value="可以用，作为 T3 备选纹理">可以用，作为 T3 备选纹理</label></div></div>
    <div class="dq"><div class="dq-t">12. 三种特卡华丽度</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d12" value="TOP3 > TOP20 = 抽奖（抽奖换极光色相）" checked>⭐ TOP3 > TOP20 = 抽奖（抽奖换极光色相，最特别）</label>
      <label class="opt"><input type="radio" name="d12" value="TOP3 > TOP20 > 抽奖">TOP3 > TOP20 > 抽奖</label>
      <label class="opt"><input type="radio" name="d12" value="抽奖最华丽">抽奖最华丽（极难 = 最稀有）</label></div></div>
    <div class="dq"><div class="dq-t">13. 特卡编号</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d13" value="TOP3 1 OF 1 + 名次徽；TOP20 名次/20；抽奖全球顺序号" checked>⭐ TOP3 1 OF 1 · TOP20 名次/20 · 抽奖全球顺序号</label>
      <label class="opt"><input type="radio" name="d13" value="三种都用全球顺序号">三种都用全球顺序号</label></div></div>
    <div class="dq"><div class="dq-t">14. 排行按什么排</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d14" value="集卡积分（每开 1 张按档计分，重复也算）" checked>⭐ 集卡积分（每开 1 张按档计分，重复也算，不封顶）</label>
      <label class="opt"><input type="radio" name="d14" value="卡档总分（每角色最高档，有上限易同分）">卡档总分（有上限，满档后比时间）</label>
      <label class="opt"><input type="radio" name="d14" value="系列完成度">系列完成度</label></div></div>
    <div class="dq"><div class="dq-t">15. 榜的范围</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d15" value="跨服组" checked>⭐ 跨服组（同现役跨服榜）</label>
      <label class="opt"><input type="radio" name="d15" value="本服">本服</label></div></div>
    <div class="dq"><div class="dq-t">16. TOP3 叠拿 TOP20？</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d16" value="不叠：1~3 名拿 TOP3，4~20 名拿 TOP20（每组每期 20 张）" checked>⭐ 不叠：1~3 名 TOP3，4~20 名 TOP20，每组每期 20 张</label>
      <label class="opt"><input type="radio" name="d16" value="叠拿：TOP3 同时拿 TOP20">叠拿：TOP3 同时拿 TOP20</label></div></div>
    <div class="dq"><div class="dq-t">17. 抽奖概率</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d17" value="全区一期约 10 张（30 万抽假设下 ≈ 1/30,000）" checked>⭐ 全区一期约 10 张（≈ 1/30,000）</label>
      <label class="opt"><input type="radio" name="d17" value="全区一期约 30 张（≈ 1/10,000）">约 30 张（≈ 1/10,000）</label>
      <label class="opt"><input type="radio" name="d17" value="全区一期约 3 张（≈ 1/100,000）">约 3 张（≈ 1/100,000）</label></div></div>
    <div class="dq"><div class="dq-t">18. 抽奖保底</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d18" value="不设硬保底 + 抽卡界面公示概率" checked>⭐ 不设硬保底 + 公示概率</label>
      <label class="opt"><input type="radio" name="d18" value="设软保底（N 抽后概率递增）">设软保底（N 抽后概率递增）</label></div></div>
    <div class="dq"><div class="dq-t">19. 抽奖特卡重复</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d19" value="同角色重复 → 转 1,000 回收分；不同角色照收" checked>⭐ 同角色重复转 1,000 回收分；不同角色照收</label>
      <label class="opt"><input type="radio" name="d19" value="重复也保留，按顺序号收藏">重复也保留，按顺序号收藏</label></div></div>
    <div class="dq"><div class="dq-t">20. 三种特卡属性</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d20" value="同为 T5 +12%，只差外观；同角色多张 T5 属性只算一次" checked>⭐ 同为 T5 +12%，只差外观；同角色多张只算一次</label>
      <label class="opt"><input type="radio" name="d20" value="TOP3 比另外两种多 +2%">TOP3 多 +2%</label></div></div>
    <div class="out" id="decOut"></div>
    <div class="act"><button class="btn on" id="btnCopy">📋 复制拍板结论</button><span class="tip" id="tip">已复制，粘贴发我即可</span></div>
  </div>
</section>
</div>

<script>
const FACE = %%FACES_JSON%%;
const CHIP = {t1:'',t2:'',t3:'No.017',t4:'No.003',t5:'1 OF 1'};
document.querySelectorAll('img[data-face]').forEach(i => i.src = FACE[i.dataset.face]);
document.querySelectorAll('[data-tilt]').forEach(c => { c.style.setProperty('--mx','64%'); c.style.setProperty('--my','34%'); c.style.setProperty('--rb','140deg'); });
// 墙上卡片不悬停时缓慢自晃，方便同屏比较 T2/T3/T5 光效
(function(){ const cs=[...document.querySelectorAll('.wall-item .card-3d')]; let hov=null; cs.forEach(c=>{c.addEventListener('mouseenter',()=>hov=c);c.addEventListener('mouseleave',()=>hov=null);});
  function tick(t){ const x=.5+.32*Math.sin(t/1400), y=.45+.2*Math.sin(t/1100+1); cs.forEach(c=>{ if(c===hov||window.__freeze) return; c.style.setProperty('--mx',(x*100).toFixed(1)+'%'); c.style.setProperty('--my',(y*100).toFixed(1)+'%'); c.style.setProperty('--bgx',(x*100).toFixed(1)+'%'); c.style.setProperty('--rb',(x*360).toFixed(0)+'deg'); }); requestAnimationFrame(tick);} requestAnimationFrame(tick); })();
// v2 倾斜折光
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
// 主舞台
const SPEC = {
  t1:'<b>T1 普卡</b>：现役卡面原样 · 单兵种 +2% · 重复转 10 分',
  t2:'<b>T2 Refractor 折光</b>：细密彩虹斜线，只在随倾斜扫过的亮带里显形；银色镀铬边 · +4% · 重复转 30 分',
  t3:'<b>T3 Prizm 棱镜编号版</b>：折光换成三角棱镜格 + 光源放射光束，倾斜时整卡变色；金箔边 + 全球编号 No.017 · +7% · 解锁回忆 1 + 第二卡面 · 重复转 100 分',
  t4:'<b>T4 签名</b>：多首发钢印 + 玩家签名（锁定拿到时的名字）· +10% · 解锁动态卡面 · 重复转 300 分',
  t5:'<b>T5 Superfractor 1/1</b>：全卡金色漩涡 + 全息光；烫金内边 + 流光彩虹外圈（粒子沿边流动）；1 OF 1 金属铭牌；专属卡背 + 开卡演出；深度视差最强档 · +12% · 3 种来源：榜 TOP3（1 OF 1）/ 榜 TOP20（名次/20）/ 抽奖（顺序号）'};
const big = document.getElementById('bigCard');
function setBig(t){
  big.className = big.className.replace(/tier-t\d/, 'tier-'+t);
  big.querySelector('.serial-stamp').textContent = t==='t5' ? '1 OF 1' : (CHIP[t] || '');
  document.querySelectorAll('[data-st]').forEach(b => b.classList.toggle('on', b.dataset.st === t));
  document.getElementById('spec').innerHTML = SPEC[t];
}
document.querySelectorAll('[data-st]').forEach(b => b.addEventListener('click', () => setBig(b.dataset.st)));
document.querySelectorAll('[data-face-btn]').forEach(b => b.addEventListener('click', () => {
  big.querySelector('img.art').src = FACE[b.dataset.faceBtn];
  document.querySelectorAll('[data-face-btn]').forEach(x => x.classList.toggle('on', x === b));
}));
document.getElementById('inpSig').addEventListener('input', e => {
  document.querySelectorAll('.sig-name').forEach(n => n.textContent = e.target.value || 'Captain Lin');
});
document.querySelectorAll('[data-sig]').forEach(b => b.addEventListener('click', () => {
  big.querySelector('.sig-name').className = 'sig-name ' + b.dataset.sig;
  document.querySelectorAll('[data-sig]').forEach(x => x.classList.toggle('on', x === b));
}));
setBig('t4');

// 系列沙盘
const PCT={t1:2,t2:4,t3:7,t4:10,t5:12}, ORD={t1:1,t2:2,t3:3,t4:4,t5:5};
const SER={1:0,2:1,3:2,4:4,5:4}; // 系列档 → 累计全兵种攻击%
const PW_S=400, PW_A=3000, REF=24000;
const state=['t4','t3','t3','t2','t2','t1'];
function render(){
  document.querySelectorAll('.slot').forEach(sl=>{
    const i=+sl.dataset.i, t=state[i], card=sl.querySelector('.card-3d');
    sl.classList.toggle('off',t==='0');
    card.className = card.className.replace(/tier-t\d/, 'tier-'+(t==='0'?'t1':t));
    card.querySelector('.serial-stamp').textContent = t==='0'?'':(CHIP[t]||'');
    sl.querySelectorAll('.tb').forEach(b=>b.classList.toggle('on',b.dataset.t===t));
  });
  let single=0; state.forEach(t=>{ if(t!=='0') single+=PCT[t]; });
  const owned=state.filter(t=>t!=='0');
  const lvl = owned.length===6 ? Math.min(...owned.map(t=>ORD[t])) : 0;
  const allp = lvl? SER[lvl]:0;
  const power = single*PW_S + allp*PW_A;
  document.getElementById('oSingle').textContent='+'+single+'%';
  document.getElementById('oSeries').textContent=(lvl?('T'+Math.min(lvl,4)):'未齐')+' / +'+allp+'%';
  document.getElementById('oPower').textContent=power.toLocaleString();
  document.getElementById('barMe').style.width=Math.min(100,power/REF*44)+'%';
  document.getElementById('oCmp').textContent='≈ '+(power/REF).toFixed(2)+' 张顶配纪念卡 LV6';
  document.querySelectorAll('#ruleBox div').forEach(d=>{ const need=ORD[d.dataset.r]; d.classList.toggle('lit', lvl>=need); });
}
document.querySelectorAll('.tb').forEach(b=>b.addEventListener('click',()=>{
  state[+b.closest('.slot').dataset.i]=b.dataset.t; document.querySelectorAll('[data-preset]').forEach(x=>x.classList.remove('on')); render();}));
const PRESETS={f2p:['t1','t1','t1','0','0','0'],mid:['t3','t3','t2','t2','t2','t2'],whale:['t4','t4','t4','t4','t4','t4'],top:['t5','t4','t4','t4','t4','t4']};
document.querySelectorAll('[data-preset]').forEach(b=>b.addEventListener('click',()=>{
  PRESETS[b.dataset.preset].forEach((t,i)=>state[i]=t);
  document.querySelectorAll('[data-preset]').forEach(x=>x.classList.toggle('on',x===b)); render();}));
render();

// 拍板
function dec(){
  const v=['d1','d2','d3','d4','d5','d6','d7','d8','d9','d10','d11','d12','d13','d14','d15','d16','d17','d18','d19','d20'].map(n=>document.querySelector('input[name="'+n+'"]:checked').value);
  document.getElementById('decOut').textContent='【球星卡卡片体系 v7 拍板】\n'+v.map((x,i)=>(i+1)+'. '+x).join('\n');
}
document.querySelectorAll('.dec input').forEach(i=>i.addEventListener('change',dec)); dec();
document.getElementById('btnCopy').addEventListener('click',async()=>{
  const t=document.getElementById('decOut').textContent;
  try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();}
  const tip=document.getElementById('tip'); tip.classList.add('show'); setTimeout(()=>tip.classList.remove('show'),2200);
});
// ===== T5 抽奖概率反推 =====
(function(){ const f=()=>{const N=+document.getElementById('lkN').value||1,K=+document.getElementById('lkK').value||0,M=+document.getElementById('lkM').value||0;
  const p=K/N, hit=1-Math.pow(1-p,M), hit40=1-Math.pow(1-p,40);
  document.getElementById('lkOut').innerHTML='单抽概率 <b>'+(p*100).toFixed(4)+'%</b>（约 1/'+Math.round(1/Math.max(p,1e-9)).toLocaleString()+'）· 个人 '+M+' 抽至少中 1 张 <b>'+(hit*100).toFixed(2)+'%</b> · 40 抽（集齐 1 套）<b>'+(hit40*100).toFixed(2)+'%</b>';};
  ['lkN','lkK','lkM'].forEach(i=>document.getElementById(i).addEventListener('input',f)); f(); })();
// ===== ⑤ 深度视差（改写自 X3 卡片视差陈列台 demo 的射线步进 Shader，加卡框遮罩：框不动） =====
(function(){
const PX = %%PX_JSON%%;
const cv = document.getElementById('pxCanvas'), still = document.getElementById('pxStill'), stage = document.getElementById('pxStage'), cardEl = document.getElementById('pxCard');
still.src = PX.color;
let mode = 0, steps = 12, hover = false; const ptr = {x:0,y:0}, sp = {x:0,y:0,vx:0,vy:0};
const VS = 'attribute vec2 p;varying vec2 uv;void main(){uv=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
const FS = [
'precision highp float;varying vec2 uv;uniform sampler2D colour,depth,frame;uniform vec2 size,pointer;uniform float strength,focus;uniform int mode,stepBudget;',
'float nr(vec2 p){return texture2D(depth,p).r;} vec3 art(vec2 p){return texture2D(colour,p).rgb;}',
'void main(){',
'  if(mode==3){gl_FragColor=vec4(vec3(nr(uv)),1.);return;}',
'  float fm=texture2D(frame,uv).r; vec3 base=art(uv);',
'  if(mode==2){gl_FragColor=vec4(base,1.);return;}',
'  float aspect=size.x/size.y; vec2 off=-pointer*strength*vec2(1./aspect,1.); float shiftPx=length(off*size);',
'  vec2 u=uv; vec3 col=base; vec2 hp=uv;',
'  if(mode==0 && shiftPx>.01){',
'    int st=int(clamp(ceil(shiftPx*2.),4.,float(stepBudget)));',
'    vec2 prev=u-off*(1.-focus); float pd=nr(prev); float pdiff=pd-1.; vec2 pt=prev; bool hole=false; float bg=0.;',
'    for(int i=1;i<=24;i++){ if(i>st)break; float layer=1.-float(i)/float(st); pt=u-off*(layer-focus); float n=nr(pt); float d=n-layer;',
'      if(d>=0.){ if(n-pd>.12){hole=true;bg=pd;pt=prev;} else {pt=mix(prev,pt,pdiff/(pdiff-d));} break; }',
'      prev=pt;pd=n;pdiff=d; }',
'    hp=pt;',
'    if(hole){ vec2 dir=normalize(off*size); vec2 ac=vec2(-dir.y,dir.x)/size; vec3 sm=vec3(0.); float w=0.;',
'      for(int k=-2;k<=2;k++){ vec2 q=pt+ac*float(k)*2.; if(nr(q)<=bg+.08){float ww=1./(1.+abs(float(k))*.35); sm+=art(q)*ww; w+=ww;} }',
'      col = w>0.? sm/w : art(pt);',
'    } else col=art(pt);',
'  }',
'  float mv=smoothstep(.015,.7,length(pointer));',
'  vec2 tx=1./size; float n0=nr(hp); vec2 nrm=vec2(nr(hp+vec2(tx.x,0.))-n0,nr(hp+vec2(0.,tx.y))-n0);',
'  float sweep=1.-smoothstep(.02,.30,abs(uv.x+uv.y*.38-.69+pointer.x*.55));',
'  float facet=mode==0? .35+.65*smoothstep(0.,.04,abs(dot(nrm,pointer))) : .7;',
'  vec3 tint=mix(vec3(.52,.69,.89),vec3(1.,.78,.47),uv.y);',
'  col+=tint*mv*sweep*facet*.18;',
'  col=mix(col,base+tint*mv*sweep*.10,fm);',
'  gl_FragColor=vec4(clamp(col,0.,1.),1.);',
'}'].join('\n');
let gl=null,U={};
function fail(msg){ cv.hidden=true; still.hidden=false; document.getElementById('pxHint').textContent=msg; }
try{ gl=cv.getContext('webgl',{alpha:false,antialias:false}); }catch(e){}
if(!gl){ fail('当前浏览器不支持 WebGL，显示静态原图'); return; }
function sh(t,src){const o=gl.createShader(t);gl.shaderSource(o,src);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;}
let prog;
try{ prog=gl.createProgram(); gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS)); gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS)); gl.linkProgram(prog);
  if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog)); }catch(e){ console.error(e); fail('Shader 编译失败，显示静态原图'); return; }
gl.useProgram(prog);
const buf=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,buf); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
const loc=gl.getAttribLocation(prog,'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
['colour','depth','frame','size','pointer','strength','focus','mode','stepBudget'].forEach(n=>U[n]=gl.getUniformLocation(prog,n));
gl.uniform1i(U.colour,0); gl.uniform1i(U.depth,1); gl.uniform1i(U.frame,2);
gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
function tex(unit,img){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);
  [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER].forEach(k=>gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR));
  [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T].forEach(k=>gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE));
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);}
const load=src=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src;});
let ready=false, W=510, H=768;
Promise.all([load(PX.color),load(PX.depth),load(PX.mask)]).then(([c,d,m])=>{W=c.naturalWidth;H=c.naturalHeight;tex(0,c);tex(1,d);tex(2,m);ready=true;}).catch(()=>fail('图片解码失败'));
stage.addEventListener('pointermove',e=>{const r=cardEl.getBoundingClientRect();hover=true;
  ptr.x=Math.max(-1,Math.min(1,(e.clientX-(r.left+r.width/2))/(r.width*.6)));ptr.y=Math.max(-1,Math.min(1,(e.clientY-(r.top+r.height/2))/(r.height*.55)));});
stage.addEventListener('pointerleave',()=>{hover=false;});
document.querySelectorAll('[data-pxm]').forEach(b=>b.addEventListener('click',()=>{mode=+b.dataset.pxm;document.querySelectorAll('[data-pxm]').forEach(x=>x.classList.toggle('on',x===b));}));
document.querySelectorAll('[data-pxq]').forEach(b=>b.addEventListener('click',()=>{steps=+b.dataset.pxq;document.querySelectorAll('[data-pxq]').forEach(x=>x.classList.toggle('on',x===b));}));
const str=document.getElementById('pxStr');
str.addEventListener('input',()=>{const v=+str.value;document.getElementById('pxStrV').textContent=v.toFixed(1)+'%';
  const h=document.getElementById('pxStrHint');h.textContent=v>5?'超过 5% 轮廓露底明显':'建议 2%~4%';h.style.color=v>5?'#ff988e':'';});
let last=0,fc=0,fs=0;
function frame(now){
  const t=now*.001, dt=Math.min(.05,Math.max(0,t-last)); last=t;
  const tg = hover? ptr : {x:.5*Math.sin(t*1.3), y:.32*Math.sin(t*1.05+1)};
  const dec=Math.exp(-16*dt);
  ['x','y'].forEach(a=>{const v='v'+a,dx=sp[a]-tg[a],r=sp[v]+16*dx; sp[a]=tg[a]+(dx+r*dt)*dec; sp[v]=(sp[v]-16*r*dt)*dec;});
  const tilt = mode===2||mode===3 ? 0 : 8;
  cardEl.style.setProperty('--rx',(-tilt*sp.y).toFixed(2)+'deg'); cardEl.style.setProperty('--ry',(tilt*sp.x).toFixed(2)+'deg');
  if(ready){
    const dpr=Math.min(window.devicePixelRatio||1,1.6), w=Math.min(W,Math.round(cv.clientWidth*dpr)), h=Math.min(H,Math.round(cv.clientHeight*dpr));
    if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;gl.viewport(0,0,w,h);}
    gl.uniform2f(U.size,w,h); gl.uniform2f(U.pointer,sp.x,sp.y); gl.uniform1f(U.strength,(+str.value)/100); gl.uniform1f(U.focus,.55);
    gl.uniform1i(U.mode,mode); gl.uniform1i(U.stepBudget,steps); gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    if(!fs)fs=now; fc++; if(now-fs>=500){document.getElementById('pxFps').textContent=Math.round(fc*1000/(now-fs));fc=0;fs=now;}
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
