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
    ("t2", "T2 折光", "FOIL", "+ 彩虹折光", "无编", "—", "—", 4, 1600, 30, "首个质变"),
    ("t3", "T3 编号", "NUMBERED", "+ 烫金编号", "全球顺序号 No.0xx", "—", "+ 回忆 1 + 第二卡面", 7, 2800, 100, "中大R 主力"),
    ("t4", "T4 签名", "AUTO · 1ST", "+ 首发钢印 + 签名", "全球顺序号 No.0xx", "玩家签名", "+ 动态卡面", 10, 4000, 300, "超R 毕业"),
    ("t5", "T5 1/1 特卡", "ONE OF ONE", "+ 1/1 彩虹边框", "1 / 1", "玩家签名", "同 T4", 12, 4800, None, "全跨服组唯一"),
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


CHIP = {"t1": "", "t2": "", "t3": "No.017", "t4": "No.003", "t5": "1 / 1"}
ADDS = {"t1": "现役卡面原样", "t2": "+ 彩虹折光", "t3": "+ 烫金全球编号", "t4": "+ 首发钢印 + 玩家签名", "t5": "+ 1/1 彩虹边框"}


def card(face, tier, name="", cls="", extra=""):
    """v2 风格卡：真卡面 + 轻折光 + 烫金编号/首发钢印/签名（逐档出现）。"""
    return f"""<div class="card-3d {cls} tier-{tier}" data-tilt {extra}>
      <img class="art" data-face="{face}" alt="{name}">
      <div class="foil-layer"></div><div class="glare-layer"></div>
      <div class="ov">
        <div class="ov-top"><span class="serial-stamp">{CHIP.get(tier, '')}</span><span class="first-stamp">2026.12 · 1ST</span></div>
        <div class="sig-plate"><span class="sig-to">SIGNED FOR</span><span class="sig-name sig-s1">Captain Lin</span></div>
      </div>
      <div class="lock-txt">未拥有</div>
    </div>"""


def wall_items():
    out = []
    for k, n, en, craft, edn, sig, unlock, pct, power, rec, role in TIERS:
        out.append(f"""<div class="wall-item{' active-tier' if k == 't4' else ''}">{card('tiamat', k, n)}
        <div class="wall-meta"><b><span>{n}</span><span>+{pct}%</span></b><span>{ADDS[k]}</span></div></div>""")
    return "".join(out)


def series_slots():
    out = []
    for i, (key, _, name) in enumerate(FACES):
        btns = "".join(f"<button class='tb' data-t='{t}'>{'无' if t == '0' else t.upper()}</button>" for t in ("0", "t1", "t2", "t3", "t4", "t5"))
        out.append(f"<div class='slot' data-i='{i}'>{card(key, 't1', name, 'sm')}<div class='slot-name'>{name}</div><div class='tbar'>{btns}</div></div>")
    return "".join(out)


