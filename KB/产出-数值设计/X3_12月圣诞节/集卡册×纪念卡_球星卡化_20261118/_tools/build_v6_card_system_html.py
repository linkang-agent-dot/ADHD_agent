# -*- coding: utf-8 -*-
"""生成《X3 新卡片系统体系 · 真实物理级球星卡折光版 v6》单文件 HTML。
严格聚焦：只定这套新卡片系统本身的「视觉工艺分级体系 + 养成体系」，不谈获取、不扯老纪念卡。
核心亮点：真透明人物前景与折光背景分层（3D Parallax）+ Topps Refractor / Panini Cracked Ice / Black Gold Etched / Superfractor 1/1 物理级鼠标倾斜全息折光 + 烫金箔动态反光编号与签名。
用法：python -X utf8 build_v6_card_system_html.py
"""
import base64
import io
import os
import shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT_HTML = os.path.join(BASE, "球星卡_新系统体系_折光版_v6_单文件.html")
DESKTOP_HTML = r"C:\Users\linkang\Desktop\球星卡_新系统体系_折光版_v6.html"

# 3 张真透明 RGBA 人物立绘 + 2 张背景参考
AMINA_RGBA = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110\_FINAL_可落库\02_主图_R4_透明_1152x2048.png"
TIAMAT_HUMAN_RGBA = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\传奇全套_20261102\fullbody\legend_coronation_fullbody_candidate1_alpha_native.png"
TIAMAT_BEAST_RGBA = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\传奇全套_20261102\card\legend_coronation_card_alpha_1_1_1536x2048.png"
BG_TIAMAT = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030\第一面_v5_窗边小憩\FINAL\img_memorial_card_111_face1.png"
BG_QUEEN = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装后.png"


def img_to_webp_b64(path, max_w=540, quality=84, trim_alpha=False):
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    if trim_alpha and im.mode == "RGBA":
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
    if im.width > max_w:
        h = int(im.height * max_w / im.width)
        im = im.resize((max_w, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    fg_tiamat = img_to_webp_b64(TIAMAT_HUMAN_RGBA, max_w=520, quality=86, trim_alpha=True)
    fg_beast = img_to_webp_b64(TIAMAT_BEAST_RGBA, max_w=540, quality=86, trim_alpha=True)
    fg_amina = img_to_webp_b64(AMINA_RGBA, max_w=520, quality=86, trim_alpha=True)
    bg_tiamat = img_to_webp_b64(BG_TIAMAT, max_w=480, quality=80)
    bg_queen = img_to_webp_b64(BG_QUEEN, max_w=480, quality=80)

    # 内嵌 SVG 光栅纹理（碎钻 Cracked Ice、Superfractor 同心漩涡、激光蚀刻细纹）
    svg_ice = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180' viewBox='0 0 180 180'>"
        "<g fill='none' stroke='white' stroke-opacity='0.55' stroke-width='0.9'>"
        "<polygon points='0,0 58,22 28,68' fill='white' fill-opacity='0.18'/>"
        "<polygon points='58,22 126,0 95,56' fill='white' fill-opacity='0.06'/>"
        "<polygon points='126,0 180,38 142,84 95,56' fill='white' fill-opacity='0.24'/>"
        "<polygon points='0,0 28,68 0,118' fill='white' fill-opacity='0.10'/>"
        "<polygon points='28,68 95,56 76,122 18,128' fill='white' fill-opacity='0.28'/>"
        "<polygon points='95,56 142,84 128,148 76,122' fill='white' fill-opacity='0.08'/>"
        "<polygon points='142,84 180,38 180,130 128,148' fill='white' fill-opacity='0.20'/>"
        "<polygon points='0,118 18,128 54,180 0,180' fill='white' fill-opacity='0.22'/>"
        "<polygon points='18,128 76,122 110,180 54,180' fill='white' fill-opacity='0.11'/>"
        "<polygon points='76,122 128,148 180,180 110,180' fill='white' fill-opacity='0.26'/>"
        "<polygon points='128,148 180,130 180,180' fill='white' fill-opacity='0.14'/>"
        "</g></svg>"
    )

    svg_super = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260' viewBox='0 0 260 260'>"
        "<g fill='none' stroke='white' stroke-opacity='0.34'>"
        "<circle cx='130' cy='130' r='16' stroke-width='2.2'/>"
        "<circle cx='130' cy='130' r='32' stroke-width='1.8'/>"
        "<circle cx='130' cy='130' r='48' stroke-width='2.4'/>"
        "<circle cx='130' cy='130' r='64' stroke-width='1.5'/>"
        "<circle cx='130' cy='130' r='82' stroke-width='2.5'/>"
        "<circle cx='130' cy='130' r='100' stroke-width='1.6'/>"
        "<circle cx='130' cy='130' r='118' stroke-width='2.6'/>"
        "<circle cx='130' cy='130' r='138' stroke-width='1.8'/>"
        "<circle cx='130' cy='130' r='158' stroke-width='2.4'/>"
        "<circle cx='130' cy='130' r='180' stroke-width='2'/>"
        "</g></svg>"
    )

    svg_etched = (
        "data:image/svg+xml;utf8,"
        "<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'>"
        "<path d='M0 24 L24 0 M-6 6 L6 -6 M18 30 L30 18' stroke='white' stroke-opacity='0.22' stroke-width='0.8'/>"
        "<path d='M0 0 L24 24 M-6 18 L6 30 M18 -6 L30 6' stroke='white' stroke-opacity='0.13' stroke-width='0.6'/>"
        "</svg>"
    )

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 新卡片系统体系｜真实物理级球星卡折光工艺标准（v6）</title>
<style>
:root {{
  --bg: #080706;
  --panel: #14110d;
  --panel2: #1d1711;
  --line: #34291d;
  --line-hi: #8a6739;
  --gold: #f5ca78;
  --gold2: #ffebbd;
  --text: #f3eadc;
  --muted: #a69781;
  --green: #58d68d;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background:
    radial-gradient(1000px 520px at 50% -12%, rgba(245,190,85,.13), transparent 62%),
    radial-gradient(700px 400px at 90% 25%, rgba(110,165,255,.07), transparent 60%),
    var(--bg);
  color: var(--text);
  font: 15px/1.5 "Microsoft YaHei", "PingFang SC", sans-serif;
  overflow-x: hidden;
}}

