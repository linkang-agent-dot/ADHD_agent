# -*- coding: utf-8 -*-
"""生成《集卡册 × 纪念卡球星卡化 · 调研优化方案 v2》单文件自包含 HTML。
用法：python -X utf8 build_v2_html.py
"""
import base64
import io
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EFF_DIR = os.path.join(BASE, "效果图")
OUT_HTML = os.path.join(BASE, "方案_v2_优化调研_单文件.html")

CARD_NORMAL = r"C:\ADHD_agent\KB\产出-交互原型\X3_节日集卡册界面_20261026\美术_卡面v1\festival_card_c1_1.png"

# 尝试获取海妖纪念卡 111 原图（复用纪念卡表现优化脚本中的路径）
MEM_FACE = None
try:
    sys.path.insert(0, r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\纪念卡表现优化_20261117\_tools")
    import make_mockups as mem_v1  # type: ignore
    if hasattr(mem_v1, "F1") and os.path.exists(mem_v1.F1):
        MEM_FACE = mem_v1.F1
except Exception:
    MEM_FACE = None


def img_to_webp_b64(path, max_w=1080, quality=84):
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    if im.width > max_w:
        h = int(im.height * max_w / im.width)
        im = im.resize((max_w, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    img_m1 = img_to_webp_b64(os.path.join(EFF_DIR, "1_卡册主界面_章奖改纪念卡.png"), max_w=900, quality=82)
    img_m2 = img_to_webp_b64(os.path.join(EFF_DIR, "2_纪念卡册列表_LV7编号卡.png"), max_w=900, quality=82)
    img_m3 = img_to_webp_b64(os.path.join(EFF_DIR, "3_闪卡平行版_普通vs闪版.png"), max_w=900, quality=84)
    img_card = img_to_webp_b64(CARD_NORMAL, max_w=460, quality=86)
    img_mem = img_to_webp_b64(MEM_FACE, max_w=520, quality=86) if MEM_FACE else img_card

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 圣诞｜集卡册 × 纪念卡球星卡化 · 调研优化方案 v2</title>
<style>
:root {{
  --bg: #0f0c09;
  --bg2: #17120d;
  --card: #1d1610;
  --card2: #241b13;
  --line: #3e2f1f;
  --line-hi: #7a5c34;
  --gold: #f4c977;
  --gold2: #ffe5ad;
  --amber: #e2953c;
  --text: #ece2d0;
  --muted: #b4a48d;
  --dim: #857662;
  --green: #5ad08b;
  --red: #f26d61;
  --blue: #6eb5ff;
  --purple: #c28bff;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background: radial-gradient(1200px 600px at 80% -10%, rgba(212,150,58,.14), transparent 60%),
              radial-gradient(900px 500px at 10% 10%, rgba(160,92,40,.10), transparent 55%),
              var(--bg);
  color: var(--text);
  font: 15px/1.68 "Microsoft YaHei", "PingFang SC", -apple-system, sans-serif;
}}
a {{ color: var(--gold); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* 顶部粘性导航 */
.topnav {{
  position: sticky; top: 0; z-index: 60;
  background: rgba(15,12,9,.90);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--line);
}}
.topnav-inner {{
  max-width: 1220px; margin: 0 auto; padding: 10px 18px;
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
}}
.brand {{
  display: flex; align-items: center; gap: 10px;
  font-weight: 700; color: var(--gold2); font-size: 15px; letter-spacing: .3px;
}}
.brand .pill {{
  background: linear-gradient(135deg, #c68d38, #f4c977);
  color: #191208; font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 99px;
}}
.nav-links {{ display: flex; gap: 6px; flex-wrap: wrap; }}
.nav-links a {{
  font-size: 13px; color: var(--muted); padding: 5px 10px; border-radius: 8px;
  border: 1px solid transparent; transition: .18s;
}}
.nav-links a:hover {{ color: var(--gold2); background: var(--card2); border-color: var(--line); text-decoration: none; }}
.nav-links a.cta {{
  background: rgba(244,201,119,.14); color: var(--gold2); border-color: var(--line-hi); font-weight: 600;
}}

.wrap {{ max-width: 1220px; margin: 0 auto; padding: 26px 18px 90px; }}

/* Hero */
.hero {{
  background: linear-gradient(145deg, #211810, #16100b);
  border: 1px solid var(--line-hi);
  border-radius: 16px;
  padding: 26px 28px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 20px 50px rgba(0,0,0,.45);
}}
.hero::after {{
  content: "";
  position: absolute; inset: -40% -20% auto auto; width: 420px; height: 420px;
  background: radial-gradient(circle, rgba(244,201,119,.14), transparent 65%);
  pointer-events: none;
}}
.hero-tag {{
  display: inline-flex; align-items: center; gap: 8px;
  font-size: 12px; color: var(--gold); background: rgba(244,201,119,.1);
  border: 1px solid rgba(244,201,119,.3); border-radius: 99px; padding: 3px 12px;
  margin-bottom: 12px;
}}
.hero h1 {{ margin: 0 0 10px; font-size: 27px; color: var(--gold2); line-height: 1.3; }}
.hero .lead {{ margin: 0 0 16px; font-size: 15px; color: #dfd2be; max-width: 960px; }}
.hero-meta {{
  display: flex; flex-wrap: wrap; gap: 10px 18px; font-size: 12.5px; color: var(--muted);
  border-top: 1px solid rgba(255,255,255,.07); padding-top: 12px;
}}
.hero-meta span b {{ color: var(--gold); }}

/* KPI cards */
.kpi-grid {{
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-top: 18px;
}}
@media (max-width: 860px) {{ .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
.kpi {{
  background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px;
}}
.kpi .k-label {{ font-size: 12px; color: var(--muted); }}
.kpi .k-val {{ font-size: 26px; font-weight: 800; color: var(--gold2); margin: 4px 0 2px; letter-spacing: -.5px; }}
.kpi .k-val.bad {{ color: var(--red); }}
.kpi .k-val.good {{ color: var(--green); }}
.kpi .k-sub {{ font-size: 12px; color: var(--dim); line-height: 1.45; }}

/* Section */
section {{ margin-top: 38px; scroll-margin-top: 68px; }}
.sec-head {{
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  border-bottom: 1px solid var(--line); padding-bottom: 8px; margin-bottom: 16px;
}}
.sec-head h2 {{ margin: 0; font-size: 21px; color: var(--gold); display: flex; align-items: center; gap: 10px; }}
.sec-num {{
  display: inline-grid; place-items: center; width: 26px; height: 26px; border-radius: 8px;
  background: linear-gradient(135deg, #c68d38, #f4c977); color: #161008; font-size: 13px; font-weight: 800;
}}
.sec-head .sec-sub {{ font-size: 13px; color: var(--muted); }}

/* Tables */
.tbl-wrap {{ overflow-x: auto; border: 1px solid var(--line); border-radius: 12px; background: var(--card); }}
table {{ border-collapse: collapse; width: 100%; font-size: 13.5px; }}
th, td {{ padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,.06); text-align: left; vertical-align: top; }}
th {{ background: #261d14; color: var(--gold); font-weight: 700; white-space: nowrap; }}
tr:last-child td {{ border-bottom: none; }}
tr:hover td {{ background: rgba(244,201,119,.03); }}

/* Badges */
.badge {{
  display: inline-block; font-size: 11.5px; font-weight: 700; padding: 2px 8px; border-radius: 99px;
  vertical-align: middle; white-space: nowrap;
}}
.b-rec {{ background: rgba(90,208,139,.16); color: #7aeaa7; border: 1px solid rgba(90,208,139,.4); }}
.b-warn {{ background: rgba(242,109,97,.16); color: #ff988e; border: 1px solid rgba(242,109,97,.4); }}
.b-info {{ background: rgba(110,181,255,.16); color: #9bceff; border: 1px solid rgba(110,181,255,.35); }}
.b-gold {{ background: rgba(244,201,119,.16); color: var(--gold2); border: 1px solid rgba(244,201,119,.4); }}
.b-zero {{ background: rgba(90,208,139,.18); color: #8af0b4; border: 1px solid rgba(90,208,139,.45); }}

/* Issue cards */
.issue {{
  background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 20px 22px; margin-bottom: 18px;
}}
.issue-top {{
  display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  margin-bottom: 12px;
}}
.issue h3 {{ margin: 0; font-size: 17.5px; color: var(--gold2); }}
.issue .pain {{
  background: rgba(242,109,97,.09); border-left: 3px solid var(--red);
  padding: 9px 13px; border-radius: 0 8px 8px 0; font-size: 13.5px; color: #f0d2cd; margin-bottom: 14px;
}}
.issue .pain b {{ color: #ff9d94; }}
.opt-grid {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px;
}}
.opt {{
  background: var(--bg2); border: 1px solid var(--line); border-radius: 11px; padding: 13px 14px;
  display: flex; flex-direction: column; gap: 6px; transition: .18s;
}}
.opt.rec {{
  background: linear-gradient(160deg, rgba(90,208,139,.09), rgba(244,201,119,.06));
  border-color: rgba(90,208,139,.55);
  box-shadow: 0 0 0 1px rgba(90,208,139,.18) inset;
}}
.opt-title {{ font-weight: 700; font-size: 14px; color: var(--gold2); display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
.opt-body {{ font-size: 13px; color: #d8cbb6; }}
.opt-foot {{ margin-top: auto; padding-top: 6px; font-size: 12px; color: var(--muted); border-top: 1px dashed rgba(255,255,255,.08); }}

/* Flow SVG container */
.flow-box {{
  background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 18px; margin-top: 16px; overflow-x: auto;
}}

/* Math calculator widget */
.calc-box {{
  margin-top: 14px; background: #14100b; border: 1px solid var(--line-hi); border-radius: 12px;
  padding: 14px 16px;
}}
.calc-head {{ display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; margin-bottom: 10px; }}
.calc-head b {{ color: var(--gold); font-size: 14px; }}
.calc-controls {{ display: flex; flex-wrap: wrap; gap: 16px; align-items: center; font-size: 13px; color: var(--muted); }}
.calc-controls input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
.calc-res {{
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 12px;
}}
@media (max-width: 720px) {{ .calc-res {{ grid-template-columns: 1fr; }} }}
.calc-tile {{
  background: var(--card2); border: 1px solid var(--line); border-radius: 9px; padding: 10px 12px;
}}
.calc-tile .ct-t {{ font-size: 12px; color: var(--muted); }}
.calc-tile .ct-v {{ font-size: 20px; font-weight: 800; color: var(--gold2); margin: 2px 0; }}
.calc-tile .ct-v.danger {{ color: var(--red); }}
.calc-tile .ct-v.ok {{ color: var(--green); }}
.calc-tile .ct-s {{ font-size: 11.5px; color: var(--dim); }}

/* Interactive Foil Card Studio */
.studio {{
  display: grid; grid-template-columns: 360px 1fr; gap: 22px;
  background: var(--card); border: 1px solid var(--line-hi); border-radius: 16px; padding: 22px;
  align-items: center;
}}
@media (max-width: 900px) {{ .studio {{ grid-template-columns: 1fr; }} }}
.stage {{
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  min-height: 440px; perspective: 1000px;
  background: radial-gradient(circle at 50% 45%, rgba(244,201,119,.12), rgba(10,8,6,.8) 70%);
  border-radius: 14px; border: 1px solid var(--line); padding: 20px; position: relative;
}}
.card-3d {{
  width: 248px; height: 356px; border-radius: 16px; position: relative;
  transform-style: preserve-3d; transition: transform .12s ease-out, box-shadow .2s;
  box-shadow: 0 22px 45px rgba(0,0,0,.65);
  cursor: grab; user-select: none; overflow: hidden;
  border: 2px solid #725530; background: #1a130d;
}}
.card-3d.is-foil {{
  border-color: #f4cf82;
  box-shadow: 0 22px 50px rgba(244,195,95,.25), 0 0 24px rgba(244,195,95,.22);
}}
.card-3d.is-lv7 {{
  border: 3px solid #ff7a52;
  box-shadow: 0 22px 55px rgba(255,95,60,.34), 0 0 28px rgba(255,190,90,.28);
}}
.card-3d img.art {{
  width: 100%; height: 100%; object-fit: cover; display: block;
}}
.foil-layer {{
  position: absolute; inset: 0; pointer-events: none; opacity: 0; transition: opacity .25s;
  mix-blend-mode: color-dodge;
  background:
    repeating-linear-gradient(125deg,
      rgba(255,80,140,.25) 0%, rgba(255,210,80,.28) 14%, rgba(70,255,190,.25) 28%,
      rgba(80,180,255,.28) 42%, rgba(200,110,255,.25) 56%, rgba(255,80,140,.25) 70%),
    radial-gradient(circle at var(--mx, 50%) var(--my, 50%), rgba(255,255,255,.65), transparent 55%);
  background-size: 220% 220%, 100% 100%;
  background-position: var(--bgx, 50%) var(--bgy, 50%), center;
}}
.card-3d.is-foil .foil-layer, .card-3d.is-lv7 .foil-layer {{ opacity: .82; }}
.glare-layer {{
  position: absolute; inset: 0; pointer-events: none; opacity: 0;
  background: radial-gradient(circle at var(--mx, 50%) var(--my, 50%), rgba(255,250,235,.55), transparent 48%);
  mix-blend-mode: overlay;
}}
.card-3d.is-foil .glare-layer, .card-3d.is-lv7 .glare-layer {{ opacity: .9; }}

.lv7-overlay {{
  position: absolute; inset: 0; pointer-events: none; display: none;
  flex-direction: column; justify-content: space-between; padding: 12px;
  background: linear-gradient(180deg, rgba(0,0,0,.55) 0%, transparent 26%, transparent 62%, rgba(12,8,5,.88) 100%);
}}
.card-3d.is-lv7 .lv7-overlay {{ display: flex; }}
.lv7-top {{ display: flex; justify-content: space-between; align-items: center; }}
.serial-stamp {{
  font-family: "Consolas", "Courier New", monospace; font-weight: 800; font-size: 13px;
  color: #ffe8a6; background: linear-gradient(135deg, rgba(38,20,10,.9), rgba(90,46,16,.9));
  border: 1px solid #f7c56a; padding: 2px 8px; border-radius: 6px; letter-spacing: 1px;
  text-shadow: 0 1px 4px rgba(0,0,0,.8);
}}
.first-stamp {{
  font-size: 10.5px; font-weight: 800; color: #191007;
  background: linear-gradient(135deg, #ffd778, #f29d38);
  padding: 2px 7px; border-radius: 5px; letter-spacing: .5px;
  box-shadow: 0 2px 8px rgba(242,157,56,.45);
}}
.sig-plate {{
  border-top: 1px solid rgba(255,215,130,.35); padding-top: 8px;
  display: flex; flex-direction: column; align-items: flex-end;
}}
.sig-to {{ font-size: 10px; color: rgba(255,226,170,.75); letter-spacing: .8px; text-transform: uppercase; }}
.sig-name {{
  color: #fff3cf; text-shadow: 0 2px 10px rgba(255,195,80,.65), 0 1px 2px #000;
  line-height: 1.15; transition: .15s;
}}
.sig-s1 {{ font-family: "Segoe Script", "Brush Script MT", "KaiTi", cursive; font-style: italic; }}
.sig-s2 {{ font-family: "Georgia", "Times New Roman", serif; font-weight: 700; letter-spacing: 2px; }}
.sig-s3 {{ font-family: "Microsoft YaHei", sans-serif; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; }}

/* Pack rip animation */
.card-3d.ripping {{
  animation: hitShake .55s ease-in-out;
}}
@keyframes hitShake {{
  0% {{ transform: scale(.86) rotateY(180deg); filter: brightness(2.2); }}
  45% {{ transform: scale(1.06) rotateY(15deg); filter: brightness(1.6); }}
  70% {{ transform: scale(1.03) rotateY(-8deg); filter: brightness(1.25); }}
  100% {{ transform: scale(1) rotateY(0deg); filter: brightness(1); }}
}}
.hit-flash {{
  position: absolute; top: 12px; left: 50%; transform: translateX(-50%);
  background: linear-gradient(135deg, #ff6c47, #ffd26a); color: #190d05;
  font-size: 12px; font-weight: 900; padding: 4px 12px; border-radius: 99px;
  opacity: 0; pointer-events: none; transition: opacity .25s; letter-spacing: .8px;
  box-shadow: 0 6px 20px rgba(255,140,60,.55);
}}
.hit-flash.show {{ opacity: 1; }}

.ctrl-group {{ display: flex; flex-direction: column; gap: 13px; }}
.ctrl-row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
.ctrl-label {{ width: 92px; font-size: 13px; color: var(--muted); flex-shrink: 0; }}
.btn {{
  background: var(--card2); color: var(--text); border: 1px solid var(--line-hi);
  padding: 6px 12px; border-radius: 8px; font-size: 13px; cursor: pointer; transition: .15s;
}}
.btn:hover {{ background: #312418; color: var(--gold2); }}
.btn.active {{
  background: linear-gradient(135deg, #c68d38, #f4c977); color: #191208; font-weight: 700; border-color: #ffd88a;
}}
.btn.hit-btn {{
  background: linear-gradient(135deg, #d84b37, #f4a442); color: #1a0c05; font-weight: 800; border: none;
  padding: 8px 16px;
}}
.inp {{
  background: #120e0a; color: var(--gold2); border: 1px solid var(--line-hi);
  border-radius: 8px; padding: 6px 10px; font-size: 13px; width: 170px;
}}

/* Mockup gallery */
.gallery {{
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 18px;
}}
@media (max-width: 860px) {{ .gallery {{ grid-template-columns: 1fr; }} }}
.gal-card {{
  background: var(--card); border: 1px solid var(--line); border-radius: 12px; overflow: hidden;
  display: flex; flex-direction: column;
}}
.gal-card img {{
  width: 100%; height: 260px; object-fit: contain; background: #100c09; cursor: zoom-in; display: block;
}}
.gal-card .cap {{ padding: 10px 12px; border-top: 1px solid var(--line); }}
.gal-card .cap b {{ display: block; color: var(--gold); font-size: 13.5px; margin-bottom: 3px; }}
.gal-card .cap span {{ font-size: 12px; color: var(--muted); }}

/* Code truth cards */
.code-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
@media (max-width: 860px) {{ .code-grid {{ grid-template-columns: 1fr; }} }}
.code-card {{
  background: var(--card); border: 1px solid rgba(90,208,139,.35); border-radius: 12px; padding: 16px;
}}
.code-card h4 {{ margin: 0 0 6px; color: var(--green); font-size: 15px; }}
.code-card .file {{ font-family: Consolas, monospace; font-size: 12px; color: var(--gold); background: #14100b; padding: 3px 7px; border-radius: 5px; display: inline-block; margin-bottom: 8px; word-break: break-all; }}
.code-card p {{ margin: 0; font-size: 13px; color: #dacdb8; }}

/* Decision panel */
.dec-panel {{
  background: linear-gradient(160deg, #1f1710, #15100b);
  border: 1px solid var(--line-hi); border-radius: 16px; padding: 22px;
}}
.dec-item {{
  padding: 12px 0; border-bottom: 1px dashed rgba(255,255,255,.09);
}}
.dec-item:last-of-type {{ border-bottom: none; }}
.dec-q {{ font-weight: 700; color: var(--gold2); font-size: 14.5px; margin-bottom: 8px; }}
.dec-opts {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.dec-opt {{
  display: inline-flex; align-items: center; gap: 6px;
  background: #14100b; border: 1px solid var(--line); border-radius: 9px;
  padding: 7px 12px; font-size: 13px; color: var(--text); cursor: pointer; transition: .15s;
}}
.dec-opt:has(input:checked) {{
  background: rgba(90,208,139,.14); border-color: var(--green); color: #eafff2; font-weight: 600;
}}
.dec-opt input {{ accent-color: var(--green); margin: 0; }}
.dec-out {{
  margin-top: 16px; background: #100c08; border: 1px solid var(--line-hi); border-radius: 10px;
  padding: 12px 14px; font-family: Consolas, "Microsoft YaHei", monospace; font-size: 13px; color: var(--gold2);
  white-space: pre-wrap;
}}
.dec-actions {{ display: flex; align-items: center; gap: 12px; margin-top: 12px; flex-wrap: wrap; }}
.copy-tip {{ font-size: 12.5px; color: var(--green); opacity: 0; transition: opacity .25s; }}
.copy-tip.show {{ opacity: 1; }}

/* Lightbox */
.lightbox {{
  position: fixed; inset: 0; z-index: 200; background: rgba(0,0,0,.88);
  display: none; align-items: center; justify-content: center; padding: 20px; cursor: zoom-out;
}}
.lightbox.open {{ display: flex; }}
.lightbox img {{ max-width: 94vw; max-height: 92vh; border-radius: 10px; border: 1px solid var(--line-hi); }}

code {{ background: #261d14; padding: 1px 5px; border-radius: 4px; color: #ffd9a0; font-family: Consolas, monospace; font-size: 12.5px; }}
.note {{ font-size: 12.5px; color: var(--muted); margin-top: 8px; }}
</style>
</head>
<body>

<nav class="topnav">
  <div class="topnav-inner">
    <div class="brand">
      <span class="pill">v2 调研优化</span>
      <span>X3 圣诞｜集卡册 × 纪念卡 · 球星卡化讨论页</span>
    </div>
    <div class="nav-links">
      <a href="#s1">① 总览与闭环</a>
      <a href="#s2">② 五大优化议题</a>
      <a href="#s3">③ 交互工艺预览</a>
      <a href="#s4">④ 源码实查红利</a>
      <a href="#s5">⑤ 分包与数值</a>
      <a href="#s6" class="cta">⑥ 一键拍板</a>
    </div>
  </div>
</nav>

<div class="wrap">

  <!-- HERO -->
  <header class="hero">
    <div class="hero-tag">2026-11-23 调研更新 · 单文件自包含版 · 零代码修改（只读查证）</div>
    <h1>集卡册 × 纪念卡「球星卡化」v2：用黑五真数据 + 竞品标杆 + 源码红利补齐闭环</h1>
    <p class="lead">
      沿用你 11-18 已拍的方向（<b>集卡册「开、集」打通纪念卡「养、晒」</b>；<b>不做 /10 /50 限量分档</b>，排名只用 <code>No.007</code> 编号体现；在现有卡面加工艺 + 玩家签名）。
      本轮深挖补上了原 v1 方案里 <b>5 个体验/变现缺口</b>，并实查 X3 源码把之前标为「未核风险」的 3 个卡点直接解锁：<b>可做真全球编号、全零 proto 走热更+DLC、v1 程序压到 ~1 人天</b>。
    </p>
    <div class="hero-meta">
      <span><b>数据真源：</b>黑五集卡册 72h 回归（11-16~11-19 UTC）</span>
      <span><b>竞品参照：</b>Topps BUNT / Panini Hobby Box / Pokémon TCG Pocket / Monopoly GO / State of Survival</span>
      <span><b>源码实查：</b><code>local/df-20261118</code>（ShopCardGallery / MemorialCard / ACRedisKeys）</span>
      <span><b>新耦合：</b>11-23 已合 dev 续册 <code>!6067</code> + 11-19 圣诞封包提前至 12-09 / 12-16</span>
    </div>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="k-label">黑五 72h 现金收入结构</div>
        <div class="k-val bad">77.2% 靠超R</div>
        <div class="k-sub">现金 $4,970.51；<b>中R付费率仅 8.8%</b>、小R 4.3% → 必须靠 Hobby Box 整盒保底拉中R破冰</div>
      </div>
      <div class="kpi">
        <div class="k-label">头部毕业速度（72h）</div>
        <div class="k-val bad">70.4% 已全齐</div>
        <div class="k-sub">117 人集齐 54 张；现金 D0 $2,232 → D2 $1,190（-47%）→ 头部急需闪卡 + LV7 编号承接</div>
      </div>
      <div class="kpi">
        <div class="k-label">黑五重复卡与鉴赏星库存</div>
        <div class="k-val">19,047 张</div>
        <div class="k-sub">回收出 49,497 鉴赏星，<b>38% 还没花掉</b>；另有 <b>238 个自选箱（143人）压包未用</b></div>
      </div>
      <div class="kpi">
        <div class="k-label">源码实查技术结论</div>
        <div class="k-val good">零整包 · 真全球号</div>
        <div class="k-sub">共享 Redis 发号现成 + <code>[BsonModel]</code> 零 proto 热更范式现成 + <code>SupplementCard</code> 现成</div>
      </div>
    </div>
  </header>

  <!-- SECTION 1: 总览与闭环 -->
  <section id="s1">
    <div class="sec-head">
      <h2><span class="sec-num">1</span>v1 → v2 核心升级对照 & 闭环流向</h2>
      <span class="sec-sub">所有优化点都直接对着黑五真实数据痛点，不为了加系统而加系统</span>
    </div>

    <div class="tbl-wrap">
      <table>
        <thead>
          <tr>
            <th style="width:15%">模块</th>
            <th style="width:26%">黑五真数据 / 新增变化</th>
            <th style="width:25%">v1 原方案（11-18）</th>
            <th style="width:34%">v2 优化提案（11-23）</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>闪卡获取与重复卡</b></td>
            <td>回收 19,047 张重复卡；3 张 6★ 拥有率仅 5.4%–7.1%</td>
            <td>仅靠开包 3–5% 随机摇出 54 张闪卡，全齐才给 LV7 <span class="badge b-warn">6★末段卡死</span></td>
            <td><b>开包直出闪卡 + 重复卡/鉴赏星镀闪 + 6 章分章闪齐奖 + 限量镀闪券兜底 6★</b> <span class="badge b-rec">推荐</span></td>
          </tr>
          <tr>
            <td><b>整盒礼包（Hobby Box）</b></td>
            <td>中R 付费率仅 8.8%；238 个自选箱压包未用</td>
            <td>9 普通箱 + 1 高档箱（普通打包，缺 Hit 感）</td>
            <td>照真实 Hobby Box 做 <b>Box Topper</b>：随盒固定赠 <b>1 张保底未拥有新卡</b>（复用 <code>SupplementCard</code> 零代码）+ <b>1 张纪念卡</b></td>
          </tr>
          <tr>
            <td><b>装逼闭环 & 仪式感</b></td>
            <td>用户 11-18 关切「编号怎么装逼、在哪能看」</td>
            <td>仅详情页名录 + 聊天分享；珍藏卡位推到「以后」</td>
            <td>v1.5 提前加：<b>拆包闪卡 Hit 停顿揭示</b> + <b>LV7 定妆一键晒卡弹窗</b> + <b>前 10 全服走马灯</b></td>
          </tr>
          <tr>
            <td><b>卡面工艺</b></td>
            <td>用户 11-18 定：不做多少编、不重画、看球星卡工艺</td>
            <td>仅写「TA 做折射材质」</td>
            <td><b>1 张人物 Alpha 遮罩 + 陀螺仪背景折光 Shader</b> 复用全卡；叠烫金 <code>No.007</code> + 玩家签名样式 + 首发钢印 <code>2026.12·1ST</code></td>
          </tr>
          <tr>
            <td><b>与续册 <code>!6067</code> 关系</b></td>
            <td>11-23 刚合 dev「续册 3 轮（集齐清空重来）」</td>
            <td>11-18 时还没有续册</td>
            <td>明确三选一：推荐<b>圣诞册关续册（单走闪卡层）</b>；或备选「首轮毕业进续册开闪卡」</td>
          </tr>
          <tr>
            <td><b>技术底座 & 上线</b></td>
            <td>11-19 圣诞第 3 包提前至 12-16</td>
            <td>标注「跨服计数未核、改存档/协议风险」</td>
            <td>源码实锤：<b>共享 Redis 发真全球号</b> + <b>BSON 零 proto 免整包</b> + <b>v1 压至 ~1 人天</b> <span class="badge b-zero">风险已拆</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 纯 SVG 闭环流向图 -->
    <div class="flow-box">
      <div style="font-size:13px;color:var(--gold);font-weight:700;margin-bottom:10px;">集卡册 × 纪念卡球星卡化 · 双轨闭环流向（大众养 LV1~6 · 头部追闪卡冲 LV7 全球编号）</div>
      <svg viewBox="0 0 1120 270" width="100%" style="min-width:860px;display:block">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#d9a85a"/>
          </marker>
          <marker id="arrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#5ad08b"/>
          </marker>
          <linearGradient id="gGold" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#362614"/><stop offset="100%" stop-color="#22170d"/>
          </linearGradient>
          <linearGradient id="gLv7" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#4e1d15"/><stop offset="100%" stop-color="#2a150c"/>
          </linearGradient>
        </defs>
        <!-- 背景轨道标签 -->
        <rect x="8" y="10" width="1104" height="118" rx="12" fill="rgba(244,201,119,.04)" stroke="#3e2f1f" stroke-dasharray="5 4"/>
        <text x="22" y="30" fill="#b4a48d" font-size="12" font-weight="700">广度线（大众 / 中低R）：v1 12-09 落地 · 解决「卡张数 + 8.8% 中R付费低」</text>

        <rect x="8" y="140" width="1104" height="122" rx="12" fill="rgba(255,115,80,.05)" stroke="#5c3322" stroke-dasharray="5 4"/>
        <text x="22" y="160" fill="#ffae92" font-size="12" font-weight="700">深度线（头部 / 超R）：v1.5 12-16/23 落地 · 解决「70.4% 毕业后停买 + 19,047 张重复卡无高阶去处」</text>

        <!-- 上排节点 -->
        <rect x="26" y="44" width="215" height="70" rx="10" fill="url(#gGold)" stroke="#8c6838"/>
        <text x="133" y="69" fill="#ffe5ad" font-size="13.5" font-weight="700" text-anchor="middle">开卡包 + 新藏品保底(N=10)</text>
        <text x="133" y="90" fill="#b4a48d" font-size="11.5" text-anchor="middle">Hobby Box 整盒保底1新卡+赠1纪念卡</text>
        <text x="133" y="106" fill="#5ad08b" font-size="11" text-anchor="middle">复用 SupplementCard · 零代码</text>

        <line x1="241" y1="79" x2="292" y2="79" stroke="#d9a85a" stroke-width="2" marker-end="url(#arr)"/>

        <rect x="298" y="44" width="235" height="70" rx="10" fill="url(#gGold)" stroke="#8c6838"/>
        <text x="415" y="69" fill="#ffe5ad" font-size="13.5" font-weight="700" text-anchor="middle">6 章子集 &amp; 54 张普卡全齐</text>
        <text x="415" y="90" fill="#b4a48d" font-size="11.5" text-anchor="middle">每章奖 1~3 张纪念卡 / 全齐奖 ~20 张</text>
        <text x="415" y="106" fill="#d9a85a" font-size="11" text-anchor="middle">自选箱加「可补齐第X章」红点提示</text>

        <line x1="533" y1="79" x2="584" y2="79" stroke="#d9a85a" stroke-width="2" marker-end="url(#arr)"/>

        <rect x="590" y="44" width="225" height="70" rx="10" fill="url(#gGold)" stroke="#8c6838"/>
        <text x="702" y="69" fill="#ffe5ad" font-size="13.5" font-weight="700" text-anchor="middle">纪念卡升级 LV1 → LV6</text>
        <text x="702" y="90" fill="#b4a48d" font-size="11.5" text-anchor="middle">星商店限购鉴赏星换纪念卡补缺</text>
        <text x="702" y="106" fill="#b4a48d" font-size="11" text-anchor="middle">解锁回忆 1/2 + 第二卡面 + 两条动态</text>

        <line x1="815" y1="79" x2="866" y2="79" stroke="#5ad08b" stroke-width="2" marker-end="url(#arrG)"/>

        <rect x="872" y="44" width="224" height="70" rx="10" fill="#18231a" stroke="#5ad08b"/>
        <text x="984" y="69" fill="#8af0b4" font-size="13.5" font-weight="700" text-anchor="middle">大众留存 &amp; 中R 破冰</text>
        <text x="984" y="90" fill="#c7e5d2" font-size="11.5" text-anchor="middle">集完第 1 章就能让纪念卡升级</text>
        <text x="984" y="106" fill="#c7e5d2" font-size="11" text-anchor="middle">钻石消耗 + $9.99/$19.99 整盒转化</text>

        <!-- 下排节点 -->
        <rect x="26" y="174" width="235" height="74" rx="10" fill="url(#gGold)" stroke="#c77d48"/>
        <text x="143" y="198" fill="#ffd99a" font-size="13.5" font-weight="700" text-anchor="middle">双路径拿「闪卡平行版」</text>
        <text x="143" y="218" fill="#d4bfa3" font-size="11.5" text-anchor="middle">① 开包 3~5% 直出闪卡(带Hit停顿揭示)</text>
        <text x="143" y="236" fill="#7aeaa7" font-size="11.5" text-anchor="middle">② 多余同名卡 + 鉴赏星直接「镀闪」</text>

        <line x1="261" y1="211" x2="310" y2="211" stroke="#d9a85a" stroke-width="2" marker-end="url(#arr)"/>

        <rect x="316" y="174" width="245" height="74" rx="10" fill="url(#gGold)" stroke="#c77d48"/>
        <text x="438" y="198" fill="#ffd99a" font-size="13.5" font-weight="700" text-anchor="middle">6 章分章闪齐 + 镀闪券兜底</text>
        <text x="438" y="218" fill="#d4bfa3" font-size="11.5" text-anchor="middle">每闪齐 1 章先领纪念卡 + 章闪框</text>
        <text x="438" y="236" fill="#d4bfa3" font-size="11.5" text-anchor="middle">最后 1~3 张 6★ 可用星店/整盒镀闪券</text>

        <line x1="561" y1="211" x2="610" y2="211" stroke="#d9a85a" stroke-width="2" marker-end="url(#arr)"/>

        <rect x="616" y="174" width="230" height="74" rx="10" fill="url(#gLv7)" stroke="#f26d61" stroke-width="1.5"/>
        <text x="731" y="198" fill="#ffd4a3" font-size="13.5" font-weight="700" text-anchor="middle">唯一解锁：纪念卡 LV7</text>
        <text x="731" y="218" fill="#f3c7ba" font-size="11.5" text-anchor="middle">不直接卖 · Redis 发真全球号 No.001</text>
        <text x="731" y="236" fill="#f3c7ba" font-size="11.5" text-anchor="middle">陀螺仪折光 + 玩家签名 + 2026.12·1ST</text>

        <line x1="846" y1="211" x2="890" y2="211" stroke="#f26d61" stroke-width="2" marker-end="url(#arr)"/>

        <rect x="896" y="174" width="200" height="74" rx="10" fill="url(#gLv7)" stroke="#f4c977"/>
        <text x="996" y="198" fill="#ffe5ad" font-size="13.5" font-weight="700" text-anchor="middle">当场炫耀闭环</text>
        <text x="996" y="218" fill="#ebd3c0" font-size="11.5" text-anchor="middle">LV7 定妆签字 + 一键晒聊天</text>
        <text x="996" y="236" fill="#ebd3c0" font-size="11.5" text-anchor="middle">前 10 全服走马灯 + 详情页名录</text>
      </svg>
    </div>
  </section>

  <!-- SECTION 2: 五大优化议题 -->
  <section id="s2">
    <div class="sec-head">
      <h2><span class="sec-num">2</span>五大优化议题（全选项对比 + 竞品原版做法 + 推荐）</h2>
      <span class="sec-sub">每个议题都把竞品原样列成独立选项，不藏方案</span>
    </div>

    <!-- 议题 1 -->
    <div class="issue">
      <div class="issue-top">
        <h3>议题 1｜闪卡获取路径 & 重复卡消化（解决 6★ 闪卡末段卡死）</h3>
        <span class="badge b-warn">最关键数值/体验修复</span>
      </div>
      <div class="pain">
        <b>为什么原 v1 有硬伤：</b>黑五 3 张 6★ 拥有率仅 5.4%–7.1%；若 54 张闪卡<b>只能靠开包 3–5% 随机摇出</b>，受优惠券收集效应（末段缺最后 1 张 6★ 闪卡）影响，期望开包数会冲到上千包，把「冲编号」变成无底洞赌博；同时黑五 72h 回收的 <b>19,047 张重复卡 / 49,497 鉴赏星（38% 闲置）</b>缺少头部消耗出口。
      </div>
      <div class="opt-grid">
        <div class="opt">
          <div class="opt-title">选项 A｜原 v1 纯开包随机 <span class="badge b-warn">卡死风险高</span></div>
          <div class="opt-body">开包 3–5% 随机出闪卡，必须靠摇齐全部 54 张闪卡才能解锁 LV7。</div>
          <div class="opt-foot">优点：开发最简｜缺点：最后 1 张 6★ 闪卡可能花数千美金摇不出；普卡集齐到全闪之间零反馈</div>
        </div>
        <div class="opt">
          <div class="opt-title">选项 B｜SS / TCG Pocket 原版：重复卡熔炼升闪</div>
          <div class="opt-body">照 <b>State of Survival</b>（10 普卡融合金/钻）和 <b>Pokémon TCG Pocket Flair</b>（烧多余同名卡+星尘开闪效）：开包可出闪，同时支持用 N 张同名重复卡 + 鉴赏星直接把普卡镀闪。</div>
          <div class="opt-foot">优点：精准消化 19,047 张重复卡｜缺点：6★ 本身极难出多张同名，高星仍可能卡</div>
        </div>
        <div class="opt">
          <div class="opt-title">选项 C｜Monopoly GO Wild 原版：万能镀闪券</div>
          <div class="opt-body">开包摇闪 + 在高档礼包/星商店限量卖「万能镀闪券」，指定把任意 1 张已有藏品直接点亮成闪版。</div>
          <div class="opt-foot">优点：专治最后 1–3 张 6★ 卡点，付费转化极稳｜缺点：没解决大量 3★/4★ 重复卡的消化</div>
        </div>
        <div class="opt rec">
          <div class="opt-title">选项 D｜B + C + 分章闪齐反馈 <span class="badge b-rec">推荐</span></div>
          <div class="opt-body">① 开包 3–5% 直出闪卡（保拆 Hit 惊喜）<br>② 多余同名卡 + 鉴赏星可给 3★–5★ 镀闪<br>③ <b>每闪齐 1 章先领纪念卡张数 + 章闪框</b><br>④ 星商店 / 整盒限量放「镀闪券」兜底 6★</div>
          <div class="opt-foot">开发增量仅 +1 人天（纯复用扣卡/扣星），把无底洞变成「可控深坑 + 重复卡黑洞」</div>
        </div>
      </div>

      <!-- 数学算账器 -->
      <div class="calc-box">
        <div class="calc-head">
          <b>📐 交互算账：为什么纯随机追 54 张闪卡（含 3 张 6★）会卡死？</b>
          <div class="calc-controls">
            <label>单张闪卡概率：<b id="lblRate" style="color:var(--gold2)">4%</b>
              <input id="rngRate" type="range" min="2" max="10" step="1" value="4">
            </label>
            <label>高档包 6★ 综合出率：<b id="lbl6s" style="color:var(--gold2)">15%</b>
              <input id="rng6s" type="range" min="5" max="25" step="5" value="15">
            </label>
          </div>
        </div>
        <div class="calc-res">
          <div class="calc-tile">
            <div class="ct-t">纯随机摇齐 3 张 6★ 闪卡（期望高档卡张数）</div>
            <div class="ct-v danger" id="outPure">~917 张</div>
            <div class="ct-s" id="outPureSub">按 3 张不同 6★ 优惠券收集公式 H(3)=1.833×(3÷(p6×p闪))，P90 非酋要翻 ~2.2 倍</div>
          </div>
          <div class="calc-tile">
            <div class="ct-t">加上「重复卡镀闪 + 限量 2~3 张镀闪券」后</div>
            <div class="ct-v ok" id="outOpt">~120~180 包可控</div>
            <div class="ct-s">3★–5★靠开包+重复卡/鉴赏星镀闪收齐，最后 1~2 张 6★ 闪卡靠星店/整盒镀闪券明确收尾</div>
          </div>
          <div class="calc-tile">
            <div class="ct-t">对收入与体验的影响</div>
            <div class="ct-v" style="color:var(--gold2)">无非酋弃坑</div>
            <div class="ct-s">既锁住超R $150~$400 深度，又把「绝望骂概率」转成「再买两盒/攒星换镀闪券」</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 议题 2 -->
    <div class="issue">
      <div class="issue-top">
        <h3>议题 2｜整盒礼包（Hobby Box）做成真「盒保底 Hit + Box Topper」，拉中R破冰</h3>
        <span class="badge b-zero">v1 零新代码即可上</span>
      </div>
      <div class="pain">
        <b>为什么原 v1 不够：</b>黑五集卡册<b>中R 付费率只有 8.8%</b>（超R 30.6%），说明中R 不愿为普通概率箱反复掏钱；原方案「9 普通 + 1 高档」只是常规打包。同时黑五有 <b>238 个自选宝箱（143 人）压在包里没用</b>。
      </div>
      <div class="opt-grid">
        <div class="opt">
          <div class="opt-title">选项 A｜原 v1 普通打包</div>
          <div class="opt-body">9 普通箱 + 1 高档箱打包卖，纯概率，无盒保底。</div>
          <div class="opt-foot">玩家体感＝「常规多买多送礼包」，缺少球星卡 Hobby Box 的确定性诱惑</div>
        </div>
        <div class="opt rec">
          <div class="opt-title">选项 B｜Topps/Panini Hobby Box 原版：Box Topper <span class="badge b-rec">v1 推荐</span></div>
          <div class="opt-body">中R 舒适区整盒（$9.99 / $19.99）随盒固定附赠 <b>Box Topper</b> = <b>1 张保底未拥有新藏品</b>（走现成 <code>SupplementCard</code> 配表，零代码）+ <b>1 张本期纪念卡</b>。顺手给自选箱入口加「可补齐第 X 章」提醒。</div>
          <div class="opt-foot">零程序成本，中R 买一盒就能看到「必出新卡 + 纪念卡推进」，直接破 8.8% 僵局</div>
        </div>
        <div class="opt">
          <div class="opt-title">选项 C｜Monopoly GO Sticker Boom 限时狂欢窗</div>
          <div class="opt-body">每周末/节日高潮日开 2~4 小时「拆包多出卡 / 闪卡概率翻倍」限时窗口，诱导玩家平日囤包、周末冲盒。</div>
          <div class="opt-foot">适合放在 v1.5 或圣诞中后段做波峰运营，与选项 B 不冲突，可叠加</div>
        </div>
      </div>
    </div>

    <!-- 议题 3 -->
    <div class="issue">
      <div class="issue-top">
        <h3>议题 3｜补全「装逼闭环」：拆包 Hit 揭示 + LV7 定妆一键晒卡弹窗</h3>
        <span class="badge b-gold">直击 11-18「编号怎么装逼」</span>
      </div>
      <div class="pain">
        <b>为什么原 v1 不够：</b>原方案只留了详情页名录（别人点进来看，太被动），且没做拆出闪卡那一秒的情绪爆发。没有外部交易时，<b>「拆包心跳」+「拿号当场晒出来」</b>就是球星卡价值感的一半。
      </div>
      <div class="opt-grid">
        <div class="opt">
          <div class="opt-title">选项 A｜原 v1 仅名录 + 分享入口</div>
          <div class="opt-body">详情页放前 10 名录 + 聊天分享按钮，珍藏卡展示位放「以后」。</div>
          <div class="opt-foot">曝光太被动，拿到 No.003 的瞬间缺少「全场焦点」仪式感</div>
        </div>
        <div class="opt rec">
          <div class="opt-title">选项 B｜拆包 Hit 揭示 + 定妆一键晒卡 + 前 10 走马灯 <span class="badge b-rec">v1.5 推荐</span></div>
          <div class="opt-body">① <b>开包 Hit 揭示</b>：摇出闪卡/6★ 时卡背异色流光 + 短停顿 + 音效（<code>UICardPackFestival</code> ~1d）<br>② <b>LV7 编号定妆弹窗</b>：升满 LV7 当场弹出「No.xxx + 选签名样式 + 一键晒联盟/世界聊天」<br>③ <b>前 10 走马灯</b>：全球/大区前 10 名升满自动播报</div>
          <div class="opt-foot">代码增量小（全复用现有聊天分享与走马灯），把冲刺 No.001 的装逼爽感拉满</div>
        </div>
        <div class="opt">
          <div class="opt-title">选项 C｜Pokémon TCG Pocket 完整展示板 + 互赞</div>
          <div class="opt-body">个人信息页多卡展示板 + 社区互赞每日领商店券。</div>
          <div class="opt-foot">社交留存极好但 UI/服务端新模块较重，建议排进 v2 延续</div>
        </div>
      </div>
    </div>

    <!-- 议题 4 -->
    <div class="issue">
      <div class="issue-top">
        <h3>议题 4｜卡面工艺：1 套「人物遮罩 + 陀螺仪背景折光」通吃全卡，不堆料不重画</h3>
        <span class="badge b-info">对齐 11-18 已定口径</span>
      </div>
      <div class="opt-grid">
        <div class="opt">
          <div class="opt-title">已否方向（11-18 确认不做）</div>
          <div class="opt-body"><s>1/1 彩虹、/10 黑金、/50 金限量边框分档</s>、<s>卡飞出视频演出</s>、<s>全套重画</s>。</div>
          <div class="opt-foot">用户 11-18 明确：不做多少编、不靠元素堆料，只在现有卡上用工艺出质感</div>
        </div>
        <div class="opt rec">
          <div class="opt-title">工艺方案｜Refractor 背景折光 + 烫金编号 + 签名 + 首发钢印 <span class="badge b-rec">推荐</span></div>
          <div class="opt-body">① <b>背景折光、人物不折光</b>：现有立绘抠 1 张人物 Alpha 遮罩 + TA 写 1 个陀螺仪折射 Shader（无陀螺仪走慢速扫光），<b>1 套工艺通吃 54 闪卡 + LV7</b><br>② <b>LV7 单一质变</b>：叠烫金序列号 <code>No.007</code> + 玩家签名样式（3 套字体+字号）+ 首发钢印（带期次日期 <code>2026.12 · 1ST</code>）</div>
          <div class="opt-foot">TA 1 天 + 零重画立绘，手机拿在手里晃一下就能看出和 LV6 的质变（下方可实时交互试玩）</div>
        </div>
      </div>
    </div>

    <!-- 议题 5 -->
    <div class="issue">
      <div class="issue-top">
        <h3>议题 5｜与今日（11-23）刚合 dev 的「续册 3 轮 <code>!6067</code>」如何对齐？</h3>
        <span class="badge b-warn">开工前必拍</span>
      </div>
      <div class="pain">
        <b>现状冲突：</b>今天（11-23）刚合进 dev 的 <code>!6067</code> 做了「集齐 54 张 → 主动清空重来 → 最多 3 轮（重复卡折回收币）」。圣诞集卡册如果同时开续册和闪卡，必须先定清楚两者的关系，避免玩家困惑。
      </div>
      <div class="opt-grid">
        <div class="opt">
          <div class="opt-title">选项 A｜Monopoly GO Prestige 原版：进第 2 轮开闪卡</div>
          <div class="opt-body">首轮收 54 张普卡；毕业后点「开启续册」进入第 2 轮，<b>第 2 轮自动解锁闪卡平行版与 LV7 追卡</b>。</div>
          <div class="opt-foot">优点：刚做的 <code>!6067</code> 续册零浪费｜缺点：首轮开包不能提前摇出闪卡，缺少早期惊喜</div>
        </div>
        <div class="opt rec">
          <div class="opt-title">选项 B｜SS 纪念卡牌原版：圣诞关续册，原地叠闪卡层 <span class="badge b-rec">推荐</span></div>
          <div class="opt-body">圣诞册 <code>PrestigeOpen=0</code>（续册保留给黑五及无闪卡的常规节日册）；圣诞册普卡集齐后<b>不清空</b>，原地往上叠闪卡层（且首轮开包就有机会直接爆闪卡惊喜）→ LV7 编号。</div>
          <div class="opt-foot">逻辑最纯净，和「多余同名普卡直接镀闪」100% 契合（如果清空普卡，镀闪素材反而没了）</div>
        </div>
        <div class="opt">
          <div class="opt-title">选项 C｜双轨并存（续册清普卡，不清闪卡）</div>
          <div class="opt-body">普卡走续册 3 轮反复领资源奖；闪卡进度存在独立 <code>foilCards</code> 集合，续轮时不清空。</div>
          <div class="opt-foot">两边收益都保留，但玩家认知偏复杂（清了一半留一半），镀闪逻辑也要说明</div>
        </div>
      </div>
    </div>
  </section>

  <!-- SECTION 3: 交互工艺预览 + 实机打底效果图 -->
  <section id="s3">
    <div class="sec-head">
      <h2><span class="sec-num">3</span>球星卡工艺实时交互体验 & 原版实机打底效果图</h2>
      <span class="sec-sub">在卡片上移动鼠标模拟手机陀螺仪折光，可切换状态、改玩家签名、体验开包 Hit 揭示</span>
    </div>

    <div class="studio">
      <div class="stage">
        <div id="hitBanner" class="hit-flash">✨ HIT! 闪卡平行版触发 ✨</div>
        <div id="demoCard" class="card-3d is-lv7">
          <img id="cardArt" class="art" src="{img_mem}" alt="卡面预览">
          <div class="foil-layer"></div>
          <div class="glare-layer"></div>
          <div class="lv7-overlay">
            <div class="lv7-top">
              <span class="serial-stamp" id="serialTxt">No.007</span>
              <span class="first-stamp" id="firstStamp">2026.12 · 1ST</span>
            </div>
            <div class="sig-plate">
              <span class="sig-to">SIGNED FOR</span>
              <span class="sig-name sig-s1" id="sigPreview" style="font-size:24px;">Captain Lin</span>
            </div>
          </div>
        </div>
        <div class="note" style="text-align:center;margin-top:12px;">👆 鼠标在卡面滑动模拟陀螺仪倾斜折光（工艺示意，正式 Shader 由 TA 落地）</div>
      </div>

      <div class="ctrl-group">
        <div style="font-size:16px;font-weight:700;color:var(--gold2);">实时调试：感受普通 → 闪卡 → LV7 编号签名卡的单一质变</div>

        <div class="ctrl-row">
          <span class="ctrl-label">卡面状态</span>
          <button class="btn" data-mode="normal">普通卡（LV1~6）</button>
          <button class="btn" data-mode="foil">闪卡平行版（集卡册）</button>
          <button class="btn active" data-mode="lv7">LV7 编号签名卡</button>
        </div>

        <div class="ctrl-row">
          <span class="ctrl-label">预览卡面</span>
          <button class="btn active" data-art="mem">纪念卡 111（海妖）</button>
          <button class="btn" data-art="card">节日藏品卡 c1_1</button>
        </div>

        <div class="ctrl-row">
          <span class="ctrl-label">玩家签名</span>
          <input id="inpSig" class="inp" type="text" value="Captain Lin" maxlength="18" placeholder="输入玩家昵称">
          <input id="inpNo" class="inp" style="width:92px" type="text" value="No.007" maxlength="10" placeholder="编号">
        </div>

        <div class="ctrl-row">
          <span class="ctrl-label">签名样式</span>
          <button class="btn active" data-style="sig-s1">手写花体</button>
          <button class="btn" data-style="sig-s2">典藏衬线</button>
          <button class="btn" data-style="sig-s3">烫金铭文</button>
        </div>

        <div class="ctrl-row">
          <span class="ctrl-label">签名字号</span>
          <input id="rngSize" type="range" min="16" max="32" value="24" style="accent-color:var(--gold)">
          <span id="lblSize" style="font-size:13px;color:var(--gold2)">24px</span>
          <label style="margin-left:14px;font-size:13px;color:var(--muted);cursor:pointer;">
            <input id="chkFirst" type="checkbox" checked style="accent-color:var(--gold)"> 显示首发钢印（首期专享）
          </label>
        </div>

        <div class="ctrl-row" style="margin-top:4px;">
          <span class="ctrl-label">仪式体验</span>
          <button id="btnRip" class="btn hit-btn">⚡ 模拟拆包 Hit 揭示动效</button>
        </div>

        <div class="note">
          注：改名策略待你拍板（推荐：印上卡后<b>锁定升满当时的名字</b>，更有纪念感，且不用每次改名刷全服名录）。
        </div>
      </div>
    </div>

    <div class="gallery">
      <div class="gal-card">
        <img src="{img_m1}" alt="卡册主界面章奖改纪念卡" class="zoomable">
        <div class="cap">
          <b>① 卡册主界面：章奖 / 全齐奖产纪念卡</b>
          <span>底图=黑五节日册真实运行帧 t_15；点击可放大</span>
        </div>
      </div>
      <div class="gal-card">
        <img src="{img_m2}" alt="纪念卡册列表 LV7 编号卡" class="zoomable">
        <div class="cap">
          <b>② 纪念卡册列表：LV7 一眼可辨</b>
          <span>底图=11-09 Unity 实机；编号/签名/首发标；点击可放大</span>
        </div>
      </div>
      <div class="gal-card">
        <img src="{img_m3}" alt="闪卡平行版对比" class="zoomable">
        <div class="cap">
          <b>③ 闪卡平行版：同图 + 折射工艺</b>
          <span>底图=节日藏品 c1_1；正式工艺改为人物遮罩+背景折光</span>
        </div>
      </div>
    </div>
  </section>

  <!-- SECTION 4: 源码实查红利 -->
  <section id="s4">
    <div class="sec-head">
      <h2><span class="sec-num">4</span>X3 源码只读实查：3 大技术红利（原方案风险已拆解）</h2>
      <span class="sec-sub">实查仓：C:\\x3-project @ local/df-20261118，零代码修改</span>
    </div>

    <div class="code-grid">
      <div class="code-card">
        <h4>红利 1｜真·全球编号直接可做</h4>
        <div class="file">ACRedisKeys.cs:10-28</div>
        <p>
          X3 服务端已具备 <b>GameServer ↔ CenterServer 共享 Redis</b>（AC 战场最终榜就是跨服读写 Redis）。
          直接用共享 Redis 原子 <code>INCR</code> 发号 + Hash/ZSet 存前 50 名录，<b>~0.5 人天搞定全球唯一 <code>No.001</code></b>，合服永不撞号。
          <br><span style="color:var(--muted)">（落地前仅需运维核 1 句：线上是全服共用一套 Redis 还是按大区分集群；按大区则加区标。）</span>
        </p>
      </div>
      <div class="code-card">
        <h4>红利 2｜全零 proto，不走整包提审</h4>
        <div class="file">ShopCardGalleryData.cs:27-36<br>MemorialCardData.cs:13-16</div>
        <p>
          黑五手册（<code>itemRewardGot</code>/<code>bpItemRewardGot</code>）已验证 <b><code>[BsonModel]</code> 整包 BSON 下行范式</b>：不改 <code>.proto</code> 字段号、不升 <code>MESSAGE_VERSION</code>，客户端 HybridCLR 热更直读。
          闪卡 <code>foilCards</code>、保底计数 <code>pityNoNewCount</code>、纪念卡签名编号 <code>cardSigns</code> 全走同范式 → <b>老档零迁移，服务端部署 + 客户端 DLC 直接上</b>！
        </p>
      </div>
      <div class="code-card">
        <h4>红利 3｜v1 新卡保底复用现成 API</h4>
        <div class="file">ShopCardGalleryMeta.API.cs:28-80</div>
        <p>
          服务端已有现成的 <code>SupplementCard</code>（从候选列表挑持有量最少的卡发）。
          <b>Hobby Box 整盒保底 1 张新卡</b>直接配表调用（零代码）；<b>连续 N 包新藏品保底</b>只需在 <code>DropCardByQuality</code> 加计数满 N 抽改挑 <code>GetCardNum==0</code>，v1 程序工期从 1.5d 压至 <b>~1 人天</b>。
        </p>
      </div>
    </div>
  </section>

  <!-- SECTION 5: 分包与数值 -->
  <section id="s5">
    <div class="sec-head">
      <h2><span class="sec-num">5</span>圣诞分包节奏（对齐 11-19 排期 v1.13）& 数值初稿</h2>
      <span class="sec-sub">工期按「算法 / 状态 / 接线」三层拆；所有数值均标「建议·待定」</span>
    </div>

    <div class="tbl-wrap" style="margin-bottom:16px;">
      <table>
        <thead>
          <tr>
            <th>批次</th>
            <th>建议封包</th>
            <th>包含内容</th>
            <th>算法</th>
            <th>状态</th>
            <th>接线</th>
            <th>合计（粗估）</th>
            <th>发布方式</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>v1</b></td>
            <td><b>12-09 第 2 包</b><br><span style="font-size:12px;color:var(--muted)">(如急可赶 12-02)</span></td>
            <td>章奖/全齐加纪念卡 + 星商店换纪念卡 + <b>Hobby Box 整盒(复用 SupplementCard 零代码)</b> + 纪念卡 LV7 行 + <b>开包新藏品保底</b> + 自选箱补章提示</td>
            <td>0.25d</td>
            <td>0.25d</td>
            <td>0.5d</td>
            <td><b>程序 ~1d</b><br>+ 配置 1.5d</td>
            <td><span class="badge b-zero">服务端部署 + DLC</span></td>
          </tr>
          <tr>
            <td><b>v1.5</b></td>
            <td><b>12-16 第 3 包</b><br><span style="font-size:12px;color:var(--muted)">(宽裕则 12-23)</span></td>
            <td><b>闪卡平行版</b>（摇闪 + 重复卡/星镀闪 + 分章闪齐 + 镀闪券）+ <b>拆包 Hit 揭示</b> + <b>LV7 全球编号/签名/首发钢印 + 定妆一键晒卡 + 前 10 走马灯</b> + <b>陀螺仪折光 Shader</b></td>
            <td>1.0d</td>
            <td>2.0d</td>
            <td>5.0~6.0d</td>
            <td><b>程序 ~8~9d</b><br>+ TA 1d</td>
            <td><span class="badge b-zero">服务端部署 + DLC</span></td>
          </tr>
          <tr>
            <td><b>v2</b></td>
            <td>后续版本</td>
            <td>个人信息页珍藏卡评级盒展位 + 展示板点赞 + 换装/换场景定制权</td>
            <td>0d</td>
            <td>1.0d</td>
            <td>3.5d</td>
            <td>程序 ~4.5d + 美术</td>
            <td>服务端部署 + DLC</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="tbl-wrap">
      <table>
        <thead>
          <tr>
            <th>数值项（全部建议·待定）</th>
            <th>v2 建议初值</th>
            <th>设计依据</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>每章普卡集齐奖</b></td>
            <td>前 4 章各 1~2 张纪念卡，后 2 章各 3 张（保留自选）</td>
            <td>LV1~3 需约 10 张，中低 R 集完前 3 章即可直观看到卡面升级</td>
          </tr>
          <tr>
            <td><b>54 张普卡全齐奖</b></td>
            <td>保留铭牌 + 装饰物，再加 <b>~20 张纪念卡</b></td>
            <td>直接把普卡全齐玩家推到 LV5~6（动态卡面）</td>
          </tr>
          <tr>
            <td><b>新藏品保底 N</b></td>
            <td><b>10 包</b>（连续 10 包无新卡，下包必出未拥有）</td>
            <td>对着黑五中位 15/54 张，消除中低 R 连续开空的挫败感</td>
          </tr>
          <tr>
            <td><b>Hobby Box 整盒礼包</b></td>
            <td>$9.99 / $19.99 中R 舒适区：普通箱×N + 高档箱×1 + <b>Box Topper（1 补缺新卡 + 1 纪念卡）</b></td>
            <td>中R $9.99/$19.99 渗透 73–80%，给足确定性 Hit 破 8.8% 僵局</td>
          </tr>
          <tr>
            <td><b>开包直出闪卡概率</b></td>
            <td><b>3% ~ 5%</b> / 张</td>
            <td>保留惊喜暴击，不作为唯一获取渠道</td>
          </tr>
          <tr>
            <td><b>重复卡镀闪（新）</b></td>
            <td>3★: 同名×3+10星 ｜ 4★: 同名×2+25星 ｜ 5★: 同名×1+60星 ｜ 6★: 靠开包或<b>限量镀闪券</b></td>
            <td>消耗黑五 19,047 张重复卡与 49,497 鉴赏星，让每张重复卡都有去处</td>
          </tr>
          <tr>
            <td><b>LV7 唯一解锁</b></td>
            <td><b>不直接卖</b>，只从「6 章闪卡全齐」产出 LV7 升级卡</td>
            <td>确保 <code>No.001</code> 代表「第一个全闪毕业」，保住球星卡稀缺感</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <!-- SECTION 6: 一键拍板工作台 -->
  <section id="s6">
    <div class="sec-head">
      <h2><span class="sec-num">6</span>交互拍板工作台（勾选后一键复制回复给我，直接开工）</h2>
      <span class="sec-sub">默认已预选推荐项，点选调整后下方实时生成拍板摘要</span>
    </div>

    <div class="dec-panel">
      <div class="dec-item">
        <div class="dec-q">1. 闪卡获取路径与重复卡消化</div>
        <div class="dec-opts">
          <label class="dec-opt"><input type="radio" name="d1" value="1-D（开包摇闪 + 重复卡/鉴赏星镀闪 + 分章闪齐奖 + 限量镀闪券兜底6★）" checked> ⭐ D：开包摇闪 + 重复卡镀闪 + 分章闪齐 + 镀闪券兜底6★</label>
          <label class="dec-opt"><input type="radio" name="d1" value="1-B（开包摇闪 + 仅同名重复卡镀闪，不做镀闪券）"> B：只加重复卡镀闪，不做镀闪券</label>
          <label class="dec-opt"><input type="radio" name="d1" value="1-C（开包摇闪 + 仅限量镀闪券）"> C：只加限量镀闪券</label>
          <label class="dec-opt"><input type="radio" name="d1" value="1-A（纯随机开包 3~5%）"> A：保持原 v1 纯随机</label>
        </div>
      </div>

      <div class="dec-item">
        <div class="dec-q">2. 与今日刚合 dev 的「续册 3 轮 (!6067)」的关系</div>
        <div class="dec-opts">
          <label class="dec-opt"><input type="radio" name="d2" value="2-B（圣诞册关续册 PrestigeOpen=0，原地叠闪卡层）" checked> ⭐ B：圣诞关续册，原地叠闪卡层（与镀闪最契合）</label>
          <label class="dec-opt"><input type="radio" name="d2" value="2-A（首轮毕业进第2轮续册解锁闪卡）"> A：复用续册，第 2 轮开闪卡</label>
          <label class="dec-opt"><input type="radio" name="d2" value="2-C（双轨并存，续轮清普卡不清闪卡）"> C：双轨并存</label>
        </div>
      </div>

      <div class="dec-item">
        <div class="dec-q">3. 整盒礼包（Hobby Box）& 装逼闭环</div>
        <div class="dec-opts">
          <label class="dec-opt"><input type="radio" name="d3" value="3-全采纳（v1上Hobby Box保底新卡+赠纪念卡；v1.5上拆包Hit揭示+LV7定妆一键晒卡+前10走马灯+陀螺仪折光）" checked> ⭐ 全采纳（Hobby Box 进 v1，Hit揭示/定妆晒卡/走马灯/折光进 v1.5）</label>
          <label class="dec-opt"><input type="radio" name="d3" value="3-简化（只上Hobby Box和折光，暂不做走马灯与定妆弹窗）"> 简化版（砍走马灯与定妆弹窗）</label>
        </div>
      </div>

      <div class="dec-item">
        <div class="dec-q">4. 圣诞分包节奏</div>
        <div class="dec-opts">
          <label class="dec-opt"><input type="radio" name="d4" value="4-A（v1进12-09第2包，v1.5进12-16第3包）" checked> ⭐ v1 进 12-09 第 2 包，v1.5 赶 12-16 第 3 包</label>
          <label class="dec-opt"><input type="radio" name="d4" value="4-B（v1进12-09第2包，v1.5放12-23第4包更稳）"> v1 进 12-09 第 2 包，v1.5 放 12-23 第 4 包（更稳）</label>
          <label class="dec-opt"><input type="radio" name="d4" value="4-C（v1提前赶12-02第1包，v1.5进12-16第3包）"> v1 赶 12-02 第 1 包，v1.5 进 12-16 第 3 包</label>
        </div>
      </div>

      <div class="dec-item">
        <div class="dec-q">5. LV7 售卖原则 & 玩家改名后卡面签名</div>
        <div class="dec-opts">
          <label class="dec-opt"><input type="radio" name="d5" value="5-A（LV7不直接卖，只从闪卡全齐来；签名锁定升满当时昵称不变）" checked> ⭐ LV7 不直接卖 + 签名锁定当时名字不变</label>
          <label class="dec-opt"><input type="radio" name="d5" value="5-B（LV7不直接卖；玩家改名后卡面签名跟着变）"> LV7 不直接卖 + 签名随改名联动</label>
          <label class="dec-opt"><input type="radio" name="d5" value="5-C（LV7也允许纯堆纪念卡张数升满）"> LV7 也允许纯堆张数升满</label>
        </div>
      </div>

      <div class="dec-item">
        <div class="dec-q">6. 特卡子集（额外一组黑金特卡，需额外出卡面美术）</div>
        <div class="dec-opts">
          <label class="dec-opt"><input type="radio" name="d6" value="6-A（圣诞先不做特卡子集，保核心进度）" checked> ⭐ 圣诞先不做，保核心进度</label>
          <label class="dec-opt"><input type="radio" name="d6" value="6-B（圣诞一起上 6 张特卡子集）"> 美术排得下，圣诞一起上</label>
        </div>
      </div>

      <div id="decOutput" class="dec-out"></div>
      <div class="dec-actions">
        <button id="btnCopy" class="btn active">📋 一键复制拍板结论</button>
        <button id="btnReset" class="btn">恢复全部推荐项</button>
        <span id="copyTip" class="copy-tip">✅ 已复制到剪贴板，直接粘贴回对话即可开干！</span>
      </div>
    </div>
  </section>

</div>

<!-- Lightbox -->
<div id="lightbox" class="lightbox">
  <img id="lbImg" src="" alt="放大预览">
</div>

<script>
// 1. 6★ 闪卡概率算账器
const rngRate = document.getElementById('rngRate');
const rng6s = document.getElementById('rng6s');
function updateCalc() {{
  const r = Number(rngRate.value);
  const p6 = Number(rng6s.value);
  document.getElementById('lblRate').textContent = r + '%';
  document.getElementById('lbl6s').textContent = p6 + '%';
  // 3张不同6★期望抽取次数：H(3)=1.8333, 单抽命中任意6★闪卡概率=(p6/100)*(r/100)
  const expectedDraws = Math.round(1.8333 * (3 / ((p6 / 100) * (r / 100))));
  document.getElementById('outPure').textContent = '~' + expectedDraws.toLocaleString() + ' 张卡';
  const low = Math.max(80, Math.round(160 * (4 / r)));
  const high = Math.round(low * 1.45);
  document.getElementById('outOpt').textContent = '~' + low + '~' + high + ' 包可控';
}}
rngRate.addEventListener('input', updateCalc);
rng6s.addEventListener('input', updateCalc);
updateCalc();

// 2. 3D 陀螺仪折光卡片交互
const card = document.getElementById('demoCard');
const artImg = document.getElementById('cardArt');
const sigPreview = document.getElementById('sigPreview');
const serialTxt = document.getElementById('serialTxt');
const firstStamp = document.getElementById('firstStamp');
const hitBanner = document.getElementById('hitBanner');

const ART_MAP = {{
  mem: "{img_mem}",
  card: "{img_card}"
}};

card.addEventListener('mousemove', (e) => {{
  const rect = card.getBoundingClientRect();
  const x = (e.clientX - rect.left) / rect.width;
  const y = (e.clientY - rect.top) / rect.height;
  const rx = (0.5 - y) * 24;
  const ry = (x - 0.5) * 24;
  card.style.transform = `rotateX(${{rx.toFixed(1)}}deg) rotateY(${{ry.toFixed(1)}}deg) scale(1.03)`;
  card.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
  card.style.setProperty('--my', (y * 100).toFixed(1) + '%');
  card.style.setProperty('--bgx', (x * 100).toFixed(1) + '%');
  card.style.setProperty('--bgy', (y * 100).toFixed(1) + '%');
}});
card.addEventListener('mouseleave', () => {{
  card.style.transform = 'rotateX(0deg) rotateY(0deg) scale(1)';
}});

document.querySelectorAll('[data-mode]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('[data-mode]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const m = btn.dataset.mode;
    card.classList.remove('is-foil', 'is-lv7');
    if (m === 'foil') card.classList.add('is-foil');
    if (m === 'lv7') card.classList.add('is-lv7');
  }});
}});

document.querySelectorAll('[data-art]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('[data-art]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    artImg.src = ART_MAP[btn.dataset.art];
  }});
}});

document.getElementById('inpSig').addEventListener('input', e => {{
  sigPreview.textContent = e.target.value || 'Captain Lin';
}});
document.getElementById('inpNo').addEventListener('input', e => {{
  serialTxt.textContent = e.target.value || 'No.007';
}});
document.querySelectorAll('[data-style]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('[data-style]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    sigPreview.className = 'sig-name ' + btn.dataset.style;
  }});
}});
document.getElementById('rngSize').addEventListener('input', e => {{
  sigPreview.style.fontSize = e.target.value + 'px';
  document.getElementById('lblSize').textContent = e.target.value + 'px';
}});
document.getElementById('chkFirst').addEventListener('change', e => {{
  firstStamp.style.display = e.target.checked ? 'inline-block' : 'none';
}});

document.getElementById('btnRip').addEventListener('click', () => {{
  card.classList.remove('ripping');
  void card.offsetWidth;
  if (!card.classList.contains('is-foil') && !card.classList.contains('is-lv7')) {{
    document.querySelector('[data-mode="lv7"]').click();
  }}
  card.classList.add('ripping');
  hitBanner.classList.add('show');
  setTimeout(() => hitBanner.classList.remove('show'), 1800);
}});

// 3. 图片灯箱放大
const lb = document.getElementById('lightbox');
const lbImg = document.getElementById('lbImg');
document.querySelectorAll('.zoomable').forEach(img => {{
  img.addEventListener('click', () => {{
    lbImg.src = img.src;
    lb.classList.add('open');
  }});
}});
lb.addEventListener('click', () => lb.classList.remove('open'));

// 4. 拍板工作台
function renderDecision() {{
  const vals = ['d1','d2','d3','d4','d5','d6'].map(name => {{
    const el = document.querySelector(`input[name="${{name}}"]:checked`);
    return el ? el.value : '';
  }});
  const text = '【球星卡化 v2 拍板】\\\\n' + vals.map((v, i) => `${{i+1}}. ${{v}}`).join('\\\\n') + '\\\\n按此拍板直接进入技术设计与 v1 落地。';
  document.getElementById('decOutput').textContent = text;
}}
document.querySelectorAll('.dec-panel input[type=radio]').forEach(r => r.addEventListener('change', renderDecision));
renderDecision();

document.getElementById('btnCopy').addEventListener('click', async () => {{
  const txt = document.getElementById('decOutput').textContent;
  try {{
    await navigator.clipboard.writeText(txt);
  }} catch (err) {{
    const ta = document.createElement('textarea');
    ta.value = txt; document.body.appendChild(ta); ta.select();
    document.execCommand('copy'); document.body.removeChild(ta);
  }}
  const tip = document.getElementById('copyTip');
  tip.classList.add('show');
  setTimeout(() => tip.classList.remove('show'), 2500);
}});
document.getElementById('btnReset').addEventListener('click', () => {{
  ['d1','d2','d3','d4','d5','d6'].forEach(name => {{
    const first = document.querySelector(`input[name="${{name}}"]`);
    if (first) first.checked = true;
  }});
  renderDecision();
}});
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"OK: wrote {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB), MEM_FACE={MEM_FACE}")


if __name__ == "__main__":
    main()