def main():
    import json
    faces = {k: b64(os.path.join(FACE_DIR, rel), 420, 82) for k, rel, _ in FACES}
    face_btns = "".join(f"<button class='btn{' on' if k == 'tiamat' else ''}' data-face-btn='{k}'>{n}</button>" for k, _, n in FACES)
    html = TEMPLATE
    repl = {
        "%%FACES_JSON%%": json.dumps(faces),
        "%%TIER_ROWS%%": tier_rows(),
        "%%WALL%%": wall_items(),
        "%%SLOTS%%": series_slots(),
        "%%STUDIO_CARD%%": card("tiamat", "t4", "主舞台", "big", 'id="bigCard"'),
        "%%FACE_BTNS%%": face_btns,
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
/* 逐档：每档只多一个元素 */
.tier-t2,.tier-t3{border-color:#f4cf82;box-shadow:0 18px 40px rgba(244,195,95,.22),0 0 20px rgba(244,195,95,.2)}
.tier-t2 .foil-layer,.tier-t3 .foil-layer,.tier-t4 .foil-layer,.tier-t5 .foil-layer{opacity:.82}
.tier-t2 .glare-layer,.tier-t3 .glare-layer,.tier-t4 .glare-layer,.tier-t5 .glare-layer{opacity:.9}
.tier-t3 .serial-stamp,.tier-t4 .serial-stamp,.tier-t5 .serial-stamp{visibility:visible}
.tier-t4 .first-stamp,.tier-t5 .first-stamp,.tier-t4 .sig-plate,.tier-t5 .sig-plate{visibility:visible}
.tier-t4{border:3px solid #ff7a52;box-shadow:0 18px 45px rgba(255,95,60,.32),0 0 24px rgba(255,190,90,.26)}
.tier-t5{border:3px solid transparent;background:linear-gradient(#1a130d,#1a130d) padding-box,conic-gradient(from var(--rb,0deg),#ff3c6e,#ffd741,#41ffc3,#41afff,#c350ff,#ff3c6e) border-box;
  box-shadow:0 18px 50px rgba(255,140,200,.3),0 0 30px rgba(120,200,255,.3)}
.tier-t5 .serial-stamp{background:linear-gradient(95deg,#ff708c,#ffda75,#69ffd8,#7db9ff);color:#160c05;border:none;text-shadow:none}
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
</style>
</head>
<body>
<nav class="topnav"><div class="topnav-inner">
  <div class="brand"><span class="pill">v7 卡片体系</span><span>X3 圣诞｜球星卡 · 先定卡片体系（不谈获取）</span></div>
  <div class="nav-links">
    <a href="#s1">① 体系一张图</a><a href="#s2">② 5 档卡</a><a href="#s3">③ 系列 & 属性</a>
    <a href="#s4">④ 编 · 签名 · 重复卡</a><a href="#s5">⑤ 落地底座</a><a href="#s6" class="cta">⑥ 一键拍板</a>
  </div>
</div></nav>

<div class="wrap">
<header class="hero">
  <div class="hero-tag">2026-11-24 · 接 v2（版式 + 卡面风格）· 单文件 · 只读查证零改动</div>
  <h1>球星卡卡片体系 v7：一期 6 张角色卡 × 5 档，用档位代替等级</h1>
  <p class="lead">按你 11-23/24 的定调：<b>去掉 LV1~7 喂张数</b>，拿到哪档就是哪档；<b>编</b>做进去，但<b>不设 /10 /50 印量</b>（保 11-18 口径）；获取 / 保底 / 榜前三先不谈，留接口。数值全部 <span class="badge b-gold">建议·待定</span>，锚点是现役纪念卡真表。</p>
  <div class="kpi-grid">
    <div class="kpi"><div class="k-label">一期卡池</div><div class="k-val">6 张角色卡</div><div class="k-sub">圣诞女英雄 / 海妖；1 期 = 1 个系列</div></div>
    <div class="kpi"><div class="k-label">档位</div><div class="k-val">T1 → T5</div><div class="k-sub">同角色只留最高档；T5 = 1/1 特卡</div></div>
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
    <text x="1015" y="148" text-anchor="middle" fill="#e0c2ff" font-weight="800">T5 · 1/1 特卡（每期 3 张）</text>
    <text x="1015" y="170" text-anchor="middle" fill="#b4a48d" font-size="12">只发跨服榜前三，不进卡包</text>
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
      <li>v5/v6 的核心卡槽 + 收藏家等级 → 新模块偏重，放到后续版本再议（见 ⑥ 第 4 题）</li></ul></div>
  </div>
</section>

<section id="s2">
  <div class="sec-head"><h2><span class="sec-num">2</span>5 档卡：每升一档只多一样东西</h2><span class="sec-sub">保留 v2 卡面风格：现役卡面原图 + 轻折光 + 烫金编号 + 签名</span></div>
  <div class="studio">
    <div class="stage">%%STUDIO_CARD%%<div class="note" style="text-align:center;margin-top:12px">👆 鼠标在卡面上滑 = 手机倾斜看折光（示意，正式 Shader 由 TA 做）</div></div>
    <div class="ctrl">
      <div style="font-size:16px;font-weight:700;color:var(--gold2)">同一张卡，每升一档只多一样东西</div>
      <div class="ctrl-row"><span class="ctrl-label">档位</span>
        <button class="btn" data-st="t1">T1 普卡</button><button class="btn" data-st="t2">T2 折光</button><button class="btn" data-st="t3">T3 编号</button>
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
      <div class="note" style="border-top:1px dashed rgba(255,255,255,.08);padding-top:8px">防膨胀：整套满 T4 ≈ 1.5 张顶配纪念卡。每期新系列都是独立加成、老系列不贬值；若一年后嫌高，再上「核心卡槽」收口（⑥ 第 4 题）。</div>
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
    <div class="rc"><h3>T5 · 1/1 特卡</h3>
      <div class="big">每期固定 3 张，只给<b>跨服榜前三</b>，不进任何卡包。</div>
      <ul><li>是 6 张里某 3 个角色的 T5 版（属性 +12%，比 T4 多 2%，主要是外观）</li><li>怎么发（各拿 1 张 / 赢家通吃）在获取阶段定</li><li>每个跨服组各 3 张，组内唯一</li></ul></div>
  </div>
</section>

<section id="s5">
  <div class="sec-head"><h2><span class="sec-num">5</span>落地底座：大部分直接复用纪念卡</h2><span class="sec-sub">实查 <code>C:\x3-project</code> @ local/df-20261118（58a3eb22553），只读</span></div>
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
    </tbody>
  </table></div>
  <p class="note">合计粗估：服务端 ~2.5d + 客户端 ~4~5d + TA 1d（未请程序评估）。获取侧（卡包、保底、榜）另算。落地前要核一句：线上是不是所有大区共用一套 Redis，不是就编号前加区标。</p>
</section>

<section id="s6">
  <div class="sec-head"><h2><span class="sec-num">6</span>一键拍板（已预选推荐）</h2><span class="sec-sub">点完复制发我，定了就出配置表草稿</span></div>
  <div class="dec">
    <div class="dq"><div class="dq-t">1. 档位数</div><div class="dq-o">
      <label class="opt"><input type="radio" name="d1" value="5 档（T5 只发榜前三）" checked>⭐ 5 档，T5 = 1/1 只发榜前三</label>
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
    <div class="out" id="decOut"></div>
    <div class="act"><button class="btn on" id="btnCopy">📋 复制拍板结论</button><span class="tip" id="tip">已复制，粘贴发我即可</span></div>
  </div>
</section>
</div>

<script>
const FACE = %%FACES_JSON%%;
const CHIP = {t1:'',t2:'',t3:'No.017',t4:'No.003',t5:'1 / 1'};
document.querySelectorAll('img[data-face]').forEach(i => i.src = FACE[i.dataset.face]);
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
  t2:'<b>T2 折光</b>：多一层彩虹折光 · +4% · 重复转 30 分',
  t3:'<b>T3 编号</b>：多一个烫金全球编号 No.017 · +7% · 解锁回忆 1 + 第二卡面 · 重复转 100 分',
  t4:'<b>T4 签名</b>：多首发钢印 + 玩家签名（锁定拿到时的名字）· +10% · 解锁动态卡面 · 重复转 300 分',
  t5:'<b>T5 1/1</b>：多一圈彩虹边框，编号变 1/1 · +12% · 只发跨服榜前三'};
const big = document.getElementById('bigCard');
function setBig(t){
  big.className = big.className.replace(/tier-t\d/, 'tier-'+t);
  big.querySelector('.serial-stamp').textContent = CHIP[t] || '';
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
  const v=['d1','d2','d3','d4','d5','d6'].map(n=>document.querySelector('input[name="'+n+'"]:checked').value);
  document.getElementById('decOut').textContent='【球星卡卡片体系 v7 拍板】\n'+v.map((x,i)=>(i+1)+'. '+x).join('\n');
}
document.querySelectorAll('.dec input').forEach(i=>i.addEventListener('change',dec)); dec();
document.getElementById('btnCopy').addEventListener('click',async()=>{
  const t=document.getElementById('decOut').textContent;
  try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();}
  const tip=document.getElementById('tip'); tip.classList.add('show'); setTimeout(()=>tip.classList.remove('show'),2200);
});
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
