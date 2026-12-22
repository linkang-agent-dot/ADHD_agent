# -*- coding: utf-8 -*-
"""生成《球星卡商业化与付费点 · 极简可视化版 v3》单文件 HTML。
少字、重视觉、自带可玩抽卡+回收保底+临门一脚付费模拟。
用法：python -X utf8 build_v3_monetization_html.py
"""
import base64
import io
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT_HTML = os.path.join(BASE, "球星卡付费点_v3_单文件.html")

IMG_PATHS = {
    "harp": r"C:\ADHD_agent\KB\产出-交互原型\X3_节日集卡册界面_20261026\美术_卡面v1\festival_card_c6_8.png",
    "tiamat1": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030\第一面_v5_窗边小憩\FINAL\img_memorial_card_111_face1.png",
    "tiamat2": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030\私密与剧情_v3_窗边\FINAL\img_memorial_card_111_face2.png",
    "queen1": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装前.png",
    "queen2": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装后.png",
    "knight": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\圣夜骑士_换装后_华丽坐骑_圣诞驯鹿.png",
    "amina1": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\FINAL_静态卡面\客户端\amina_fishing_face1.png",
    "amina2": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\FINAL_静态卡面\客户端\amina_fishing_face2.png",
}


def to_webp_b64(path, max_w=420, quality=82):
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
    imgs = {k: to_webp_b64(v, max_w=420, quality=82) for k, v in IMG_PATHS.items()}

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 球星卡｜付费点与吸引力（极简可视化版 v3）</title>
<style>
:root {{
  --bg: #0c0a08;
  --panel: #17130e;
  --panel2: #211a12;
  --line: #3b2d1e;
  --line-hi: #806035;
  --gold: #f4c977;
  --gold2: #ffe8b8;
  --text: #f0e6d6;
  --muted: #ab9b85;
  --t1: #5aa9ff;
  --t2: #c685ff;
  --t3: #ff9c47;
  --t4: #ff5d52;
  --green: #58d68d;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background: radial-gradient(900px 450px at 85% -5%, rgba(244,185,78,.14), transparent 60%), var(--bg);
  color: var(--text);
  font: 15px/1.5 "Microsoft YaHei", "PingFang SC", sans-serif;
}}
.nav {{
  position: sticky; top: 0; z-index: 50;
  background: rgba(12,10,8,.9); backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line);
}}
.nav-in {{
  max-width: 1180px; margin: 0 auto; padding: 10px 18px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}}
