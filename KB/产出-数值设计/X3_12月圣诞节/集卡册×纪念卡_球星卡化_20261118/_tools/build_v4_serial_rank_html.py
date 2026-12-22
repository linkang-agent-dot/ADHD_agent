# -*- coding: utf-8 -*-
"""生成《球星卡 · 编(Serial) 与排行榜前三特卡 v4 极简可视化版》单文件 HTML。
少字、大图、可玩限量编余量抽卡 + 跨服榜前三抢位模拟。
用法：python -X utf8 build_v4_serial_rank_html.py
"""
import base64
import io
import os
import shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT_HTML = os.path.join(BASE, "球星卡_编与排行榜_v4_单文件.html")
DESKTOP_HTML = r"C:\Users\linkang\Desktop\球星卡_编与排行榜_v4.html"

IMG_PATHS = {
    "queen2": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装后.png",
    "knight": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\圣夜骑士_换装后_华丽坐骑_圣诞驯鹿.png",
    "tiamat2": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030\私密与剧情_v3_窗边\FINAL\img_memorial_card_111_face2.png",
    "amina2": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\FINAL_静态卡面\客户端\amina_fishing_face2.png",
}


def to_webp_b64(path, max_w=440, quality=84):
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
    imgs = {k: to_webp_b64(v) for k, v in IMG_PATHS.items()}

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 球星卡｜「编」体系 & 排行榜前三特卡（v4 极简版）</title>
<style>
:root {{
  --bg: #0b0907;
  --panel: #16120d;
  --panel2: #201912;
  --line: #3a2d1e;
  --line-hi: #876538;
  --gold: #f4c977;
  --gold2: #ffe8b8;
  --text: #f2e8d9;
  --muted: #ab9b85;
  --green: #58d68d;
  --red: #ff6257;
  --blue: #5aa9ff;
  --purple: #c685ff;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background: radial-gradient(950px 460px at 80% -10%, rgba(244,185,78,.15), transparent 60%), var(--bg);
  color: var(--text);
  font: 15px/1.5 "Microsoft YaHei", "PingFang SC", sans-serif;
}}
.nav {{
  position: sticky; top: 0; z-index: 50;
  background: rgba(11,9,7,.92); backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line);
}}
.nav-in {{
  max-width: 1180px; margin: 0 auto; padding: 10px 18px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}}