.nav {{
  position: sticky; top: 0; z-index: 80;
  background: rgba(8,7,6,.90); backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--line);
}}
.nav-in {{
  max-width: 1280px; margin: 0 auto; padding: 10px 20px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}}
.nav-title {{ font-weight: 800; color: var(--gold2); font-size: 16px; display: flex; align-items: center; gap: 9px; }}
.nav-title .pill {{
  background: linear-gradient(135deg,#ffd678,#f09236); color: #160c04;
  font-size: 11px; font-weight: 900; padding: 2px 9px; border-radius: 99px;
}}
.nav-links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
.nav-links a {{
  color: var(--muted); text-decoration: none; font-size: 13px; padding: 5px 11px; border-radius: 8px;
  border: 1px solid transparent; transition: .15s;
}}
.nav-links a:hover {{ color: var(--gold2); background: var(--panel2); border-color: var(--line); }}
.nav-links a.hi {{ color: var(--gold2); background: rgba(245,202,120,.14); border-color: var(--line-hi); font-weight: 700; }}

.wrap {{ max-width: 1280px; margin: 0 auto; padding: 22px 20px 90px; }}
section {{ margin-top: 38px; scroll-margin-top: 68px; }}
.sec-head {{
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  margin-bottom: 16px;
}}
.sec-title {{
  margin: 0; font-size: 21px; font-weight: 800; color: var(--gold2);
  display: flex; align-items: center; gap: 10px;
}}
.sec-title .num {{
  width: 26px; height: 26px; border-radius: 8px; display: grid; place-items: center;
  background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #160f05; font-size: 13px; font-weight: 900;
}}
.sec-hint {{ font-size: 13px; color: var(--muted); }}

/* ===== 顶部大舞台：精看单张 3D 物理折光卡 ===== */
.hero-stage {{
  display: grid; grid-template-columns: 380px 1fr; gap: 26px; align-items: center;
  background: radial-gradient(circle at 26% 50%, rgba(245,195,95,.12), rgba(16,12,9,.96) 62%);
  border: 1px solid var(--line-hi); border-radius: 20px; padding: 26px 28px;
  box-shadow: 0 28px 70px rgba(0,0,0,.6);
}}
@media (max-width: 920px) {{ .hero-stage {{ grid-template-columns: 1fr; }} }}
.stage-left {{
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  perspective: 1200px; padding: 10px 0;
}}

/* ===== 核心：物理级 3D 分层折光球星卡组件 ===== */
.holo-card {{
  --rx: 0deg; --ry: 0deg;
  --px: 50%; --py: 50%;
  --bx: 50%; --by: 50%;
  --ang: 125deg;
  --tx: 0px; --ty: 0px;
  --o: 0.72;
  position: relative;
  width: 272px; height: 392px;
  border-radius: 18px;
  transform: rotateX(var(--rx)) rotateY(var(--ry));
  transform-style: preserve-3d;
  will-change: transform;
  cursor: pointer; user-select: none;
  box-shadow:
    0 28px 55px -10px rgba(0,0,0,.85),
    0 0 0 1px rgba(255,255,255,.16) inset;
  background: #120e0a;
}}
.holo-card.sm {{
  width: 100%; height: auto; aspect-ratio: 272 / 392; border-radius: 15px;
}}
.card-clip {{
  position: absolute; inset: 0; border-radius: inherit; overflow: hidden;
  transform-style: preserve-3d;
}}

/* 第1层：暗底卡背环境图（微微模糊+低亮度，专门承接强烈金属折光） */
.layer-bg {{
  position: absolute; inset: -10px;
  background-size: cover; background-position: center;
  filter: brightness(.52) contrast(1.18) saturate(1.1);
  transform: translate(calc(var(--tx) * -0.55), calc(var(--ty) * -0.55)) scale(1.06);
  transition: filter .25s;
}}

/* 第2层：物理全息衍射层（只作用于背景，不糊前景人物！） */
.layer-foil {{
  position: absolute; inset: 0; pointer-events: none;
}}

/* --- T1 普卡：哑光微银纸感（无强折光，对比用） --- */
.tier-t1 .layer-bg {{ filter: brightness(.72) contrast(1.05) saturate(.92); }}
.tier-t1 .layer-foil {{
  background: linear-gradient(var(--ang), transparent 30%, rgba(255,255,255,.10) 50%, transparent 70%);
  mix-blend-mode: soft-light;
}}
.tier-t1 .card-rim {{ border: 2px solid rgba(135,175,220,.45); }}

/* --- T2 折光卡（Topps Chrome Rainbow Refractor） --- */
.tier-t2 .layer-foil {{
  background-image:
    repeating-linear-gradient(118deg,
      rgba(255,0,105,.55) 0%, rgba(255,165,0,.55) 14%, rgba(255,245,65,.55) 28%,
      rgba(55,255,170,.55) 42%, rgba(45,175,255,.55) 56%, rgba(165,75,255,.55) 70%, rgba(255,0,105,.55) 84%),
    repeating-linear-gradient(90deg, rgba(255,255,255,.12) 0 1px, transparent 1px 4px);
  background-size: 280% 280%, 100% 100%;
  background-position: calc(var(--bx) * 1.4) calc(var(--by) * 1.4), center;
  mix-blend-mode: color-dodge;
  opacity: calc(.58 + var(--o) * .36);
  filter: saturate(1.45) contrast(1.25);
}}
.tier-t2 .card-rim {{
  border: 2.5px solid rgba(190,150,255,.78);
  box-shadow: 0 0 24px rgba(155,115,255,.28) inset;
}}

/* --- T3 碎钻棱镜（Panini Prizm Cracked Ice） --- */
.tier-t3 .layer-foil {{
  background-image:
    url("{svg_ice}"),
    repeating-linear-gradient(132deg,
      rgba(255,95,60,.62) 0%, rgba(255,215,75,.65) 18%, rgba(75,255,225,.60) 36%,
      rgba(95,165,255,.65) 54%, rgba(245,95,255,.62) 72%, rgba(255,95,60,.62) 90%),
    radial-gradient(circle at var(--px) var(--py), rgba(255,255,255,.85), transparent 52%);
  background-size: 140px 140px, 260% 260%, 100% 100%;
  background-position: calc(var(--tx) * 1.4) calc(var(--ty) * 1.4), calc(var(--bx) * 1.5) calc(var(--by) * 1.5), center;
  mix-blend-mode: color-dodge;
  opacity: calc(.65 + var(--o) * .32);
  filter: contrast(1.35) saturate(1.55);
}}
.tier-t3 .card-rim {{
  border: 2.5px solid rgba(255,180,95,.88);
  box-shadow: 0 0 28px rgba(255,165,65,.32) inset;
}}

/* --- T4 黑金蚀刻亲签（Black Gold Etched Auto） --- */
.tier-t4 .layer-bg {{ filter: brightness(.24) contrast(1.45) saturate(.45); }}
.tier-t4 .layer-foil {{
  background-image:
    url("{svg_etched}"),
    repeating-linear-gradient(126deg,
      rgba(40,28,12,.2) 0%, rgba(255,210,110,.78) 18%, rgba(255,248,200,.85) 26%,
      rgba(180,120,35,.4) 40%, rgba(255,195,85,.75) 58%, rgba(30,20,8,.2) 74%),
    radial-gradient(circle at var(--px) var(--py), rgba(255,235,165,.88), transparent 46%);
  background-size: 24px 24px, 260% 260%, 100% 100%;
  background-position: center, calc(var(--bx) * 1.6) calc(var(--by) * 1.6), center;
  mix-blend-mode: color-dodge;
  opacity: calc(.72 + var(--o) * .28);
  filter: contrast(1.4) saturate(1.35);
}}
.tier-t4 .card-rim {{
  border: 3px solid #f2c36b;
  box-shadow: 0 0 26px rgba(245,195,95,.45) inset, 0 0 0 5px rgba(20,14,8,.85) inset;
}}

/* --- T5 圣杯特卡（Superfractor 1/1 同心漩涡全息） --- */
.tier-t5 .layer-bg {{ filter: brightness(.36) contrast(1.38) saturate(1.15); }}
.tier-t5 .layer-foil {{
  background-image:
    url("{svg_super}"),
    conic-gradient(from var(--ang) at var(--px) var(--py),
      rgba(255,60,110,.72), rgba(255,215,65,.78), rgba(65,255,195,.72),
      rgba(65,175,255,.78), rgba(195,80,255,.75), rgba(255,210,80,.78), rgba(255,60,110,.72)),
    repeating-radial-gradient(circle at 50% 44%, rgba(255,220,110,.36) 0 4px, transparent 4px 11px);
  background-size: 260px 260px, 160% 160%, 100% 100%;
  background-position: center, var(--bx) var(--by), center;
  mix-blend-mode: color-dodge;
  opacity: calc(.78 + var(--o) * .22);
  filter: contrast(1.45) saturate(1.75);
}}
.tier-t5 .card-rim {{
  border: 3px solid #ffe08a;
  box-shadow:
    0 0 36px rgba(255,195,85,.55) inset,
    0 0 0 5px rgba(255,105,70,.35) inset;
}}

/* 第3层：真透明前景人物（不吃背景强烈折光！3D 悬浮视差 + 边缘环境光） */
.layer-fg {{
  position: absolute; inset: 0; pointer-events: none;
  display: flex; align-items: flex-end; justify-content: center;
  transform: translate(calc(var(--tx) * 0.9), calc(var(--ty) * 0.65)) scale(1.03);
}}
.layer-fg img {{
  width: 96%; height: 96%; object-fit: contain; object-position: bottom center;
  filter: drop-shadow(0 12px 18px rgba(0,0,0,.78));
}}
.tier-t5 .layer-fg img {{
  filter: drop-shadow(0 0 14px rgba(255,215,120,.55)) drop-shadow(0 14px 20px rgba(0,0,0,.85));
}}

/* 第4层：微弱镜面高光追踪指针（给整张卡玻璃镀膜感，但不糊脸） */
.layer-glare {{
  position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(circle at var(--px) var(--py), rgba(255,250,235,.42) 0%, rgba(255,255,255,.10) 26%, transparent 58%);
  mix-blend-mode: overlay;
  opacity: var(--o);
}}

/* 第5层：浮雕卡框 + 动态金属反光烫金文字/编号/签名 */
.card-rim {{
  position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
}}
.card-hud {{
  position: absolute; inset: 0; padding: 12px 13px; pointer-events: none;
  display: flex; flex-direction: column; justify-content: space-between;
  background: linear-gradient(180deg, rgba(0,0,0,.52) 0%, transparent 22%, transparent 68%, rgba(8,6,4,.90) 100%);
}}
.hud-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
.foil-chip {{
  font-family: Consolas, monospace; font-size: 12px; font-weight: 900; letter-spacing: .6px;
  padding: 2px 8px; border-radius: 6px;
  background: linear-gradient(135deg, rgba(22,14,8,.88), rgba(55,34,14,.88));
  border: 1px solid rgba(255,215,130,.75);
  color: #ffe9ad;
  text-shadow: 0 1px 4px #000;
}}
.tier-t5 .foil-chip {{
  background: linear-gradient(95deg, #ff708c, #ffda75, #69ffd8, #7db9ff);
  color: #160c05; border: none; text-shadow: none;
}}
.edition-tag {{
  font-size: 10px; font-weight: 900; letter-spacing: .5px; padding: 2px 7px; border-radius: 5px;
  background: rgba(255,255,255,.12); color: #efe3cf; backdrop-filter: blur(4px);
}}
.tier-t4 .edition-tag, .tier-t5 .edition-tag {{
  background: linear-gradient(135deg, #ffe294, #e69232); color: #190e04;
}}

.hud-bot {{ display: flex; align-items: flex-end; justify-content: space-between; gap: 8px; }}
.foil-title {{
  font-size: 14px; font-weight: 900; letter-spacing: .5px;
  background: linear-gradient(110deg, #c9943d 0%, #fff4cf calc(var(--bx) * 1), #d49538 100%);
  -webkit-background-clip: text; color: transparent;
  filter: drop-shadow(0 1px 2px rgba(0,0,0,.95));
}}
.foil-sig {{
  font-family: "Segoe Script", "Brush Script MT", "KaiTi", cursive;
  font-style: italic; font-size: 20px; line-height: 1;
  background: linear-gradient(105deg, #d89b3c 10%, #ffffff calc(var(--bx) * 1), #f5c368 90%);
  -webkit-background-clip: text; color: transparent;
  filter: drop-shadow(0 2px 6px rgba(255,185,60,.65)) drop-shadow(0 1px 2px #000);
}}

/* 舞台右侧控制 */
.stage-right {{ display: flex; flex-direction: column; gap: 14px; }}
.stage-right h1 {{ margin: 0; font-size: 24px; color: var(--gold2); line-height: 1.3; }}
.stage-desc {{ font-size: 13.5px; color: #d6c8b2; margin: 0; }}
.sw-row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
.sw-lbl {{ font-size: 12.5px; color: var(--muted); width: 72px; flex-shrink: 0; }}
.btn {{
  border: 1px solid var(--line-hi); background: var(--panel2); color: var(--text);
  border-radius: 9px; padding: 6px 12px; font-size: 13px; font-weight: 700; cursor: pointer; transition: .15s;
}}
.btn:hover {{ background: #2e2318; color: var(--gold2); }}
.btn.on {{ background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #160f05; border-color: #ffe3a3; }}

.spec-bar {{
  display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 10px;
}}
@media (max-width: 640px) {{ .spec-bar {{ grid-template-columns: 1fr; }} }}
.sp-tile {{
  background: #110d09; border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px;
}}
.sp-tile span {{ display: block; font-size: 11.5px; color: var(--muted); }}
.sp-tile b {{ font-size: 14px; color: var(--gold2); }}

/* ===== 5档并排对比墙（每张都可单独鼠标折光把玩！） ===== */
.wall5 {{
  display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 14px;
}}
@media (max-width: 1060px) {{ .wall5 {{ grid-template-columns: repeat(3, minmax(0,1fr)); }} }}
@media (max-width: 660px) {{ .wall5 {{ grid-template-columns: repeat(2, minmax(0,1fr)); }} }}
.wall-item {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 15px; padding: 10px;
  display: flex; flex-direction: column; gap: 9px; perspective: 900px;
}}
.wall-item.active-tier {{ border-color: var(--gold); box-shadow: 0 0 22px rgba(245,202,120,.16); }}
.wall-meta {{ display: flex; flex-direction: column; gap: 3px; padding: 0 2px; }}
.wall-meta b {{ font-size: 13.5px; color: var(--gold2); display: flex; justify-content: space-between; }}
.wall-meta span {{ font-size: 11.5px; color: var(--muted); }}

/* ===== 屏2：新卡片系统自身的四维养成体系（纯体系、零杂音） ===== */
.sys4 {{
  display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 14px;
}}
@media (max-width: 900px) {{ .sys4 {{ grid-template-columns: repeat(2, minmax(0,1fr)); }} }}
.sys-card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 16px;
  display: flex; flex-direction: column; gap: 8px;
}}
.sys-card.hi {{ border-color: var(--gold); background: linear-gradient(160deg,#231a10,#14100b); }}
.sys-k {{ font-size: 11.5px; font-weight: 900; color: var(--gold); letter-spacing: .6px; }}
.sys-t {{ font-size: 17px; font-weight: 800; color: var(--gold2); }}
.sys-pts {{ display: flex; flex-direction: column; gap: 5px; font-size: 12.5px; color: #ddd0bc; }}
.sys-pts div {{ background: rgba(255,255,255,.05); padding: 5px 9px; border-radius: 7px; }}
.sys-pts b {{ color: var(--green); }}
.sys-foot {{ margin-top: auto; padding-top: 8px; border-top: 1px dashed rgba(255,255,255,.09); font-size: 12px; color: var(--muted); }}

/* ===== 屏3：4句体系拍板 ===== */
.pick-box {{ background: var(--panel); border: 1px solid var(--line-hi); border-radius: 15px; padding: 16px 18px; }}
.pick-row {{ padding: 9px 0; border-bottom: 1px dashed rgba(255,255,255,.08); display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
.pick-row:last-of-type {{ border-bottom: none; }}
.pick-q {{ font-weight: 800; color: var(--gold2); font-size: 14px; min-width: 170px; }}
.pick-opts {{ display: flex; gap: 8px; flex-wrap: wrap; flex: 1; }}
.pick-opt {{
  flex: 1; min-width: 210px; background: #110d09; border: 1px solid var(--line); border-radius: 9px;
  padding: 8px 11px; cursor: pointer; display: flex; align-items: center; gap: 7px; font-size: 12.5px;
}}
.pick-opt:has(input:checked) {{ background: rgba(88,214,141,.15); border-color: var(--green); color: #eafff2; font-weight: 700; }}
.pick-opt input {{ accent-color: var(--green); margin: 0; }}
.out-line {{
  margin-top: 12px; background: #0d0a07; border: 1px solid var(--line-hi); border-radius: 9px;
  padding: 10px 12px; font-size: 12.5px; color: var(--gold2); font-family: Consolas, "Microsoft YaHei", monospace;
}}
.act-row {{ margin-top: 10px; display: flex; align-items: center; gap: 12px; }}
.tip {{ font-size: 12.5px; color: var(--green); opacity: 0; transition: .25s; }}
.tip.show {{ opacity: 1; }}
</style>
</head>
<body>

<nav class="nav">
  <div class="nav-in">
    <div class="nav-title"><span class="pill">v6 真·物理折光标准</span> X3 新卡片系统体系（只定体系 · 不谈获取）</div>
    <div class="nav-links">
      <a href="#s1">① 物理级 5 档折光实机把玩</a>
      <a href="#s2">② 四维养成体系骨架</a>
      <a href="#s3" class="hi">③ 4 句体系拍板</a>
    </div>
  </div>
</nav>

<div class="wrap">

  <!-- 屏1：主舞台 + 5档物理折光墙 -->
  <section id="s1" style="margin-top:4px;">
    <div class="hero-stage">
      <div class="stage-left">
        <div id="mainCard" class="holo-card tier-t5" data-holo>
          <div class="card-clip">
            <div id="mainBg" class="layer-bg" style="background-image:url('{bg_tiamat}')"></div>
            <div class="layer-foil"></div>
            <div class="layer-fg"><img id="mainFg" src="{fg_tiamat}" alt="透明前景人物"></div>
            <div class="layer-glare"></div>
            <div class="card-rim"></div>
            <div class="card-hud">
              <div class="hud-top">
                <span id="mainSerial" class="foil-chip">1 / 1</span>
                <span id="mainEd" class="edition-tag">SUPERFRACTOR · 1ST</span>
              </div>
              <div class="hud-bot">
                <span id="mainName" class="foil-title">深渊加冕 · 提亚马特</span>
                <span id="mainSig" class="foil-sig">Captain Lin</span>
              </div>
            </div>
          </div>
        </div>
        <div style="font-size:12px;color:var(--muted);margin-top:12px;">👆 鼠标在卡面缓缓晃动 · <b>背景全息折光、前景人物真分层悬浮不糊</b></div>
      </div>

      <div class="stage-right">
        <h1>球星卡分级工艺标准：背景折光 × 前景悬浮 × 金属箔反光</h1>
        <p class="stage-desc">
          实机靠 <b>1 张透明前景人物图 + 1 套可复用折光 Shader（接手机陀螺仪）</b> 驱动，不重画卡面，仅靠光学微纹理把 5 个档位的肉眼质感彻底拉开。
        </p>

        <div class="sw-row">
          <span class="sw-lbl">切换档位</span>
          <button class="btn" data-set-tier="t1">T1 哑光普卡</button>
          <button class="btn" data-set-tier="t2">T2 彩虹折光</button>
          <button class="btn" data-set-tier="t3">T3 碎钻冰裂</button>
          <button class="btn" data-set-tier="t4">T4 黑金蚀刻签</button>
          <button class="btn on" data-set-tier="t5">T5 1/1 漩涡圣杯</button>
        </div>

        <div class="sw-row">
          <span class="sw-lbl">切换角色</span>
          <button class="btn on" data-set-hero="tiamat">提亚马特·人形</button>
          <button class="btn" data-set-hero="beast">提亚马特·海龙真身</button>
          <button class="btn" data-set-hero="amina">阿米娜·钓鱼大师</button>
        </div>

        <div class="spec-bar">
          <div class="sp-tile"><span>光学工艺</span><b id="spCraft">同心圆漩涡全息 + 浮雕金框</b></div>
          <div class="sp-tile"><span>编号体系</span><b id="spSerial">唯一编 1/1 · 专属钢印</b></div>
          <div class="sp-tile"><span>单卡养成地位</span><b id="spRole">顶级核心卡槽毕业卡</b></div>
        </div>
      </div>
    </div>

    <div class="sec-head" style="margin-top:26px;">
      <h2 class="sec-title"><span class="num">1</span>5 档工艺一字对比（每张都能直接划动看折光落差，点选放大到主舞台）</h2>
      <span class="sec-hint">T1 故意做哑光，衬出 T2→T5 一档比一档炸的质感台阶</span>
    </div>

    <div class="wall5">
      <div class="wall-item" data-pick="t1">
        <div class="holo-card sm tier-t1" data-holo>
          <div class="card-clip">
            <div class="layer-bg" style="background-image:url('{bg_tiamat}')"></div>
            <div class="layer-foil"></div>
            <div class="layer-fg"><img src="{fg_tiamat}" alt="T1"></div>
            <div class="layer-glare"></div>
            <div class="card-rim"></div>
            <div class="card-hud">
              <div class="hud-top"><span class="foil-chip">BASE</span><span class="edition-tag">无编</span></div>
              <div class="hud-bot"><span class="foil-title">深渊加冕</span></div>
            </div>
          </div>
        </div>
        <div class="wall-meta"><b><span>T1 · 普卡</span><span>哑光</span></b><span>基础属性 · 图鉴点亮底盘</span></div>
      </div>

      <div class="wall-item" data-pick="t2">
        <div class="holo-card sm tier-t2" data-holo>
          <div class="card-clip">
            <div class="layer-bg" style="background-image:url('{bg_tiamat}')"></div>
            <div class="layer-foil"></div>
            <div class="layer-fg"><img src="{fg_tiamat}" alt="T2"></div>
            <div class="layer-glare"></div>
            <div class="card-rim"></div>
            <div class="card-hud">
              <div class="hud-top"><span class="foil-chip">REFRACTOR</span><span class="edition-tag">/99</span></div>
              <div class="hud-bot"><span class="foil-title">深渊加冕</span></div>
            </div>
          </div>
        </div>
        <div class="wall-meta"><b><span>T2 · 折光</span><span>彩虹棱镜</span></b><span>斜向衍射光栅 · 中阶属性</span></div>
      </div>

      <div class="wall-item" data-pick="t3">
        <div class="holo-card sm tier-t3" data-holo>
          <div class="card-clip">
            <div class="layer-bg" style="background-image:url('{bg_tiamat}')"></div>
            <div class="layer-foil"></div>
            <div class="layer-fg"><img src="{fg_tiamat}" alt="T3"></div>
            <div class="layer-glare"></div>
            <div class="card-rim"></div>
            <div class="card-hud">
              <div class="hud-top"><span class="foil-chip">17 / 50</span><span class="edition-tag">CRACKED ICE</span></div>
              <div class="hud-bot"><span class="foil-title">深渊加冕</span></div>
            </div>
          </div>
        </div>
        <div class="wall-meta"><b><span>T3 · 碎钻</span><span>冰裂多面体</span></b><span>多面体闪烁 · 套装主力档</span></div>
      </div>

      <div class="wall-item" data-pick="t4">
        <div class="holo-card sm tier-t4" data-holo>
          <div class="card-clip">
            <div class="layer-bg" style="background-image:url('{bg_tiamat}')"></div>
            <div class="layer-foil"></div>
            <div class="layer-fg"><img src="{fg_tiamat}" alt="T4"></div>
            <div class="layer-glare"></div>
            <div class="card-rim"></div>
            <div class="card-hud">
              <div class="hud-top"><span class="foil-chip">03 / 10</span><span class="edition-tag">AUTO · 1ST</span></div>
              <div class="hud-bot"><span class="foil-title">深渊加冕</span><span class="foil-sig" style="font-size:15px">Lin</span></div>
            </div>
          </div>
        </div>
        <div class="wall-meta"><b><span>T4 · 黑金签</span><span>激光蚀刻</span></b><span>黑金箔 + 亲签 + 首发钢印</span></div>
      </div>

      <div class="wall-item active-tier" data-pick="t5">
        <div class="holo-card sm tier-t5" data-holo>
          <div class="card-clip">
            <div class="layer-bg" style="background-image:url('{bg_tiamat}')"></div>
            <div class="layer-foil"></div>
            <div class="layer-fg"><img src="{fg_tiamat}" alt="T5"></div>
            <div class="layer-glare"></div>
            <div class="card-rim"></div>
            <div class="card-hud">
              <div class="hud-top"><span class="foil-chip">1 / 1</span><span class="edition-tag">SUPER</span></div>
              <div class="hud-bot"><span class="foil-title">深渊加冕</span><span class="foil-sig" style="font-size:15px">Lin</span></div>
            </div>
          </div>
        </div>
        <div class="wall-meta"><b><span>T5 · 圣杯特卡</span><span>漩涡 1/1</span></b><span>同心漩涡折光 · 终极特卡</span></div>
      </div>
    </div>
  </section>

  <!-- 屏2：新卡片系统本身的四维养成体系 -->
  <section id="s2">
    <div class="sec-head">
      <h2 class="sec-title"><span class="num">2</span>这套新卡片系统的养成体系：点 → 线 → 面 → 槽</h2>
      <span class="sec-hint">不设 LV1~6 升级，靠「档位 × 编 × 套装 × 核心槽」撑起长线深度与防膨胀</span>
    </div>

    <div class="sys4">
      <div class="sys-card">
        <div class="sys-k">01 · 单卡层（点）</div>
        <div class="sys-t">无等级 · 档位即实力</div>
        <div class="sys-pts">
          <div><b>T1 → T5</b> 直接对应阶梯永久基础属性</div>
          <div><b>同角色只留最高档</b>（或全档位独立累加）</div>
          <div><b>编（/99·/50·/10·1/1）</b>给收藏分倍率 + 荣誉标</div>
        </div>
        <div class="sys-foot">即时正反馈：每拿一张高档卡当场涨战力</div>
      </div>

      <div class="sys-card">
        <div class="sys-k">02 · 套装层（线）</div>
        <div class="sys-t">主题羁绊 · 木桶短板</div>
        <div class="sys-pts">
          <div>每期按主题分 <b>2~3 组羁绊套</b>（每套 3~4 张）</div>
          <div><b>木桶递进：</b>套装档位 = 组内最低卡档位</div>
          <div>全组齐 T2 / T3 / T4 逐档激活强战斗词条</div>
        </div>
        <div class="sys-foot">拉动全套追求：不让玩家拿 1 张就停</div>
      </div>

      <div class="sys-card">
        <div class="sys-k">03 · 总册层（面）</div>
        <div class="sys-t">跨期收藏家殿堂等级</div>
        <div class="sys-pts">
          <div>所有期数卡 + 编倍率汇入<b>总收藏分</b></div>
          <div>推高永久<b>收藏家等级</b>给全军通用属性</div>
          <div>达到关键等级<b>解锁更多核心卡槽位</b></div>
        </div>
        <div class="sys-foot">长线底座：旧卡永不作废，每期都能往上叠</div>
      </div>

      <div class="sys-card hi">
        <div class="sys-k">04 · 卡槽层（槽 · 核心）</div>
        <div class="sys-t">3~6 个核心珍藏展位</div>
        <div class="sys-pts">
          <div>仅<b>上槽的卡</b>激活<b>顶级稀有词条</b>（增伤/上限/集结）</div>
          <div>槽位数量硬封顶 → <b>彻底防止跨期战力膨胀</b></div>
          <div>上槽卡<b>直接外显到个人名片 &amp; 展示墙</b></div>
        </div>
        <div class="sys-foot">持续迭代引擎：新期顶档/特卡必换上槽！</div>
      </div>
    </div>
  </section>

  <!-- 屏3：4句体系拍板 -->
  <section id="s3">
    <div class="sec-head">
      <h2 class="sec-title"><span class="num">3</span>把这套新卡片的 4 条体系原则拍死，再往下谈获取</h2>
      <span class="sec-hint">点完一键复制发我</span>
    </div>

    <div class="pick-box">
      <div class="pick-row">
        <div class="pick-q">1. 工艺档位拆几档？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="c1" value="档位=5档(T1哑光/T2彩虹折光/T3碎钻/T4黑金蚀刻签/T5漩涡1/1特卡)" checked> ⭐ 5 档完整阶梯（T1哑光 → T2折光 → T3碎钻 → T4黑金签 → T5 1/1特卡）</label>
          <label class="pick-opt"><input type="radio" name="c1" value="档位=4档精简(T1普/T2折光/T3黑金签/T4漩涡1/1特卡)"> 4 档精简（去碎钻）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">2. 生效方式（防膨胀）</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="c2" value="生效=永久基础属性+有限3~6个核心珍藏槽(激活稀有词条+名片外显)" checked> ⭐ 永久基础底盘 + 有限核心珍藏槽（防膨胀 + 强外显）</label>
          <label class="pick-opt"><input type="radio" name="c2" value="生效=纯永久被动图鉴(不设卡槽)"> 纯永久图鉴（不设卡槽）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">3. 同角色多档位 &amp; 套装</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="c3" value="累加与套装=同角色最高档覆盖 + 套装按木桶最低档递进" checked> ⭐ 同角色最高档覆盖 + 套装木桶短板递进</label>
          <label class="pick-opt"><input type="radio" name="c3" value="累加与套装=同角色全档独立累加(Rainbow) + 套装木桶递进"> 同角色全档独立累加（Rainbow）+ 木桶套装</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">4. 「编」的数值定位</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="c4" value="编数值=给收藏分倍率+极轻荣誉词条(不破坏平衡)" checked> ⭐ 收藏分倍率 + 极轻荣誉小词条</label>
          <label class="pick-opt"><input type="radio" name="c4" value="编数值=纯炫耀0属性"> 纯炫耀 0 属性</label>
          <label class="pick-opt"><input type="radio" name="c4" value="编数值=编越小硬战力越高"> 编越小硬战力越高</label>
        </div>
      </div>

      <div id="pickOut" class="out-line"></div>
      <div class="act-row">
        <button id="btnCopy" class="btn on" style="padding:8px 16px;">📋 复制体系定稿发回对话</button>
        <span id="copyTip" class="tip">✅ 已复制！粘贴发我就锁定体系进入下一阶段。</span>
      </div>
    </div>
  </section>

</div>

<script>
const TIERS = {{
  t1: {{ cls: 'tier-t1', serial: 'BASE', ed: 'UNNUMBERED', sig: '', craft: '哑光压纹 + 轻微纸面反光', serDesc: '无编（基础底盘）', role: '图鉴点亮 · 基础永久属性' }},
  t2: {{ cls: 'tier-t2', serial: '48 / 99', ed: 'REFRACTOR', sig: '', craft: 'Topps Chrome 斜向彩虹衍射折光', serDesc: '普编 /99 或无编', role: '中阶永久属性 · 折光门槛' }},
  t3: {{ cls: 'tier-t3', serial: '17 / 50', ed: 'CRACKED ICE', sig: '', craft: 'Panini Prizm 碎钻冰裂多面体折射', serDesc: '中编 /50（含首尾/本命号）', role: '套装木桶主力 · 强属性跳档' }},
  t4: {{ cls: 'tier-t4', serial: '03 / 10', ed: 'BLACK GOLD · 1ST', sig: 'Captain Lin', craft: '黑金激光蚀刻 + 动态反光烫金签', serDesc: '小编 /10 · 首发钢印', role: '核心珍藏槽强力卡 · 亲签外显' }},
  t5: {{ cls: 'tier-t5', serial: '1 / 1', ed: 'SUPERFRACTOR · 1ST', sig: 'Captain Lin', craft: '同心圆漩涡全息 + 浮雕金框 + 视差悬浮', serDesc: '唯一编 1/1 · 至尊圣杯', role: '核心槽终极毕业 · 全服唯一' }}
}};

const HEROES = {{
  tiamat: {{ fg: "{fg_tiamat}", bg: "{bg_tiamat}", name: '深渊加冕 · 提亚马特' }},
  beast:  {{ fg: "{fg_beast}",  bg: "{bg_tiamat}", name: '深渊真身 · 提亚马特' }},
  amina:  {{ fg: "{fg_amina}",  bg: "{bg_queen}",  name: '垂钓星辉 · 阿米娜' }}
}};

// 平滑 3D 物理折光引擎（绑定全部 [data-holo] 卡片）
document.querySelectorAll('[data-holo]').forEach(card => {{
  let targetRx = 0, targetRy = 0, curRx = 0, curRy = 0;
  let targetPx = 50, targetPy = 50, curPx = 50, curPy = 50;
  let hovering = false;

  function tick() {{
    curRx += (targetRx - curRx) * 0.16;
    curRy += (targetRy - curRy) * 0.16;
    curPx += (targetPx - curPx) * 0.16;
    curPy += (targetPy - curPy) * 0.16;

    const tx = (curPx - 50) * 0.22;
    const ty = (curPy - 50) * 0.22;
    const ang = 100 + (curPx - 50) * 1.1 + (curPy - 50) * 0.5;

    card.style.setProperty('--rx', curRx.toFixed(2) + 'deg');
    card.style.setProperty('--ry', curRy.toFixed(2) + 'deg');
    card.style.setProperty('--px', curPx.toFixed(1) + '%');
    card.style.setProperty('--py', curPy.toFixed(1) + '%');
    card.style.setProperty('--bx', (100 - curPx).toFixed(1) + '%');
    card.style.setProperty('--by', (100 - curPy).toFixed(1) + '%');
    card.style.setProperty('--tx', tx.toFixed(2) + 'px');
    card.style.setProperty('--ty', ty.toFixed(2) + 'px');
    card.style.setProperty('--ang', ang.toFixed(1) + 'deg');
    card.style.setProperty('--o', hovering ? '0.96' : '0.68');

    if (hovering || Math.abs(curRx) > 0.05 || Math.abs(curRy) > 0.05) {{
      requestAnimationFrame(tick);
    }}
  }}

  card.addEventListener('pointermove', e => {{
    const r = card.getBoundingClientRect();
    const x = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
    const y = Math.max(0, Math.min(1, (e.clientY - r.top) / r.height));
    targetPx = x * 100;
    targetPy = y * 100;
    targetRx = (0.5 - y) * 26;
    targetRy = (x - 0.5) * 28;
    if (!hovering) {{ hovering = true; requestAnimationFrame(tick); }}
  }});

  card.addEventListener('pointerleave', () => {{
    hovering = false;
    targetRx = 0; targetRy = 0; targetPx = 50; targetPy = 50;
    requestAnimationFrame(tick);
  }});
}});

// 自动演示轻晃主舞台卡片（刚打开就能看到折光在呼吸流动）
(function idleMainCard() {{
  const mc = document.getElementById('mainCard');
  let active = false;
  mc.addEventListener('pointerenter', () => active = true);
  mc.addEventListener('pointerleave', () => active = false);
  let t = 0;
  function loop() {{
    t += 0.022;
    if (!active) {{
      const px = 50 + Math.sin(t) * 28;
      const py = 50 + Math.cos(t * 0.75) * 18;
      const rx = (50 - py) * 0.28;
      const ry = (px - 50) * 0.30;
      mc.style.setProperty('--rx', rx.toFixed(2) + 'deg');
      mc.style.setProperty('--ry', ry.toFixed(2) + 'deg');
      mc.style.setProperty('--px', px.toFixed(1) + '%');
      mc.style.setProperty('--py', py.toFixed(1) + '%');
      mc.style.setProperty('--bx', (100 - px).toFixed(1) + '%');
      mc.style.setProperty('--by', (100 - py).toFixed(1) + '%');
      mc.style.setProperty('--tx', ((px - 50) * 0.18).toFixed(2) + 'px');
      mc.style.setProperty('--ty', ((py - 50) * 0.18).toFixed(2) + 'px');
      mc.style.setProperty('--ang', (105 + Math.sin(t) * 45).toFixed(1) + 'deg');
    }}
    requestAnimationFrame(loop);
  }}
  requestAnimationFrame(loop);
}})();

function setMainTier(tk) {{
  const cfg = TIERS[tk];
  const mc = document.getElementById('mainCard');
  mc.className = 'holo-card ' + cfg.cls;
  document.getElementById('mainSerial').textContent = cfg.serial;
  document.getElementById('mainEd').textContent = cfg.ed;
  document.getElementById('mainSig').textContent = cfg.sig;
  document.getElementById('spCraft').textContent = cfg.craft;
  document.getElementById('spSerial').textContent = cfg.serDesc;
  document.getElementById('spRole').textContent = cfg.role;
  document.querySelectorAll('[data-set-tier]').forEach(b => b.classList.toggle('on', b.dataset.setTier === tk));
  document.querySelectorAll('.wall-item').forEach(w => w.classList.toggle('active-tier', w.dataset.pick === tk));
}}

document.querySelectorAll('[data-set-tier]').forEach(b => b.addEventListener('click', () => setMainTier(b.dataset.setTier)));
document.querySelectorAll('.wall-item').forEach(w => w.addEventListener('click', () => {{
  setMainTier(w.dataset.pick);
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}}));

document.querySelectorAll('[data-set-hero]').forEach(b => b.addEventListener('click', () => {{
  const h = HEROES[b.dataset.setHero];
  document.getElementById('mainFg').src = h.fg;
  document.getElementById('mainBg').style.backgroundImage = `url('${{h.bg}}')`;
  document.getElementById('mainName').textContent = h.name;
  document.querySelectorAll('[data-set-hero]').forEach(x => x.classList.toggle('on', x === b));
}}));

function updatePick() {{
  const vs = ['c1','c2','c3','c4'].map(n => document.querySelector(`input[name="${{n}}"]:checked`).value);
  document.getElementById('pickOut').textContent = '【新卡片系统体系定稿】 ' + vs.join(' ｜ ');
}}
document.querySelectorAll('.pick-box input').forEach(i => i.addEventListener('change', updatePick));
updatePick();

document.getElementById('btnCopy').addEventListener('click', async () => {{
  const txt = document.getElementById('pickOut').textContent;
  try {{ await navigator.clipboard.writeText(txt); }} catch {{
    const ta = document.createElement('textarea'); ta.value = txt;
    document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
  }}
  const tip = document.getElementById('copyTip');
  tip.classList.add('show');
  setTimeout(() => tip.classList.remove('show'), 2200);
}});
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    shutil.copy2(OUT_HTML, DESKTOP_HTML)
    print(f"OK: {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB) + copied to {DESKTOP_HTML}")


if __name__ == "__main__":
    main()