.nav-title {{ font-weight: 800; color: var(--gold2); font-size: 16px; display: flex; align-items: center; gap: 8px; }}
.nav-title .tag {{ background: linear-gradient(135deg,#d49234,#ffd98a); color: #191106; font-size: 11px; padding: 2px 8px; border-radius: 99px; font-weight: 900; }}
.nav-links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
.nav-links a {{
  color: var(--muted); text-decoration: none; font-size: 13px; padding: 5px 11px; border-radius: 8px;
  border: 1px solid transparent;
}}
.nav-links a:hover {{ color: var(--gold2); background: var(--panel2); border-color: var(--line); }}
.nav-links a.hi {{ color: var(--gold2); background: rgba(244,201,119,.13); border-color: var(--line-hi); font-weight: 700; }}

.wrap {{ max-width: 1180px; margin: 0 auto; padding: 22px 18px 80px; }}
section {{ margin-top: 34px; scroll-margin-top: 66px; }}
.sec-title {{
  display: flex; align-items: center; gap: 10px; margin: 0 0 14px;
  font-size: 20px; font-weight: 800; color: var(--gold2);
}}
.sec-title .num {{
  width: 26px; height: 26px; border-radius: 8px; display: grid; place-items: center;
  background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #171006; font-size: 13px; font-weight: 900;
}}
.sec-title small {{ font-size: 13px; color: var(--muted); font-weight: 400; }}

/* 屏1：左右破局对照 */
.vs-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
@media (max-width: 820px) {{ .vs-grid {{ grid-template-columns: 1fr; }} }}
.vs-card {{
  border-radius: 16px; padding: 18px 20px; display: grid; grid-template-columns: 116px 1fr; gap: 16px; align-items: center;
  border: 1px solid var(--line); background: var(--panel);
}}
.vs-card.old {{ border-color: rgba(255,93,82,.35); background: linear-gradient(155deg,#1d1210,#140e0c); }}
.vs-card.new {{ border-color: rgba(88,214,141,.5); background: linear-gradient(155deg,#162018,#14110c); }}
.vs-thumb {{
  width: 116px; height: 156px; border-radius: 10px; overflow: hidden; border: 1px solid var(--line-hi);
  background: #0b0907; position: relative;
}}
.vs-thumb img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.vs-thumb .stamp {{
  position: absolute; bottom: 6px; left: 6px; right: 6px; text-align: center;
  font-size: 11px; font-weight: 800; padding: 2px 4px; border-radius: 5px;
  background: rgba(0,0,0,.78); color: var(--gold2);
}}
.vs-head {{ font-size: 17px; font-weight: 800; margin-bottom: 10px; }}
.vs-card.old .vs-head {{ color: #ff9a92; }}
.vs-card.new .vs-head {{ color: #7ef0ae; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 7px; }}
.chip {{
  font-size: 12.5px; padding: 4px 10px; border-radius: 8px;
  background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.09);
}}
.chip b {{ color: var(--gold2); }}
.chip.bad b {{ color: #ff8e85; }}
.chip.good b {{ color: #7ef0ae; }}

/* 屏2：4档球星卡视觉墙 */
.tier-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 14px; }}
@media (max-width: 900px) {{ .tier-grid {{ grid-template-columns: repeat(2, minmax(0,1fr)); }} }}
.tier-card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 12px;
  display: flex; flex-direction: column; gap: 10px; transition: transform .2s;
}}
.tier-card:hover {{ transform: translateY(-4px); }}
.tier-card.t1 {{ border-color: rgba(90,169,255,.4); }}
.tier-card.t2 {{ border-color: rgba(198,133,255,.5); }}
.tier-card.t3 {{ border-color: rgba(255,156,71,.6); }}
.tier-card.t4 {{ border-color: rgba(255,93,82,.85); box-shadow: 0 0 24px rgba(255,93,82,.16); }}
.t-top {{ display: flex; justify-content: space-between; align-items: center; }}
.t-badge {{ font-size: 12px; font-weight: 900; padding: 2px 9px; border-radius: 99px; }}
.t1 .t-badge {{ background: rgba(90,169,255,.18); color: #8cc4ff; }}
.t2 .t-badge {{ background: rgba(198,133,255,.2); color: #dcb4ff; }}
.t3 .t-badge {{ background: rgba(255,156,71,.2); color: #ffc085; }}
.t4 .t-badge {{ background: linear-gradient(135deg,#e5463b,#f7b852); color: #1a0b06; }}
.t-role {{ font-size: 11.5px; color: var(--muted); }}

.card-art {{
  width: 100%; aspect-ratio: 3 / 4; border-radius: 11px; overflow: hidden; position: relative;
  background: #0d0a08; border: 2px solid var(--line);
}}
.t1 .card-art {{ border-color: var(--t1); }}
.t2 .card-art {{ border-color: var(--t2); }}
.t3 .card-art {{ border-color: var(--t3); }}
.t4 .card-art {{ border-color: var(--t4); box-shadow: 0 0 18px rgba(255,130,75,.3); }}
.card-art img {{ width: 100%; height: 100%; object-fit: cover; object-position: center top; display: block; }}
.foil-fx {{
  position: absolute; inset: 0; pointer-events: none; mix-blend-mode: color-dodge; opacity: .55;
  background: linear-gradient(125deg, transparent 15%, rgba(255,120,210,.32) 35%, rgba(90,240,255,.32) 50%, rgba(255,215,90,.35) 65%, transparent 85%);
  background-size: 240% 240%; animation: sweep 3.6s linear infinite;
}}
@keyframes sweep {{
  0% {{ background-position: 0% 0%; }}
  50% {{ background-position: 100% 100%; }}
  100% {{ background-position: 0% 0%; }}
}}
.t4-hud {{
  position: absolute; inset: 0; padding: 8px; display: flex; flex-direction: column; justify-content: space-between;
  background: linear-gradient(180deg, rgba(0,0,0,.55), transparent 28%, transparent 66%, rgba(12,6,4,.9));
}}
.t4-row {{ display: flex; justify-content: space-between; align-items: center; }}
.no-pill {{
  font-family: Consolas, monospace; font-size: 11.5px; font-weight: 900; color: #ffe6a3;
  background: rgba(35,16,8,.9); border: 1px solid #f4c977; padding: 1px 6px; border-radius: 5px;
}}
.st-pill {{
  font-size: 10px; font-weight: 900; color: #190e05; background: linear-gradient(135deg,#ffe08a,#f29636);
  padding: 1px 6px; border-radius: 4px;
}}
.sig-txt {{
  text-align: right; font-family: "Segoe Script", "KaiTi", cursive; font-style: italic;
  font-size: 17px; color: #fff4d2; text-shadow: 0 2px 8px rgba(255,180,60,.8), 0 1px 2px #000;
}}
.t-specs {{ display: flex; flex-direction: column; gap: 5px; font-size: 12.5px; }}
.t-spec {{ display: flex; justify-content: space-between; gap: 6px; border-bottom: 1px dashed rgba(255,255,255,.07); padding-bottom: 4px; }}
.t-spec:last-child {{ border-bottom: none; padding-bottom: 0; }}
.t-spec span:first-child {{ color: var(--muted); white-space: nowrap; }}
.t-spec span:last-child {{ color: var(--gold2); text-align: right; font-weight: 600; }}

/* 屏3：4层付费点墙 */
.pay-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 14px; }}
@media (max-width: 900px) {{ .pay-grid {{ grid-template-columns: repeat(2, minmax(0,1fr)); }} }}
.pay-card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 16px;
  display: flex; flex-direction: column; gap: 10px;
}}
.pay-card.hot {{ border-color: var(--gold); background: linear-gradient(160deg,#251b11,#16110c); }}
.pay-price {{ font-size: 24px; font-weight: 900; color: var(--gold2); letter-spacing: -.5px; }}
.pay-tier {{ font-size: 12px; color: var(--muted); margin-top: -6px; }}
.pay-sku {{
  background: rgba(244,201,119,.1); border: 1px solid rgba(244,201,119,.28);
  border-radius: 9px; padding: 8px 10px; font-size: 13px; color: var(--gold2); font-weight: 700;
}}
.pay-why {{ font-size: 12.5px; color: #d8cbb6; }}
.pay-why b {{ color: var(--green); }}

/* 交互试玩台 */
.sim {{
  margin-top: 18px; background: linear-gradient(160deg,#1b140e,#120e0a);
  border: 1px solid var(--line-hi); border-radius: 16px; padding: 18px 20px;
}}
.sim-head {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }}
.sim-head h3 {{ margin: 0; font-size: 16px; color: var(--gold2); }}
.sim-stats {{ display: flex; gap: 12px; flex-wrap: wrap; font-size: 13px; color: var(--muted); }}
.sim-stats b {{ color: var(--gold2); font-size: 15px; }}

.sim-body {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 18px; align-items: start; }}
@media (max-width: 900px) {{ .sim-body {{ grid-template-columns: 1fr; }} }}

.deck-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 10px; }}
.slot {{
  background: #120e0a; border: 1.5px solid var(--line); border-radius: 11px; padding: 7px; text-align: center;
  position: relative; transition: .2s;
}}
.slot.s-0 {{ opacity: .45; filter: grayscale(.85); }}
.slot.s-1 {{ border-color: var(--t1); }}
.slot.s-2 {{ border-color: var(--t2); }}
.slot.s-3 {{ border-color: var(--t3); box-shadow: 0 0 12px rgba(255,156,71,.2); }}
.slot.s-4 {{ border-color: var(--t4); box-shadow: 0 0 18px rgba(255,93,82,.35); }}
.slot img {{ width: 100%; aspect-ratio: 3/3.5; object-fit: cover; object-position: top; border-radius: 7px; display: block; }}
.slot-name {{ font-size: 12px; font-weight: 700; margin-top: 5px; color: var(--text); }}
.slot-lvl {{ font-size: 11px; font-weight: 800; }}
.s-0 .slot-lvl {{ color: var(--muted); }}
.s-1 .slot-lvl {{ color: var(--t1); }}
.s-2 .slot-lvl {{ color: var(--t2); }}
.s-3 .slot-lvl {{ color: var(--t3); }}
.s-4 .slot-lvl {{ color: #ff8c82; }}
.slot.pop {{ animation: pop .38s ease; }}
@keyframes pop {{ 0% {{ transform: scale(.92); }} 50% {{ transform: scale(1.06); }} 100% {{ transform: scale(1); }} }}

.sim-right {{ display: flex; flex-direction: column; gap: 12px; }}
.btns {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }}
.btn {{
  border: 1px solid var(--line-hi); background: var(--panel2); color: var(--text);
  border-radius: 10px; padding: 10px 12px; font-size: 13px; font-weight: 700; cursor: pointer;
  transition: .15s; text-align: center;
}}
.btn:hover {{ background: #312417; color: var(--gold2); }}
.btn.gold {{ background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #191106; border-color: #ffe2a3; }}
.btn.red {{ background: linear-gradient(135deg,#d44638,#f39a42); color: #1a0b05; border: none; }}
.btn.full {{ grid-column: 1 / -1; }}
.btn small {{ display: block; font-size: 11px; font-weight: 500; opacity: .85; margin-top: 2px; }}

.meter-box {{ background: #120e0a; border: 1px solid var(--line); border-radius: 11px; padding: 12px; display: flex; flex-direction: column; gap: 10px; }}
.meter-row {{ display: flex; flex-direction: column; gap: 5px; }}
.meter-top {{ display: flex; justify-content: space-between; font-size: 12.5px; }}
.bar {{ height: 11px; background: #261d14; border-radius: 99px; overflow: hidden; }}
.bar-fill {{ height: 100%; width: 0%; transition: width .28s; border-radius: 99px; }}
.bar-fill.t3 {{ background: linear-gradient(90deg,#e07d2c,#ffd070); }}
.bar-fill.t4 {{ background: linear-gradient(90deg,#d83c3c,#ff9a52,#ffe48a); }}

.trigger-banner {{
  display: none; border-radius: 10px; padding: 10px 12px; font-size: 13px; font-weight: 700;
  background: linear-gradient(135deg, rgba(255,93,82,.22), rgba(244,201,119,.18));
  border: 1px solid #ff8c7a; color: #ffe7bf;
  align-items: center; justify-content: space-between; gap: 10px;
}}
.trigger-banner.show {{ display: flex; }}

.social-banner {{
  display: none; border-radius: 10px; padding: 10px 12px; font-size: 12.5px;
  background: linear-gradient(135deg, rgba(88,214,141,.18), rgba(244,201,119,.15));
  border: 1px solid var(--green); color: #e8fff0;
}}
.social-banner.show {{ display: block; }}

.log {{
  background: #0e0b08; border: 1px solid var(--line); border-radius: 9px; padding: 9px 11px;
  font-size: 12px; color: var(--muted); min-height: 76px; max-height: 116px; overflow-y: auto;
  font-family: Consolas, "Microsoft YaHei", monospace;
}}

/* 屏4：3选1极简拍板 */
.pick-box {{ background: var(--panel); border: 1px solid var(--line-hi); border-radius: 16px; padding: 18px 20px; }}
.pick-row {{ padding: 11px 0; border-bottom: 1px dashed rgba(255,255,255,.08); display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap; }}
.pick-row:last-of-type {{ border-bottom: none; }}
.pick-q {{ font-weight: 800; color: var(--gold2); font-size: 15px; min-width: 170px; }}
.pick-opts {{ display: flex; gap: 8px; flex-wrap: wrap; flex: 1; }}
.pick-opt {{
  flex: 1; min-width: 220px;
  background: #120e0a; border: 1px solid var(--line); border-radius: 10px; padding: 9px 12px;
  cursor: pointer; display: flex; align-items: center; gap: 8px; font-size: 13px;
}}
.pick-opt:has(input:checked) {{ background: rgba(88,214,141,.15); border-color: var(--green); color: #eafff2; font-weight: 700; }}
.pick-opt input {{ accent-color: var(--green); margin: 0; }}
.out-line {{
  margin-top: 14px; background: #0e0b08; border: 1px solid var(--line-hi); border-radius: 10px;
  padding: 10px 13px; font-size: 13px; color: var(--gold2); font-family: Consolas, "Microsoft YaHei", monospace;
}}
.act-row {{ margin-top: 12px; display: flex; align-items: center; gap: 12px; }}
.tip {{ font-size: 12.5px; color: var(--green); opacity: 0; transition: .25s; }}
.tip.show {{ opacity: 1; }}
</style>
</head>
<body>

<nav class="nav">
  <div class="nav-in">
    <div class="nav-title"><span class="tag">v3 付费核心版</span> X3 球星卡｜怎么让人掏钱（少字直看版）</div>
    <div class="nav-links">
      <a href="#p1">① 为什么能赚大钱</a>
      <a href="#p2">② 4 档视觉质变</a>
      <a href="#p3">③ 4 层付费点 + 试玩</a>
      <a href="#p4" class="hi">④ 3 句定调</a>
    </div>
  </div>
</nav>

<div class="wrap">

  <!-- 屏1 -->
  <section id="p1" style="margin-top:4px;">
    <h2 class="sec-title"><span class="num">1</span>一句话破局：拿掉二手交易后，靠「抽人 + 档位质变 + 战力 + 晒卡」赚钱</h2>
    <div class="vs-grid">
      <div class="vs-card old">
        <div class="vs-thumb">
          <img src="{imgs['harp']}" alt="黑五静物竖琴">
          <div class="stamp">黑五 6★ 静物</div>
        </div>
        <div>
          <div class="vs-head">❌ 旧版为什么赚不到钱</div>
          <div class="chips">
            <div class="chip bad">抽的是<b>杯子/竖琴静物</b></div>
            <div class="chip bad">72h 现金仅 <b>$4,970</b></div>
            <div class="chip bad">中R 付费率 <b>8.8%</b></div>
            <div class="chip bad">70% 超R <b>72h 毕业停买</b></div>
            <div class="chip">反例：单一个 $49.99 皮肤包卖了 <b>$3,149</b></div>
          </div>
        </div>
      </div>

      <div class="vs-card new">
        <div class="vs-thumb">
          <img src="{imgs['queen2']}" alt="冰雪女王球星卡">
          <div class="stamp">No.001 亲签卡</div>
        </div>
        <div>
          <div class="vs-head">✅ 球星卡怎么立住高溢价</div>
          <div class="chips">
            <div class="chip good"><b>去等级·全看抽</b>（每一包都能爆顶档）</div>
            <div class="chip good"><b>抽女英雄/海妖</b>（高档 = 异画/动态/亲签）</div>
            <div class="chip good"><b>抽到即加战力</b>（塞德娜带战力销量 5 倍）</div>
            <div class="chip good"><b>重复卡回炉 → 高档随机包</b>（无限复购引擎）</div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- 屏2 -->
  <section id="p2">
    <h2 class="sec-title"><span class="num">2</span>4 档球星卡一眼对比 <small>无等级升级 · 每升一档有明确内容+工艺+战力质变 · 同角色只留最高档，其余全进回收</small></h2>
    <div class="tier-grid">
      <div class="tier-card t1">
        <div class="t-top"><span class="t-badge">T1 普卡 · Base</span><span class="t-role">走量 / 回收燃料</span></div>
        <div class="card-art"><img src="{imgs['queen1']}" alt="T1"></div>
        <div class="t-specs">
          <div class="t-spec"><span>内容</span><span>经典静态卡面</span></div>
          <div class="t-spec"><span>战力</span><span>基础图鉴属性</span></div>
          <div class="t-spec"><span>重复回收</span><span>+10 保底分</span></div>
        </div>
      </div>

      <div class="tier-card t2">
        <div class="t-top"><span class="t-badge">T2 闪卡 · Foil</span><span class="t-role">首盒破冰甜头</span></div>
        <div class="card-art"><img src="{imgs['amina1']}" alt="T2"><div class="foil-fx"></div></div>
        <div class="t-specs">
          <div class="t-spec"><span>内容</span><span>折射流光 + 专属语音</span></div>
          <div class="t-spec"><span>战力</span><span>中级属性（覆盖T1）</span></div>
          <div class="t-spec"><span>重复回收</span><span>+30 保底分</span></div>
        </div>
      </div>

      <div class="tier-card t3">
        <div class="t-top"><span class="t-badge">T3 珍藏 · Live</span><span class="t-role">整盒必出核心目标</span></div>
        <div class="card-art"><img src="{imgs['tiamat1']}" alt="T3"><div class="foil-fx"></div></div>
        <div class="t-specs">
          <div class="t-spec"><span>内容</span><span>动态演出 + 专属回忆</span></div>
          <div class="t-spec"><span>战力</span><span>高额属性 + 套装词条</span></div>
          <div class="t-spec"><span>重复回收</span><span>+100 保底分</span></div>
        </div>
      </div>

      <div class="tier-card t4">
        <div class="t-top"><span class="t-badge">T4 亲签编号 · Chase</span><span class="t-role">全服抢号终极Hit</span></div>
        <div class="card-art">
          <img src="{imgs['tiamat2']}" alt="T4">
          <div class="foil-fx"></div>
          <div class="t4-hud">
            <div class="t4-row"><span class="no-pill">No.001</span><span class="st-pill">2026.12·1ST</span></div>
            <div class="sig-txt">To Captain Lin</div>
          </div>
        </div>
        <div class="t-specs">
          <div class="t-spec"><span>内容</span><span>隐藏姿态 + 全球号 + 亲签</span></div>
          <div class="t-spec"><span>炫耀</span><span>联盟晒卡发红包 + 评级盒</span></div>
          <div class="t-spec"><span>重复回收</span><span>+200分（返65%终极槽!）</span></div>
        </div>
      </div>
    </div>
  </section>

  <!-- 屏3：付费点 + 真可点模拟器 -->
  <section id="p3">
    <h2 class="sec-title"><span class="num">3</span>4 层付费点地图 & 亲自点两下体验闭环 <small>为什么「保底 = 高档随机包」比自选更吸金</small></h2>

    <div class="pay-grid">
      <div class="pay-card">
        <div class="pay-price">$0.99 – $4.99</div>
        <div class="pay-tier">小R / 破冰层（拉付费率 8.8% → 20%+）</div>
        <div class="pay-sku">首盒必出 T2 闪卡 + 每日零售包</div>
        <div class="pay-why"><b>触发点：</b>第一盒立刻中闪卡 + 涨战力 + 听语音，尝到高光甜头</div>
      </div>

      <div class="pay-card hot">
        <div class="pay-price">$9.99 – $49.99</div>
        <div class="pay-tier">中大R 主力（补 $100–$300 空白）</div>
        <div class="pay-sku">Hobby 整盒(必出T3) + 通行证($19.99回收+30%)</div>
        <div class="pay-why"><b>触发点：</b>为「每盒保底 Hit」付溢价；多抽的人觉得不买通行证就亏</div>
      </div>

      <div class="pay-card hot">
        <div class="pay-price">$4.99 – $29.99</div>
        <div class="pay-tier">全 R 最高转化点（动态情景触发）</div>
        <div class="pay-sku">「保底差一口气」补炉冲刺包</div>
        <div class="pay-why"><b>触发点：</b>回收槽停在 <b>80%–95%</b>，再补 1 盒立刻炸高档随机包</div>
      </div>

      <div class="pay-card">
        <div class="pay-price">$99.99 – $500+</div>
        <div class="pay-tier">超R 深度（解决 72h 毕业停买）</div>
        <div class="pay-sku">整箱 Case + 首日抢 No.001~050 + T4 二次回炉</div>
        <div class="pay-why"><b>触发点：</b>抽到重复 T4 直接回吐 <b>65% 终极槽</b>，滚雪球再炸一包</div>
      </div>
    </div>

    <!-- 交互试玩台 -->
    <div class="sim">
      <div class="sim-head">
        <h3>🎮 亲自试玩：抽包 → 重复卡回炉 → 触发临门一脚付费 → 炸高档随机包</h3>
        <div class="sim-stats">
          <span>模拟花费：<b id="stSpend">$0</b></span>
          <span>待回收重复卡：<b id="stDup">0 张 (+0分)</b></span>
          <span>全套战力：<b id="stPow">+0%</b></span>
        </div>
      </div>

      <div class="sim-body">
        <div id="deckGrid" class="deck-grid"></div>

        <div class="sim-right">
          <div class="btns">
            <button id="btnRetail" class="btn">📦 零售包（钻石/免费）<small>3 张 · 主出 T1~2 · 欧皇爆 T3/4</small></button>
            <button id="btnHobby" class="btn gold">🎁 Hobby 整盒（$19.99）<small>5 张 · 必出≥1张T3 · 高率冲T4</small></button>
            <button id="btnRecycle" class="btn full">♻️ 一键回收重复卡 → 灌入保底槽</button>
          </div>

          <div class="meter-box">
            <div class="meter-row">
              <div class="meter-top"><span>中级保底槽（满 100 分 → 炸 <b>T3+ 随机包</b>）</span><b id="m3Txt">0 / 100</b></div>
              <div class="bar"><div id="m3Bar" class="bar-fill t3"></div></div>
            </div>
            <div class="meter-row">
              <div class="meter-top"><span>终极保底槽（满 300 分 → 炸 <b>必出 T4 亲签随机包</b>）</span><b id="m4Txt">0 / 300</b></div>
              <div class="bar"><div id="m4Bar" class="bar-fill t4"></div></div>
            </div>
            <div class="btns">
              <button id="btnPopT3" class="btn" disabled>🔥 炸开 T3+ 随机包</button>
              <button id="btnPopT4" class="btn red" disabled>👑 炸开必出 T4 亲签包</button>
            </div>
          </div>

          <div id="trigBox" class="trigger-banner">
            <span id="trigTxt">🔥 保底槽已达 85%！只差 45 分立刻炸包</span>
            <button id="btnPushPack" class="btn gold" style="padding:6px 10px;font-size:12px;">$9.99 补炉直炸</button>
          </div>

          <div id="socBox" class="social-banner"></div>

          <div id="simLog" class="log">👉 点上面「零售包」或「Hobby 整盒」试抽两把，再点「一键回收」看保底闭环。</div>
        </div>
      </div>
    </div>
  </section>

  <!-- 屏4：3 选 1 极简定调 -->
  <section id="p4">
    <h2 class="sec-title"><span class="num">4</span>只需定这 3 句，我就把精准数值表和落地方案算透</h2>
    <div class="pick-box">
      <div class="pick-row">
        <div class="pick-q">1. 球星卡装什么内容？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="q1" value="内容=纯女英雄/海妖典藏卡（高档解锁异画/动态/隐藏姿态/亲签）" checked> ⭐ 纯女英雄 / 海妖典藏卡（吸引力最强）</label>
          <label class="pick-opt"><input type="radio" name="q1" value="内容=T1~2沿用静物藏品，T3~4做成女英雄/海妖卡"> 混搭：T1~2 静物 + T3~4 英雄/海妖</label>
        </div>
      </div>

      <div class="pick-row">
        <div class="pick-q">2. 战力属性给多重？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="q2" value="属性=强实用路线（单卡高档永久战力 + 套装强词条）" checked> ⭐ 强实用路线（抽到高档即涨战力 + 套装词条）</label>
          <label class="pick-opt"><input type="radio" name="q2" value="属性=轻属性路线（同现役纪念卡，主靠内容与炫耀拉付费）"> 轻属性路线（主靠内容 + 编号签卡炫耀）</label>
        </div>
      </div>

      <div class="pick-row">
        <div class="pick-q">3. 商业化收入定位？</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="q3" value="定位=独立主力深坑新形式（对标福箱/大富翁，$300~$1000+深度）" checked> ⭐ 独立主力深坑（对标福箱/大富翁，$300–$1000+）</label>
          <label class="pick-opt"><input type="radio" name="q3" value="定位=升级版集卡册（中腰部 ARPC $10~$20，坑深 ~$200）"> 升级版集卡册（ARPC $10–$20，坑深 ~$200）</label>
        </div>
      </div>

      <div id="pickOut" class="out-line"></div>
      <div class="act-row">
        <button id="btnCopy" class="btn gold" style="padding:8px 16px;">📋 复制这 3 句发回对话</button>
        <span id="copyTip" class="tip">✅ 已复制，直接粘贴发我就行！</span>
      </div>
    </div>
  </section>

</div>

<script>
const HEROES = [
  {{ id: 0, name: '冰雪女王·爱莉希雅', img: "{imgs['queen2']}", tier: 0, serial: 0 }},
  {{ id: 1, name: '深渊提亚马特', img: "{imgs['tiamat2']}", tier: 0, serial: 0 }},
  {{ id: 2, name: '圣夜骑士·赛米拉', img: "{imgs['knight']}", tier: 0, serial: 0 }},
  {{ id: 3, name: '垂钓星辉·阿米娜', img: "{imgs['amina2']}", tier: 0, serial: 0 }},
  {{ id: 4, name: '霜月华裳·爱莉希雅', img: "{imgs['queen1']}", tier: 0, serial: 0 }},
  {{ id: 5, name: '窗边海妖·提亚马特', img: "{imgs['tiamat1']}", tier: 0, serial: 0 }}
];
const TIER_NAME = ['未拥有', 'T1 普卡', 'T2 闪卡', 'T3 动态珍藏', 'T4 全球亲签'];
const DUP_PTS = [0, 10, 30, 100, 200];
const POW_VAL = [0, 2, 6, 15, 35];

let spend = 0, dupCards = 0, dupPts = 0, m3 = 0, m4 = 0, nextSerial = 1;
const logs = [];

function addLog(msg) {{
  logs.unshift(msg);
  if (logs.length > 20) logs.pop();
  document.getElementById('simLog').innerHTML = logs.join('<br>');
}}

function renderSim(popIds = []) {{
  const grid = document.getElementById('deckGrid');
  grid.innerHTML = HEROES.map(h => `
    <div class="slot s-${{h.tier}} ${{popIds.includes(h.id) ? 'pop' : ''}}">
      <img src="${{h.img}}" alt="${{h.name}}">
      <div class="slot-name">${{h.name}}</div>
      <div class="slot-lvl">${{TIER_NAME[h.tier]}}${{h.serial ? ' · No.' + String(h.serial).padStart(3,'0') : ''}}</div>
    </div>
  `).join('');

  const totalPow = HEROES.reduce((s, h) => s + POW_VAL[h.tier], 0);
  document.getElementById('stSpend').textContent = '$' + spend.toFixed(2).replace(/\\.00$/, '');
  document.getElementById('stDup').textContent = `${{dupCards}} 张 (+${{dupPts}}分)`;
  document.getElementById('stPow').textContent = `+${{totalPow}}%`;

  document.getElementById('m3Txt').textContent = `${{m3}} / 100`;
  document.getElementById('m4Txt').textContent = `${{m4}} / 300`;
  document.getElementById('m3Bar').style.width = Math.min(100, m3) + '%';
  document.getElementById('m4Bar').style.width = Math.min(100, m4 / 3) + '%';

  document.getElementById('btnPopT3').disabled = m3 < 100;
  document.getElementById('btnPopT4').disabled = m4 < 300;

  const trig = document.getElementById('trigBox');
  const near4 = m4 >= 210 && m4 < 300;
  const near3 = m3 >= 70 && m3 < 100;
  if (near4 || near3) {{
    const need = near4 ? (300 - m4) : (100 - m3);
    const label = near4 ? '必出 T4 亲签包' : 'T3+ 随机包';
    document.getElementById('trigTxt').textContent = `🔥 保底槽就差 ${{need}} 分立刻炸「${{label}}」！（临门一脚触发）`;
    trig.classList.add('show');
  }} else {{
    trig.classList.remove('show');
  }}
}}

function giveCard(tier) {{
  const h = HEROES[Math.floor(Math.random() * HEROES.length)];
  if (tier > h.tier) {{
    if (h.tier > 0) {{ dupCards++; dupPts += DUP_PTS[h.tier]; }}
    h.tier = tier;
    let extra = '';
    if (tier === 4 && !h.serial) {{
      h.serial = nextSerial++;
      extra = ` [全球 No.${{String(h.serial).padStart(3,'0')}}]`;
      const soc = document.getElementById('socBox');
      soc.innerHTML = `🎉 <b>联盟晒卡触发：</b>你拆出【${{h.name}} · 全球 No.${{String(h.serial).padStart(3,'0')}} 亲签卡】！已发联盟红包，全盟可点开瞻仰你的签名卡！`;
      soc.classList.add('show');
    }}
    return {{ id: h.id, text: `✨升档 ${{h.name}} → ${{TIER_NAME[tier]}}${{extra}}` }};
  }} else {{
    dupCards++;
    dupPts += DUP_PTS[tier];
    return {{ id: h.id, text: `重复 ${{h.name}}(${{TIER_NAME[tier]}}) → 待回收+${{DUP_PTS[tier]}}分` }};
  }}
}}

function rollTier(probs) {{
  const r = Math.random();
  let acc = 0;
  for (let i = 0; i < probs.length; i++) {{
    acc += probs[i];
    if (r <= acc) return i + 1;
  }}
  return 1;
}}

document.getElementById('btnRetail').addEventListener('click', () => {{
  const res = [];
  for (let i = 0; i < 3; i++) res.push(giveCard(rollTier([0.74, 0.21, 0.045, 0.005])));
  addLog('📦 零售包：' + res.map(x => x.text).join(' ｜ '));
  renderSim(res.map(x => x.id));
}});

document.getElementById('btnHobby').addEventListener('click', () => {{
  spend += 19.99;
  const res = [];
  // 1张必出T3+(含15%爆T4) + 4张高概率
  res.push(giveCard(Math.random() < 0.16 ? 4 : 3));
  for (let i = 0; i < 4; i++) res.push(giveCard(rollTier([0.35, 0.43, 0.19, 0.03])));
  addLog('🎁 Hobby整盒($19.99)：' + res.map(x => x.text).join(' ｜ '));
  renderSim(res.map(x => x.id));
}});

document.getElementById('btnRecycle').addEventListener('click', () => {{
  if (dupPts <= 0) {{ addLog('♻️ 当前没有可回收的重复卡，先开包试试。'); return; }}
  const gain = dupPts;
  m3 += gain; m4 += gain;
  addLog(`♻️ 一键回收 ${{dupCards}} 张重复卡 → 中级/终极保底槽各 +${{gain}} 分！`);
  dupCards = 0; dupPts = 0;
  renderSim();
}});

document.getElementById('btnPopT3').addEventListener('click', () => {{
  if (m3 < 100) return;
  m3 -= 100;
  const r = giveCard(Math.random() < 0.22 ? 4 : 3);
  addLog('🔥 炸开【T3+ 随机包】：' + r.text);
  renderSim([r.id]);
}});

document.getElementById('btnPopT4').addEventListener('click', () => {{
  if (m4 < 300) return;
  m4 -= 300;
  const r = giveCard(4);
  addLog('👑 炸开【必出 T4 亲签随机包】：' + r.text + '（若重复立刻回吐200分=67%进度！）');
  renderSim([r.id]);
}});

document.getElementById('btnPushPack').addEventListener('click', () => {{
  spend += 9.99;
  m3 += 90; m4 += 90;
  addLog('⚡ 购买 $9.99 补炉冲刺包 → 保底槽 +90 分，立刻可炸高档包！');
  renderSim();
}});

renderSim();

// 3句定调复制
function updatePick() {{
  const vs = ['q1','q2','q3'].map(n => document.querySelector(`input[name="${{n}}"]:checked`).value);
  document.getElementById('pickOut').textContent = '【球星卡商业化定调】 ' + vs.join(' ｜ ');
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
    print(f"OK: wrote {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