.nav-title {{ font-weight: 800; color: var(--gold2); font-size: 16px; display: flex; align-items: center; gap: 8px; }}
.nav-title .tag {{ background: linear-gradient(135deg,#e5463b,#f7b852); color: #190d05; font-size: 11px; padding: 2px 9px; border-radius: 99px; font-weight: 900; }}
.nav-links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
.nav-links a {{
  color: var(--muted); text-decoration: none; font-size: 13px; padding: 5px 11px; border-radius: 8px;
  border: 1px solid transparent;
}}
.nav-links a:hover {{ color: var(--gold2); background: var(--panel2); border-color: var(--line); }}
.nav-links a.hi {{ color: var(--gold2); background: rgba(244,201,119,.14); border-color: var(--line-hi); font-weight: 700; }}

.wrap {{ max-width: 1180px; margin: 0 auto; padding: 20px 18px 80px; }}
section {{ margin-top: 32px; scroll-margin-top: 66px; }}
.sec-title {{
  display: flex; align-items: center; gap: 10px; margin: 0 0 14px; flex-wrap: wrap;
  font-size: 20px; font-weight: 800; color: var(--gold2);
}}
.sec-title .num {{
  width: 26px; height: 26px; border-radius: 8px; display: grid; place-items: center;
  background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #171006; font-size: 13px; font-weight: 900;
}}
.sec-title small {{ font-size: 13px; color: var(--muted); font-weight: 400; }}

/* 屏1：编金字塔 + 3大特殊号 + 3种手游落法 */
.ladder {{
  display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 10px;
}}
@media (max-width: 860px) {{ .ladder {{ grid-template-columns: repeat(2, minmax(0,1fr)); }} }}
.lad-step {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 13px; padding: 13px;
  display: flex; flex-direction: column; gap: 6px; position: relative;
}}
.lad-step.s1 {{ border-color: rgba(150,150,150,.35); }}
.lad-step.s2 {{ border-color: rgba(90,169,255,.45); }}
.lad-step.s3 {{ border-color: rgba(255,165,70,.55); }}
.lad-step.s4 {{ border-color: rgba(244,201,119,.75); background: linear-gradient(160deg,#231a10,#14100b); }}
.lad-step.s5 {{
  border: 1.5px solid #ff6f59;
  background: linear-gradient(155deg, rgba(255,95,75,.16), rgba(244,201,119,.12), #15100b);
  box-shadow: 0 0 24px rgba(255,110,80,.2);
}}
.lad-code {{ font-family: Consolas, monospace; font-size: 22px; font-weight: 900; color: var(--gold2); }}
.s1 .lad-code {{ color: #c4b8a6; }}
.s2 .lad-code {{ color: #82bfff; }}
.s3 .lad-code {{ color: #ffba73; }}
.s5 .lad-code {{ background: linear-gradient(90deg,#ff8090,#ffe07d,#6fffe0,#8ec0ff); -webkit-background-clip: text; color: transparent; }}
.lad-name {{ font-size: 13.5px; font-weight: 800; color: var(--text); }}
.lad-sub {{ font-size: 12px; color: var(--muted); }}

.special-grid {{
  display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; margin-top: 14px;
}}
@media (max-width: 780px) {{ .special-grid {{ grid-template-columns: 1fr; }} }}
.sp-card {{
  background: var(--panel); border: 1px solid var(--line-hi); border-radius: 12px; padding: 13px 15px;
  display: flex; align-items: center; gap: 13px;
}}
.sp-stamp {{
  font-family: Consolas, monospace; font-weight: 900; font-size: 17px; padding: 8px 11px; border-radius: 9px;
  background: linear-gradient(135deg,#2e2011,#160f09); border: 1.5px solid var(--gold); color: var(--gold2);
  white-space: nowrap;
}}
.sp-card b {{ display: block; font-size: 14px; color: var(--gold2); }}
.sp-card span {{ font-size: 12.5px; color: var(--muted); }}

.opt3 {{
  display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; margin-top: 14px;
}}
@media (max-width: 820px) {{ .opt3 {{ grid-template-columns: 1fr; }} }}
.opt-card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 14px;
}}
.opt-card.rec {{ border-color: rgba(88,214,141,.65); background: linear-gradient(160deg,rgba(88,214,141,.09),#15110c); }}
.opt-head {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 6px; font-weight: 800; color: var(--gold2); font-size: 14px; }}
.badge {{ font-size: 11px; font-weight: 800; padding: 2px 7px; border-radius: 99px; white-space: nowrap; }}
.b-rec {{ background: rgba(88,214,141,.18); color: #84f2b3; border: 1px solid rgba(88,214,141,.45); }}
.b-hot {{ background: rgba(255,98,87,.18); color: #ff9c94; border: 1px solid rgba(255,98,87,.45); }}
.opt-card p {{ margin: 0; font-size: 12.5px; color: #d6c8b2; }}

/* 屏2：排行榜前三 3 张特卡 */
.top3-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 16px; }}
@media (max-width: 820px) {{ .top3-grid {{ grid-template-columns: 1fr; }} }}
.trophy-card {{
  background: var(--panel); border-radius: 16px; padding: 14px; border: 1.5px solid var(--line);
  display: flex; flex-direction: column; gap: 10px;
}}
.trophy-card.r1 {{ border-color: #ff7e66; box-shadow: 0 0 32px rgba(255,115,85,.22); background: linear-gradient(165deg,#251510,#140f0b); }}
.trophy-card.r2 {{ border-color: #d6a54a; background: linear-gradient(165deg,#1f1810,#14100b); }}
.trophy-card.r3 {{ border-color: #c28047; background: linear-gradient(165deg,#1d150f,#14100b); }}

.tr-head {{ display: flex; justify-content: space-between; align-items: center; }}
.tr-rank {{ font-size: 15px; font-weight: 900; }}
.r1 .tr-rank {{ color: #ffd98a; }}
.r2 .tr-rank {{ color: #e8cf9d; }}
.r3 .tr-rank {{ color: #e3b488; }}
.tr-serial {{ font-family: Consolas, monospace; font-weight: 900; font-size: 13px; padding: 2px 9px; border-radius: 6px; }}
.r1 .tr-serial {{ background: linear-gradient(90deg,#ff6a80,#ffd56b,#69ffd8,#7db9ff); color: #160c06; }}
.r2 .tr-serial {{ background: linear-gradient(135deg,#2b231b,#695029); color: #ffe4a3; border: 1px solid #d4a652; }}
.r3 .tr-serial {{ background: linear-gradient(135deg,#4f3218,#b57a3c); color: #fff0d0; }}

.tr-art {{
  width: 100%; aspect-ratio: 3/3.8; border-radius: 12px; overflow: hidden; position: relative;
  border: 2px solid var(--line-hi); background: #0c0907;
}}
.r1 .tr-art {{ border-color: #ff8669; }}
.tr-art img {{ width: 100%; height: 100%; object-fit: cover; object-position: top; display: block; }}
.fx-super {{
  position: absolute; inset: 0; pointer-events: none; mix-blend-mode: color-dodge; opacity: .65;
  background: conic-gradient(from 0deg at 50% 45%, rgba(255,70,130,.35), rgba(255,220,70,.35), rgba(70,255,200,.35), rgba(80,170,255,.35), rgba(210,90,255,.35), rgba(255,70,130,.35));
  animation: spin 8s linear infinite;
}}
.fx-black {{
  position: absolute; inset: 0; pointer-events: none; mix-blend-mode: screen; opacity: .5;
  background: repeating-linear-gradient(135deg, rgba(255,215,120,.26) 0 8px, transparent 8px 26px);
  background-size: 200% 200%; animation: sweep 4s linear infinite;
}}
.fx-gold {{
  position: absolute; inset: 0; pointer-events: none; mix-blend-mode: color-dodge; opacity: .5;
  background: linear-gradient(120deg, transparent 20%, rgba(255,210,100,.42) 48%, transparent 76%);
  background-size: 220% 220%; animation: sweep 3.2s linear infinite;
}}
@keyframes spin {{ from {{ transform: rotate(0deg) scale(1.6); }} to {{ transform: rotate(360deg) scale(1.6); }} }}
@keyframes sweep {{ 0% {{ background-position: 0% 0%; }} 50% {{ background-position: 100% 100%; }} 100% {{ background-position: 0% 0%; }} }}

.tr-hud {{
  position: absolute; inset: 0; padding: 10px; display: flex; flex-direction: column; justify-content: space-between;
  background: linear-gradient(180deg, rgba(0,0,0,.55), transparent 28%, transparent 64%, rgba(10,6,4,.92));
}}
.tr-hud-b {{ display: flex; justify-content: space-between; align-items: flex-end; }}
.tr-title {{ font-size: 13px; font-weight: 800; color: var(--gold2); }}
.tr-sig {{ font-family: "Segoe Script", "KaiTi", cursive; font-style: italic; font-size: 18px; color: #fff3cf; text-shadow: 0 2px 8px rgba(255,180,60,.8); }}

.tr-tags {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.tr-tag {{ font-size: 12px; padding: 3px 8px; border-radius: 7px; background: rgba(255,255,255,.06); color: #e2d5c0; }}
.tr-tag b {{ color: var(--gold2); }}

.mode-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 14px; }}
@media (max-width: 780px) {{ .mode-grid {{ grid-template-columns: 1fr; }} }}
.mode-box {{ background: var(--panel); border: 1px solid var(--line); border-radius: 13px; padding: 14px 16px; }}
.mode-box.rec {{ border-color: rgba(88,214,141,.6); background: linear-gradient(160deg,rgba(88,214,141,.08),#15110c); }}
.mode-box h4 {{ margin: 0 0 8px; font-size: 15px; color: var(--gold2); display: flex; align-items: center; justify-content: space-between; }}
.mode-line {{ display: flex; justify-content: space-between; font-size: 13px; padding: 5px 0; border-bottom: 1px dashed rgba(255,255,255,.08); }}
.mode-line:last-child {{ border-bottom: none; }}
.mode-line b {{ color: var(--gold2); }}

/* 屏3：互动模拟器（限编余量 + 跨服前5抢位） */
.sim-grid {{ display: grid; grid-template-columns: 1.05fr 1fr; gap: 16px; }}
@media (max-width: 880px) {{ .sim-grid {{ grid-template-columns: 1fr; }} }}
.sim-box {{ background: var(--panel); border: 1px solid var(--line-hi); border-radius: 15px; padding: 16px; }}
.sim-box h3 {{ margin: 0 0 12px; font-size: 15.5px; color: var(--gold2); display: flex; justify-content: space-between; align-items: center; }}

.pool-list {{ display: flex; flex-direction: column; gap: 8px; margin-bottom: 12px; }}
.pool-row {{
  background: #110d09; border: 1px solid var(--line); border-radius: 9px; padding: 8px 11px;
  display: flex; align-items: center; justify-content: space-between; gap: 10px; font-size: 13px;
}}
.pool-row b {{ color: var(--gold2); font-family: Consolas, monospace; }}
.pool-row .rem {{ font-weight: 800; color: var(--green); }}
.pool-row .rem.low {{ color: var(--red); }}

.btn-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-bottom: 10px; }}
.btn {{
  border: 1px solid var(--line-hi); background: var(--panel2); color: var(--text);
  border-radius: 10px; padding: 9px 11px; font-size: 13px; font-weight: 800; cursor: pointer; transition: .15s;
}}
.btn:hover {{ background: #312417; color: var(--gold2); }}
.btn.gold {{ background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #191106; border-color: #ffe2a3; }}
.btn.red {{ background: linear-gradient(135deg,#d84539,#f39a42); color: #190b05; border: none; }}
.btn small {{ display: block; font-size: 11px; font-weight: 500; opacity: .85; margin-top: 2px; }}

.pull-log {{
  background: #0e0b08; border: 1px solid var(--line); border-radius: 9px; padding: 9px 11px;
  font-size: 12px; color: var(--muted); min-height: 92px; max-height: 130px; overflow-y: auto;
  font-family: Consolas, "Microsoft YaHei", monospace;
}}

.rank-list {{ display: flex; flex-direction: column; gap: 7px; }}
.rk {{
  background: #110d09; border: 1px solid var(--line); border-radius: 10px; padding: 9px 12px;
  display: grid; grid-template-columns: 36px 1fr auto; gap: 10px; align-items: center; transition: .2s;
}}
.rk.me {{ border-color: var(--green); background: rgba(88,214,141,.11); }}
.rk.top3 {{ border-color: rgba(244,201,119,.55); }}
.rk-no {{ font-weight: 900; font-size: 15px; text-align: center; color: var(--muted); }}
.rk.r-1 .rk-no {{ color: #ffd978; font-size: 18px; }}
.rk.r-2 .rk-no {{ color: #e2d4be; font-size: 17px; }}
.rk.r-3 .rk-no {{ color: #df9f6c; font-size: 16px; }}
.rk-name {{ font-weight: 700; font-size: 13.5px; }}
.rk-rew {{ font-size: 11.5px; color: var(--gold); }}
.rk-pts {{ font-family: Consolas, monospace; font-weight: 800; font-size: 14px; color: var(--gold2); text-align: right; }}

/* 屏4：极简定调 */
.pick-box {{ background: var(--panel); border: 1px solid var(--line-hi); border-radius: 15px; padding: 16px 18px; }}
.pick-row {{ padding: 10px 0; border-bottom: 1px dashed rgba(255,255,255,.08); display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
.pick-row:last-of-type {{ border-bottom: none; }}
.pick-q {{ font-weight: 800; color: var(--gold2); font-size: 14.5px; min-width: 175px; }}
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
    <div class="nav-title"><span class="tag">v4 编 + 榜前三特卡</span> X3 球星卡｜调研与商业化闭环（极简版）</div>
    <div class="nav-links">
      <a href="#s1">① 真实球星卡「编」调研</a>
      <a href="#s2">② 排行榜前三 · 3 张特卡</a>
      <a href="#s3">③ 抢编 & 冲榜试玩</a>
      <a href="#s4" class="hi">④ 4 句拍板</a>
    </div>
  </div>
</nav>

<div class="wrap">

  <!-- 屏1：编调研 -->
  <section id="s1" style="margin-top:4px;">
    <h2 class="sec-title"><span class="num">1</span>真实球星卡的「编（Serial Numbering）」怎么玩最上头？ <small>印量阶梯 + 特殊号溢价 + 手游不卡死改法</small></h2>

    <!-- 5阶印量金字塔 -->
    <div class="ladder">
      <div class="lad-step s1">
        <div class="lad-code">无编</div>
        <div class="lad-name">Base 普卡 / 银闪</div>
        <div class="lad-sub">不限量 · 广度收集 & 回收燃料</div>
      </div>
      <div class="lad-step s2">
        <div class="lad-code">/99 · /50</div>
        <div class="lad-name">中编（蓝 / 紫折）</div>
        <div class="lad-sub">中大R 日常追编 · 如 <code>17/50</code></div>
      </div>
      <div class="lad-step s3">
        <div class="lad-code">/25 · /10</div>
        <div class="lad-name">小编（橙 / 黑金）</div>
        <div class="lad-sub">超R 抢编核心 · 整盒/回炉高档包出</div>
      </div>
      <div class="lad-step s4">
        <div class="lad-code">/5 · /3</div>
        <div class="lad-name">超小编（红金签）</div>
        <div class="lad-sub">全跨服组仅数张 · 终极回炉爆点</div>
      </div>
      <div class="lad-step s5">
        <div class="lad-code">1 / 1</div>
        <div class="lad-name">圣杯唯一编 Superfractor</div>
        <div class="lad-sub"><b>全组唯一 1 张！锁进排行榜前三特卡</b></div>
      </div>
    </div>

    <!-- 3种零成本特殊号溢价 -->
    <div class="special-grid">
      <div class="sp-card">
        <div class="sp-stamp">01 / 50</div>
        <div><b>首编 Alpha（首日抢号）</b><span>该档第 1 张 · 逼超R 活动开场 1 小时就冲</span></div>
      </div>
      <div class="sp-card">
        <div class="sp-stamp">50 / 50</div>
        <div><b>尾编 Omega（尾盘抢关门）</b><span>最后 1 张关门号 · 池子快空时再拉一波 FOMO</span></div>
      </div>
      <div class="sp-card">
        <div class="sp-stamp">07 / 50 ★</div>
        <div><b>本命号 Match（球衣号吻合）</b><span>编号 = 角色专属号 → 亮金色徽标，中R 欧皇晒爆群</span></div>
      </div>
    </div>

    <!-- 手游怎么落地不卡死 -->
    <div class="opt3">
      <div class="opt-card rec">
        <div class="opt-head"><span>落法 A｜跨服组「可见余量限编池」</span><span class="badge b-rec">推荐 · FOMO最强</span></div>
        <p>每跨服组共享池（实时显示 <code>/10 剩 3 张</code>）。<b>编抢光后不锁池，照常出「无编常规高档版」</b>——既保早抢紧迫感，又不妨碍后来人抽满战力！</p>
      </div>
      <div class="opt-card">
        <div class="opt-head"><span>落法 B｜按出卡顺序自动分档</span><span class="badge b-hot">零绝版风险</span></div>
        <p>前 10 个抽到顶档拿 <code>01/10~10/10</code>，11~50 名拿 <code>/50</code>，51 名后拿 <code>No.051</code>。省去余量池状态，但少了「剩最后 2 张冲尾编」的抢购感。</p>
      </div>
      <div class="opt-card">
        <div class="opt-head"><span>落法 C｜抽卡纯无编，编全放排行榜</span></div>
        <p>抽卡只看档位（T1~T4），所有限量编（<code>1/1</code>、<code>/3</code>、<code>/10</code>）只由排行榜结算发放。最简单，但削弱了开包当场出小编的暴击感。</p>
      </div>
    </div>
  </section>

  <!-- 屏2：排行榜前三 3 张特卡 -->
  <section id="s2">
    <h2 class="sec-title"><span class="num">2</span>排行榜前三 · 3 张特卡 <small>专治万圣福箱痛点「榜首无独占件，第 1 名花费少 38%」· 只做跨服榜（单服 68/102 服无人过线）</small></h2>

    <div class="top3-grid">
      <div class="trophy-card r1">
        <div class="tr-head"><span class="tr-rank">🥇 榜一独占圣杯</span><span class="tr-serial">1 / 1 · SUPERFRACTOR</span></div>
        <div class="tr-art">
          <img src="{imgs['queen2']}" alt="榜一特卡">
          <div class="fx-super"></div>
          <div class="tr-hud">
            <div style="display:flex;justify-content:space-between;"><span class="tr-serial">1/1</span><span style="font-size:11px;font-weight:900;background:#ffe082;color:#1b0f05;padding:2px 6px;border-radius:4px;">CHAMPION</span></div>
            <div class="tr-hud-b"><span class="tr-title">冰雪女王 · 唯一折光</span><span class="tr-sig">King Lin</span></div>
          </div>
        </div>
        <div class="tr-tags">
          <span class="tr-tag"><b>超级漩涡彩虹折光</b></span>
          <span class="tr-tag">全组唯一 1 张</span>
          <span class="tr-tag">全服走马灯 + 名片展位</span>
        </div>
      </div>

      <div class="trophy-card r2">
        <div class="tr-head"><span class="tr-rank">🥈 榜二黑金特卡</span><span class="tr-serial">1 / 1 · BLACK FINITE</span></div>
        <div class="tr-art">
          <img src="{imgs['knight']}" alt="榜二特卡">
          <div class="fx-black"></div>
          <div class="tr-hud">
            <div style="display:flex;justify-content:space-between;"><span class="tr-serial">1/1</span><span style="font-size:11px;font-weight:900;background:#e4cfa0;color:#1b0f05;padding:2px 6px;border-radius:4px;">TOP 2</span></div>
            <div class="tr-hud-b"><span class="tr-title">圣夜骑士 · 黑金碎钻</span><span class="tr-sig">Lord Alex</span></div>
          </div>
        </div>
        <div class="tr-tags">
          <span class="tr-tag"><b>黑金碎钻工艺</b></span>
          <span class="tr-tag">专属亚军钢印</span>
          <span class="tr-tag">联盟晒卡发红包</span>
        </div>
      </div>

      <div class="trophy-card r3">
        <div class="tr-head"><span class="tr-rank">🥉 榜三鎏金特卡</span><span class="tr-serial">1 / 1 · GOLD VINYL</span></div>
        <div class="tr-art">
          <img src="{imgs['tiamat2']}" alt="榜三特卡">
          <div class="fx-gold"></div>
          <div class="tr-hud">
            <div style="display:flex;justify-content:space-between;"><span class="tr-serial">1/1</span><span style="font-size:11px;font-weight:900;background:#e2a86e;color:#1b0f05;padding:2px 6px;border-radius:4px;">TOP 3</span></div>
            <div class="tr-hud-b"><span class="tr-title">深渊海妖 · 鎏金拉丝</span><span class="tr-sig">Duke Ken</span></div>
          </div>
        </div>
        <div class="tr-tags">
          <span class="tr-tag"><b>鎏金拉丝工艺</b></span>
          <span class="tr-tag">第 4 名 0 张特卡</span>
          <span class="tr-tag">死守前 3 拼刺刀线</span>
        </div>
      </div>
    </div>

    <!-- 两种发法对比 -->
    <div class="mode-grid">
      <div class="mode-box">
        <h4>发法 1｜冠亚季军各独占 1 张 <code>1/1</code> 特卡 <span class="badge b-hot">唯一性拉满</span></h4>
        <div class="mode-line"><span>第 1 名</span><b>独占【1/1 彩虹圣杯卡】（或 3 张里优先挑 1 张！）</b></div>
        <div class="mode-line"><span>第 2 名</span><b>独占【1/1 黑金特卡】（或剩 2 张挑 1）</b></div>
        <div class="mode-line"><span>第 3 名</span><b>独占【1/1 鎏金特卡】</b></div>
        <div class="mode-line"><span>4 ~ 20 名</span><span>发 <code>/20</code> 限量编普通顶档卡 + 养成大包（无特卡）</span></div>
      </div>

      <div class="mode-box rec">
        <h4>发法 2｜赢家通吃阶梯（1↔2↔3↔4 全线拼刺刀） <span class="badge b-rec">最能拉高榜一花费</span></h4>
        <div class="mode-line"><span>第 1 名</span><b>全拿 3 张特卡（印 <code>1/1</code> 或 <code>01/03</code> 首编 + 齐套强BUFF）</b></div>
        <div class="mode-line"><span>第 2 名</span><b>拿 2 张特卡（印 <code>02/03</code>）</b></div>
        <div class="mode-line"><span>第 3 名</span><b>拿 1 张特卡（印 <code>03/03</code> 尾编）</b></div>
        <div class="mode-line"><span>第 4 名</span><span><b>0 张特卡！</b>（只拿 <code>/20</code> 常规编）→ 3↔4 名必爆发血战</span></div>
      </div>
    </div>

    <div style="margin-top:10px;padding:10px 14px;border-radius:10px;background:rgba(255,98,87,.1);border:1px solid rgba(255,98,87,.35);font-size:12.5px;color:#f5d5d0;">
      <b>⚠️ 跨服榜计分防翻车铁律：</b>建议 <b>「开包 + 回收消费分占 80%（主力）+ 抽中编卡奖励分占 20%」</b>，绝不能纯按抽卡运气排榜，防止 $100 欧皇把 $2,000 超R 挤出前 3 砸盘。
    </div>
  </section>

  <!-- 屏3：实时抢编 & 冲榜试玩 -->
  <section id="s3">
    <h2 class="sec-title"><span class="num">3</span>试玩：亲手体验「抢最后几张限量编」+「跨服前 3 拼刺刀」</h2>
    <div class="sim-grid">
      <div class="sim-box">
        <h3><span>🎯 本跨服组限量编实时余量池</span><span style="font-size:12px;color:var(--muted)">15服一组 · 抢完转无编常规版</span></h3>
        <div class="pool-list">
          <div class="pool-row"><span>🔥 黑金小编 <b>/10</b>（保底高档包可出）</span><span id="rem10" class="rem low">剩 3 / 10</span></div>
          <div class="pool-row"><span>✨ 紫金中编 <b>/50</b>（Hobby整盒高率出）</span><span id="rem50" class="rem">剩 12 / 50</span></div>
          <div class="pool-row"><span>💎 蓝色普编 <b>/99</b>（零售/整盒均可出）</span><span id="rem99" class="rem">剩 31 / 99</span></div>
        </div>
        <div class="btn-row">
          <button id="btnBox" class="btn gold">🎁 开 Hobby 整盒 ($19.99)<small>+200 榜分 · 冲 /50 与 /10 编</small></button>
          <button id="btnCase" class="btn red">📦 开 Master 整箱 ($99.99)<small>+1200 榜分 · 必出编卡+回炉</small></button>
        </div>
        <div id="pullLog" class="pull-log">👉 点上面「开整盒 / 开整箱」，看怎么抢到 <b>尾编 Omega</b>、<b>本命号 ★</b> 并把榜分顶进前 3！</div>
      </div>

      <div class="sim-box">
        <h3><span>🏆 跨服球星卡收藏榜（前 3 拿特卡）</span><span id="myGap" style="font-size:12px;color:var(--red)">距第 3 名差 650 分</span></h3>
        <div id="rankList" class="rank-list"></div>
      </div>
    </div>
  </section>

  <!-- 屏4：极简4句拍板 -->
  <section id="s4">
    <h2 class="sec-title"><span class="num">4</span>4 句拍板，定完直接出精确数值表 & 落地拆分</h2>
    <div class="pick-box">
      <div class="pick-row">
        <div class="pick-q">1. 抽卡「编」怎么落？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="p1" value="编=跨服组实时余量限编(/99·/50·/10)，抢光掉无编常规版+首尾编/本命号标" checked> ⭐ 跨服组限编池（/99·/50·/10 + 首尾/本命号，抢光掉常规版）</label>
          <label class="pick-opt"><input type="radio" name="p1" value="编=按抽到顺序自动分档(前10拿/10、11-50拿/50、之后No.xxx)"> 按顺序自动分档（永不绝版）</label>
          <label class="pick-opt"><input type="radio" name="p1" value="编=抽卡不限编，限量编只放排行榜"> 抽卡无编，限量编全放排行榜</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">2. 榜前三 3 张特卡怎么给？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="p2" value="榜前三=赢家通吃阶梯(第1拿全3张、第2拿2张、第3拿1张、第4名0张)" checked> ⭐ 赢家通吃（第1拿全3张 / 第2拿2张 / 第3拿1张）</label>
          <label class="pick-opt"><input type="radio" name="p2" value="榜前三=各独占1张1/1特卡(榜一超级彩虹/榜二黑金/榜三鎏金，或按名次依次选卡)"> 各独占 1 张 1/1（榜一彩虹 / 榜二黑金 / 榜三鎏金）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">3. 排行榜怎么计分？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="p3" value="计分=开包与回收消费分占80%+抽中编卡加分占20%（防欧皇挤掉超R）" checked> ⭐ 80% 开包回收分 + 20% 编卡加分（稳护超R）</label>
          <label class="pick-opt"><input type="radio" name="p3" value="计分=纯开包与回收消耗积分排榜"> 纯消费/开包积分（绝对确定）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">4. 卡面内容 & 战力定位？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="p4" value="内容与定位=全女英雄/海妖典藏卡+强战力永久属性+独立主力深坑($300-$1500+)" checked> ⭐ 女英雄/海妖卡 + 强战力 + 独立主力深坑</label>
          <label class="pick-opt"><input type="radio" name="p4" value="内容与定位=女英雄/海妖卡+轻属性重炫耀+中腰部升级集卡册"> 女英雄/海妖卡 + 轻属性 + 中腰部升级</label>
        </div>
      </div>

      <div id="pickOut" class="out-line"></div>
      <div class="act-row">
        <button id="btnCopy" class="btn gold" style="padding:8px 16px;">📋 一键复制拍板发回对话</button>
        <span id="copyTip" class="tip">✅ 已复制！粘贴发我就开始落数值和工程方案。</span>
      </div>
    </div>
  </section>

</div>

<script>
let rem10 = 3, rem50 = 12, rem99 = 31;
let myScore = 1250;
const rivals = [
  {{ name: '【S308】DragonKing', score: 3400, me: false }},
  {{ name: '【S315】Valkyrie', score: 2600, me: false }},
  {{ name: '【S302】ShadowLord', score: 1900, me: false }},
  {{ name: '【S319】NightFox', score: 1450, me: false }},
  {{ name: '你（Captain Lin）', score: 1250, me: true }}
];
const logs = [];

function log(t) {{
  logs.unshift(t);
  if (logs.length > 14) logs.pop();
  document.getElementById('pullLog').innerHTML = logs.join('<br>');
}}

function drawSerial(pool) {{
  if (pool === 10) {{
    if (rem10 <= 0) return '无编常规 T4（/10 已抢空，仍获完整战力）';
    const no = 11 - rem10; rem10--;
    const sp = no === 10 ? ' 🔥尾编 OMEGA!' : (no === 7 ? ' ★本命号!' : '');
    return `黑金小编 <b>${{String(no).padStart(2,'0')}}/10</b>${{sp}}`;
  }}
  if (pool === 50) {{
    if (rem50 <= 0) return '无编常规 T3（/50 已抢空）';
    const no = 51 - rem50; rem50--;
    const sp = no === 50 ? ' 🔥尾编 OMEGA!' : (no === 42 ? ' ★本命号!' : '');
    return `紫金中编 <b>${{no}}/50</b>${{sp}}`;
  }}
  if (rem99 <= 0) return '无编 T2 闪卡';
  const no = 100 - rem99; rem99--;
  const sp = no === 99 ? ' 🔥尾编 OMEGA!' : '';
  return `蓝色普编 <b>${{no}}/99</b>${{sp}}`;
}}

function render() {{
  const r10 = document.getElementById('rem10');
  r10.textContent = rem10 > 0 ? `剩 ${{rem10}} / 10` : '已抢空（转常规版）';
  r10.className = 'rem ' + (rem10 <= 3 ? 'low' : '');

  const r50 = document.getElementById('rem50');
  r50.textContent = rem50 > 0 ? `剩 ${{rem50}} / 50` : '已抢空（转常规版）';
  r50.className = 'rem ' + (rem50 <= 5 ? 'low' : '');

  document.getElementById('rem99').textContent = rem99 > 0 ? `剩 ${{rem99}} / 99` : '已抢空';

  rivals.find(x => x.me).score = myScore;
  const sorted = [...rivals].sort((a, b) => b.score - a.score);
  const myIdx = sorted.findIndex(x => x.me);
  const gapEl = document.getElementById('myGap');
  if (myIdx === 0) {{
    gapEl.textContent = '👑 当前第 1 名！独占 1/1 圣杯 / 全拿 3 张特卡';
    gapEl.style.color = '#58d68d';
  }} else if (myIdx <= 2) {{
    gapEl.textContent = `🔥 当前第 ${{myIdx+1}} 名（在特卡区！距前一名差 ${{sorted[myIdx-1].score - myScore}} 分）`;
    gapEl.style.color = '#f4c977';
  }} else {{
    gapEl.textContent = `⚠️ 当前第 ${{myIdx+1}} 名（0 张特卡！距第 3 名差 ${{sorted[2].score - myScore}} 分）`;
    gapEl.style.color = '#ff6257';
  }}

  const rews = ['🥇 榜一：1/1 彩虹圣杯 / 全 3 张特卡', '🥈 榜二：1/1 黑金 / 2 张特卡', '🥉 榜三：1/1 鎏金 / 1 张特卡', '第 4 名：0 张特卡（仅 /20 常规编）', '第 5 名：0 张特卡'];
  document.getElementById('rankList').innerHTML = sorted.map((p, i) => `
    <div class="rk r-${{i+1}} ${{p.me ? 'me' : ''}} ${{i < 3 ? 'top3' : ''}}">
      <div class="rk-no">#${{i+1}}</div>
      <div>
        <div class="rk-name">${{p.name}}</div>
        <div class="rk-rew">${{rews[i]}}</div>
      </div>
      <div class="rk-pts">${{p.score.toLocaleString()}} 分</div>
    </div>
  `).join('');
}}

document.getElementById('btnBox').addEventListener('click', () => {{
  let bonus = 0;
  const r = Math.random();
  let hit = '';
  if (r < 0.25) {{ hit = drawSerial(10); bonus = 150; }}
  else if (r < 0.72) {{ hit = drawSerial(50); bonus = 60; }}
  else {{ hit = drawSerial(99); bonus = 20; }}
  myScore += 200 + bonus;
  log(`🎁 开 Hobby 整盒：爆出 ${{hit}} ｜ 榜分 +${{200+bonus}}`);
  render();
}});

document.getElementById('btnCase').addEventListener('click', () => {{
  const h1 = drawSerial(10);
  const h2 = drawSerial(50);
  myScore += 1200 + 210;
  log(`📦 开 Master 整箱：必出 ${{h1}} + ${{h2}} ｜ 榜分 +1,410`);
  render();
}});

render();

function updatePick() {{
  const vs = ['p1','p2','p3','p4'].map(n => document.querySelector(`input[name="${{n}}"]:checked`).value);
  document.getElementById('pickOut').textContent = '【球星卡 v4 编+榜拍板】 ' + vs.join(' ｜ ');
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
