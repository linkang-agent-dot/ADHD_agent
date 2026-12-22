# -*- coding: utf-8 -*-
"""生成《球星卡 · 养成线体系框架 v5（纯养成、不谈获取、极简少字）》单文件 HTML。
含：点-线-面-槽四层架构图 + 5大养成架构选择题 + 对标现役纪念卡数值的可交互属性/卡槽沙盘。
用法：python -X utf8 build_v5_progression_html.py
"""
import base64
import io
import os
import shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT_HTML = os.path.join(BASE, "球星卡_养成线体系_v5_单文件.html")
DESKTOP_HTML = r"C:\Users\linkang\Desktop\球星卡_养成线体系_v5.html"

IMG_PATHS = {
    "queen2": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装后.png",
    "knight": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\圣夜骑士_换装后_华丽坐骑_圣诞驯鹿.png",
    "tiamat2": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030\私密与剧情_v3_窗边\FINAL\img_memorial_card_111_face2.png",
    "amina2": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\FINAL_静态卡面\客户端\amina_fishing_face2.png",
    "queen1": r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装前.png",
    "tiamat1": r"C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030\第一面_v5_窗边小憩\FINAL\img_memorial_card_111_face1.png",
}


def to_webp_b64(path, max_w=320, quality=82):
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
<title>X3 球星卡｜养成线体系设计（v5 · 先定养成、不谈获取）</title>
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
  --t1: #5aa9ff;
  --t2: #c685ff;
  --t3: #ff9c47;
  --t4: #ff5d52;
  --sp: #ffe078;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0;
  background: radial-gradient(950px 460px at 80% -10%, rgba(244,185,78,.14), transparent 60%), var(--bg);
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
.nav-title .tag {{ background: linear-gradient(135deg,#3ea66b,#7aeaa7); color: #091910; font-size: 11px; padding: 2px 9px; border-radius: 99px; font-weight: 900; }}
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

/* 屏1：四层骨架 */
.arch-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 12px; }}
@media (max-width: 860px) {{ .arch-grid {{ grid-template-columns: repeat(2, minmax(0,1fr)); }} }}
.arch-card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 15px;
  display: flex; flex-direction: column; gap: 8px; position: relative;
}}
.arch-card.hi {{ border-color: var(--gold); background: linear-gradient(160deg,#231a11,#15100b); }}
.arch-k {{ font-size: 12px; font-weight: 900; color: var(--gold); letter-spacing: .5px; }}
.arch-t {{ font-size: 17px; font-weight: 800; color: var(--gold2); }}
.arch-list {{ display: flex; flex-direction: column; gap: 5px; font-size: 12.5px; color: #dcd0bc; }}
.arch-list span {{ background: rgba(255,255,255,.05); padding: 4px 8px; border-radius: 7px; }}
.arch-list span b {{ color: var(--green); }}
.arch-foot {{ margin-top: auto; padding-top: 8px; border-top: 1px dashed rgba(255,255,255,.09); font-size: 12px; color: var(--muted); }}

.anchor-bar {{
  margin-top: 12px; background: #13100c; border: 1px solid var(--line-hi); border-radius: 11px;
  padding: 10px 14px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
  font-size: 13px; color: #ddd0bc;
}}
.anchor-bar b {{ color: var(--gold2); }}

/* 屏2：5大体系选择题 */
.q-grid {{ display: flex; flex-direction: column; gap: 12px; }}
.q-card {{
  background: var(--panel); border: 1px solid var(--line); border-radius: 13px; padding: 14px 16px;
}}
.q-head {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; flex-wrap: wrap; }}
.q-head h3 {{ margin: 0; font-size: 15.5px; color: var(--gold2); }}
.q-head span {{ font-size: 12px; color: var(--muted); }}
.opts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; }}
.opt {{
  background: #110d09; border: 1px solid var(--line); border-radius: 10px; padding: 11px 13px;
}}
.opt.rec {{ border-color: rgba(88,214,141,.65); background: linear-gradient(160deg,rgba(88,214,141,.09),#13100b); }}
.opt-t {{ font-weight: 800; font-size: 13.5px; color: var(--gold2); display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 5px; }}
.badge {{ font-size: 11px; font-weight: 800; padding: 1px 7px; border-radius: 99px; white-space: nowrap; }}
.b-rec {{ background: rgba(88,214,141,.18); color: #84f2b3; border: 1px solid rgba(88,214,141,.45); }}
.b-ref {{ background: rgba(244,201,119,.15); color: var(--gold2); border: 1px solid rgba(244,201,119,.35); }}
.opt p {{ margin: 0; font-size: 12.5px; color: #d3c5b0; }}

/* 屏3：可交互属性 & 卡槽沙盘 */
.sand-grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 16px; align-items: start; }}
@media (max-width: 900px) {{ .sand-grid {{ grid-template-columns: 1fr; }} }}
.sand-box {{ background: var(--panel); border: 1px solid var(--line-hi); border-radius: 15px; padding: 16px; }}
.sand-head {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }}
.sand-head h3 {{ margin: 0; font-size: 15.5px; color: var(--gold2); }}

.cards6 {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 10px; }}
.scard {{
  background: #110d09; border: 1.5px solid var(--line); border-radius: 11px; padding: 8px;
  display: flex; flex-direction: column; gap: 6px; transition: .15s;
}}
.scard.lv-0 {{ opacity: .55; }}
.scard.lv-1 {{ border-color: var(--t1); }}
.scard.lv-2 {{ border-color: var(--t2); }}
.scard.lv-3 {{ border-color: var(--t3); }}
.scard.lv-4 {{ border-color: var(--t4); }}
.scard.lv-5 {{ border-color: var(--sp); box-shadow: 0 0 18px rgba(255,224,120,.25); }}
.scard.slotted {{ box-shadow: 0 0 0 2px var(--green) inset; }}
.scard-img {{ width: 100%; aspect-ratio: 3/3.3; border-radius: 7px; overflow: hidden; position: relative; background: #0a0806; cursor: pointer; }}
.scard-img img {{ width: 100%; height: 100%; object-fit: cover; object-position: top; display: block; }}
.scard-img .tag-slot {{
  position: absolute; top: 5px; left: 5px; font-size: 10px; font-weight: 900; padding: 1px 6px; border-radius: 5px;
  background: var(--green); color: #07190e; display: none;
}}
.scard.slotted .tag-slot {{ display: inline-block; }}
.scard-img .tag-ser {{
  position: absolute; top: 5px; right: 5px; font-family: Consolas, monospace; font-size: 10px; font-weight: 900;
  padding: 1px 5px; border-radius: 5px; background: rgba(25,14,6,.9); color: var(--gold2); border: 1px solid var(--gold);
  display: none;
}}
.scard.has-ser .tag-ser {{ display: inline-block; }}
.scard-name {{ font-size: 12px; font-weight: 700; display: flex; justify-content: space-between; align-items: center; }}
.scard-ctrl {{ display: flex; gap: 4px; flex-wrap: wrap; }}
.mini-btn {{
  flex: 1; font-size: 11px; padding: 3px 4px; border-radius: 6px; border: 1px solid var(--line);
  background: var(--panel2); color: var(--text); cursor: pointer; font-weight: 700;
}}
.mini-btn:hover {{ border-color: var(--gold); color: var(--gold2); }}
.mini-btn.on {{ background: rgba(88,214,141,.2); border-color: var(--green); color: #9cf5be; }}

.stat-stack {{ display: flex; flex-direction: column; gap: 10px; }}
.stat-card {{ background: #110d09; border: 1px solid var(--line); border-radius: 11px; padding: 12px 13px; }}
.stat-card.hi {{ border-color: var(--green); background: rgba(88,214,141,.07); }}
.stat-label {{ font-size: 12px; color: var(--muted); display: flex; justify-content: space-between; }}
.stat-val {{ font-size: 22px; font-weight: 900; color: var(--gold2); margin: 3px 0; }}
.stat-sub {{ font-size: 12px; color: #cfc2ad; }}
.slot-pills {{ display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }}
.slot-pill {{
  font-size: 11.5px; padding: 4px 8px; border-radius: 7px; border: 1px solid var(--line-hi);
  background: var(--panel2); color: var(--gold2);
}}
.slot-pill.empty {{ border-style: dashed; border-color: var(--line); color: var(--muted); background: transparent; }}

.preset-row {{ display: flex; gap: 6px; flex-wrap: wrap; }}
.btn {{
  border: 1px solid var(--line-hi); background: var(--panel2); color: var(--text);
  border-radius: 8px; padding: 6px 11px; font-size: 12px; font-weight: 700; cursor: pointer;
}}
.btn:hover {{ background: #302418; color: var(--gold2); }}
.btn.gold {{ background: linear-gradient(135deg,#c98c35,#f5cc7b); color: #191106; border-color: #ffe2a3; }}

/* 屏4：5句定调 */
.pick-box {{ background: var(--panel); border: 1px solid var(--line-hi); border-radius: 15px; padding: 16px 18px; }}
.pick-row {{ padding: 9px 0; border-bottom: 1px dashed rgba(255,255,255,.08); display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
.pick-row:last-of-type {{ border-bottom: none; }}
.pick-q {{ font-weight: 800; color: var(--gold2); font-size: 14px; min-width: 175px; }}
.pick-opts {{ display: flex; gap: 8px; flex-wrap: wrap; flex: 1; }}
.pick-opt {{
  flex: 1; min-width: 205px; background: #110d09; border: 1px solid var(--line); border-radius: 9px;
  padding: 7px 11px; cursor: pointer; display: flex; align-items: center; gap: 7px; font-size: 12.5px;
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
    <div class="nav-title"><span class="tag">v5 养成线体系</span> X3 球星卡｜先定养成骨架（不谈获取）</div>
    <div class="nav-links">
      <a href="#s1">① 四层养成骨架</a>
      <a href="#s2">② 5 个体系抉择</a>
      <a href="#s3">③ 属性与卡槽沙盘</a>
      <a href="#s4" class="hi">④ 5 句定调</a>
    </div>
  </div>
</nav>

<div class="wrap">

  <!-- 屏1：四层养成骨架 -->
  <section id="s1" style="margin-top:4px;">
    <h2 class="sec-title"><span class="num">1</span>无等级球星卡的养成骨架：点 → 线 → 面 → 槽 <small>旧卡永不贬值 · 新卡必须继续追 · 数值不会失控膨胀</small></h2>

    <div class="arch-grid">
      <div class="arch-card">
        <div class="arch-k">LAYER 1 · 点（单卡）</div>
        <div class="arch-t">档位替代等级</div>
        <div class="arch-list">
          <span>无 LV1~6，直接分 <b>T1~T4 + 榜特卡</b></span>
          <span>获得即激活<b>永久基础属性</b></span>
          <span>高档位解锁异画 / 动态 / 亲签</span>
        </div>
        <div class="arch-foot">作用：每拿一张高档卡立刻涨战力</div>
      </div>

      <div class="arch-card">
        <div class="arch-k">LAYER 2 · 线（套装）</div>
        <div class="arch-t">主题套组羁绊</div>
        <div class="arch-list">
          <span>每期 6~12 张拆成 <b>2~3 套羁绊</b></span>
          <span>凑齐同组激活<b>强力套装属性</b></span>
          <span><b>木桶递进：</b>全组 T2 / T3 / T4 三档</span>
        </div>
        <div class="arch-foot">作用：逼玩家补齐短板，不止停在单卡</div>
      </div>

      <div class="arch-card">
        <div class="arch-k">LAYER 3 · 面（总册）</div>
        <div class="arch-t">跨期收藏家等级</div>
        <div class="arch-list">
          <span>所有期数卡 + 编 + 特卡统一算<b>收藏分</b></span>
          <span>推高永久<b>收藏家等级</b>给全兵种属性</span>
          <span>解锁更多<b>核心卡槽</b>与专属头衔</span>
        </div>
        <div class="arch-foot">作用：长线留存底座，期期可叠加</div>
      </div>

      <div class="arch-card hi">
        <div class="arch-k">LAYER 4 · 槽（防膨胀核心）</div>
        <div class="arch-t">3~6 个核心珍藏槽</div>
        <div class="arch-list">
          <span>仅<b>上槽的卡</b>激活<b>顶级稀有词条</b></span>
          <span>如：全伤害+X% / 出征上限 / 集结攻防</span>
          <span><b>同时外显在个人名片 & 排行榜</b></span>
        </div>
        <div class="arch-foot">作用：槽位硬封顶防膨胀，新期强卡必换槽！</div>
      </div>
    </div>

    <div class="anchor-bar">
      <span>📌 <b>X3 现役数值参照（实查 MemorialCardLevel.tsv）：</b>1 张老纪念卡满级 LV6 = <b>单一兵种攻击 +60%</b>（战力 24,000）</span>
      <span>💡 <b>防膨胀红线：</b>球星卡一期多张 → 单卡拆小（+2%~15%），把重头放进<b>套装羁绊</b>与<b>有限卡槽</b></span>
    </div>
  </section>

  <!-- 屏2：5 个核心架构选择题 -->
  <section id="s2">
    <h2 class="sec-title"><span class="num">2</span>定养成线只需拍这 5 个架构抉择 <small>全部选项并列（含竞品原版），先定结构再算具体数字</small></h2>

    <div class="q-grid">
      <div class="q-card">
        <div class="q-head"><h3>抉择 1｜属性生效方式：纯被动图鉴 vs 永久底盘+有限卡槽</h3><span>决定一年后战力崩不崩、新期卡卖不卖得动</span></div>
        <div class="opts">
          <div class="opt">
            <div class="opt-t"><span>A｜纯永久被动图鉴（同现役老纪念卡）</span></div>
            <p>拿到即永久生效，没有卡槽概念。最简单，但出 6 期后老大佬属性堆爆，且新卡缺乏「换代刚需」。</p>
          </div>
          <div class="opt rec">
            <div class="opt-t"><span>B｜永久图鉴底盘 + 3~6 个核心珍藏槽</span><span class="badge b-rec">推荐</span></div>
            <p>基础攻防血永久累加（老卡不贬值）；<b>顶级稀有词条（增伤/出征上限/海妖专精）只由上槽卡生效</b>，槽位硬上限防膨胀 + 个人名片直接展示这几张卡！</p>
          </div>
        </div>
      </div>

      <div class="q-card">
        <div class="q-head"><h3>抉择 2｜同角色多档位（T1/T2/T3/T4）怎么累加属性？</h3><span>决定单角色养成深度</span></div>
        <div class="opts">
          <div class="opt rec">
            <div class="opt-t"><span>A｜只取最高档覆盖</span><span class="badge b-rec">推荐 · 清晰</span></div>
            <p>同角色在卡册里占 1 格，拿到更高档自动升级替换属性（例：T1 +2% → T2 +5% → T3 +10% → T4 +15%），低档不再留存。</p>
          </div>
          <div class="opt">
            <div class="opt-t"><span>B｜每档独立点亮累加（球星卡 Rainbow / SS 普金钻）</span><span class="badge b-ref">竞品原版</span></div>
            <p>同角色的 T1/T2/T3/T4 各自占 1 格、属性分别叠加，凑齐某角色全 4 档额外给「彩虹满编奖」。坑更深但界面格子 ×4。</p>
          </div>
        </div>
      </div>

      <div class="q-card">
        <div class="q-head"><h3>抉择 3｜「编（/99 · /50 · /10 · 1/1）」给不给养成数值？</h3><span>平衡付费爆发力 vs 普通玩家接受度</span></div>
        <div class="opts">
          <div class="opt">
            <div class="opt-t"><span>A｜纯荣誉 0 属性</span></div>
            <p>有编/无编战力完全一样，只靠卡面印号和名录炫耀。最公平，但 SLG 大佬可能缺乏硬动力抢小编。</p>
          </div>
          <div class="opt rec">
            <div class="opt-t"><span>B｜加「收藏分倍率」+ 极轻度专属小词条</span><span class="badge b-rec">推荐 · 最稳</span></div>
            <p>有编卡基础属性与无编同档一致，但<b>收藏分 ×1.5~3 倍</b>（更快推高收藏家总等级解锁卡槽）+ 首编/尾编/1/1 给小幅荣誉词条（如行军速度/伤害+1~2%）。</p>
          </div>
          <div class="opt">
            <div class="opt-t"><span>C｜编越小战力越高（硬核分层）</span><span class="badge b-ref">Sorare/BUNT式</span></div>
            <p>无编 &lt; /99 &lt; /50 &lt; /10 &lt; 1/1 直接拉开硬战斗属性差距。超R 爆发最强，但需严控普通玩家挫败感。</p>
          </div>
        </div>
      </div>

      <div class="q-card">
        <div class="q-head"><h3>抉择 4｜套装羁绊的激活规则（点亮即给 vs 木桶短板）</h3><span>决定玩家是「随便拿几张」还是「必须整组拉满」</span></div>
        <div class="opts">
          <div class="opt">
            <div class="opt-t"><span>A｜点亮齐套即给固定奖（不看档位）</span></div>
            <p>全组只要拿到 T1 就算齐套。中低R 友好，但高档卡缺乏套装拉动。</p>
          </div>
          <div class="opt rec">
            <div class="opt-t"><span>B｜木桶递进（套装等级 = 套内最低档位）</span><span class="badge b-rec">推荐 · P&amp;S原版</span></div>
            <p>全组 T1+ 激活套装 1 档 → 全组 T2+ 激活 2 档 → 全组 T3+ 激活 3 档 → 全组 T4 激活终极套装！差一张 T3 就能把全组套装顶上去，养成目标感极强。</p>
          </div>
        </div>
      </div>

      <div class="q-card">
        <div class="q-head"><h3>抉择 5｜和 X3 现役「老纪念卡（LV1~6）」的关系？</h3><span>决定系统归属与长线扩张空间</span></div>
        <div class="opts">
          <div class="opt rec">
            <div class="opt-t"><span>A｜并入纪念卡大系统，新增「典藏球星卡」页签</span><span class="badge b-rec">推荐 · 无缝</span></div>
            <p>老纪念卡保持 LV1~6 不动；新球星卡挂同入口的新页签，老纪念卡也可折算进「总收藏家等级」，不增加主城入口负担。</p>
          </div>
          <div class="opt">
            <div class="opt-t"><span>B｜独立新系统「典藏卡殿堂」</span></div>
            <p>跟纪念卡彻底分开，独立入口、独立图鉴、独立卡槽与收藏等级。扩展最自由，但前期开发和入口露出成本更高。</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- 屏3：可交互属性与卡槽沙盘 -->
  <section id="s3">
    <h2 class="sec-title"><span class="num">3</span>养成数值沙盘：亲自点一点，看 6 张卡 + 套装 + 3 卡槽的战力结构 <small>对标现役 1 张 LV6 老纪念卡 = +60% 单兵种攻</small></h2>

    <div class="sand-grid">
      <div class="sand-box">
        <div class="sand-head">
          <h3>本期 6 张球星卡（拆成 2 套羁绊 · 每套 3 张）</h3>
          <div class="preset-row">
            <button class="btn" onclick="applyPreset('f2p')">预设：平民</button>
            <button class="btn" onclick="applyPreset('mid')">预设：中大R</button>
            <button class="btn gold" onclick="applyPreset('whale')">预设：超R榜一</button>
          </div>
        </div>
        <div id="cards6" class="cards6"></div>
        <div style="font-size:12px;color:var(--muted);margin-top:10px;">
          👆 点卡图=切换装入/卸下「核心卡槽（上限3张）」；点下方按钮=切换档位或开关「限编」。
        </div>
      </div>

      <div class="sand-box">
        <div class="sand-head"><h3>实时养成产出面板（防膨胀体检）</h3></div>
        <div class="stat-stack">
          <div class="stat-card">
            <div class="stat-label"><span>① 单卡永久属性（全兵种攻/血）</span><span>不占卡槽·永不贬值</span></div>
            <div class="stat-val" id="outBase">+0%</div>
            <div class="stat-sub" id="outBaseSub">参照：1 张老纪念卡 LV6 = +60% 单兵种攻击</div>
          </div>

          <div class="stat-card">
            <div class="stat-label"><span>② 套装木桶羁绊（A组圣夜 / B组深渊）</span><span>取组内最低档</span></div>
            <div class="stat-val" id="outSet">未激活</div>
            <div class="stat-sub" id="outSetSub">A组(前3张)最低：未齐 ｜ B组(后3张)最低：未齐</div>
          </div>

          <div class="stat-card hi">
            <div class="stat-label"><span>③ 核心珍藏槽（硬上限 3 槽 · 防膨胀）</span><span id="outSlotCnt">0 / 3 槽</span></div>
            <div class="stat-val" id="outSlotVal">无稀有词条</div>
            <div class="stat-sub">只有上槽卡激活顶级词条（全伤害 / 出征上限 / 集结攻防），换新强卡必替换！</div>
            <div id="slotPills" class="slot-pills"></div>
          </div>

          <div class="stat-card">
            <div class="stat-label"><span>④ 跨期总收藏分（推动收藏家总等级）</span><span>含限编倍率</span></div>
            <div class="stat-val" id="outScore">0 分 · 收藏家 Lv.1</div>
            <div class="stat-sub">有编卡提供 ×1.5~3 倍收藏分，加速解锁高级头衔与卡槽</div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- 屏4：5句养成定调 -->
  <section id="s4">
    <h2 class="sec-title"><span class="num">4</span>先把这 5 句养成体系拍下来，定完再接获取 & 榜单</h2>
    <div class="pick-box">
      <div class="pick-row">
        <div class="pick-q">1. 属性生效架构</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="a1" value="生效=永久基础属性 + 3~6个核心珍藏卡槽(激活稀有词条+名片展示)" checked> ⭐ 永久底盘 + 有限核心卡槽（防膨胀+保迭代）</label>
          <label class="pick-opt"><input type="radio" name="a1" value="生效=纯永久被动图鉴(无卡槽)"> 纯永久被动图鉴（无卡槽）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">2. 同角色多档位</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="a2" value="同角色=只保留最高档覆盖属性" checked> ⭐ 最高档覆盖（简洁清晰）</label>
          <label class="pick-opt"><input type="radio" name="a2" value="同角色=T1~T4全档独立点亮累加(Rainbow)"> 全档独立累加（Rainbow 深度更深）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">3. 「编」的养成价值</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="a3" value="编价值=收藏分倍率加成+极轻荣誉小词条" checked> ⭐ 收藏分倍率 + 轻荣誉小词条（稳）</label>
          <label class="pick-opt"><input type="radio" name="a3" value="编价值=纯荣誉炫耀0属性"> 纯荣誉 0 属性</label>
          <label class="pick-opt"><input type="radio" name="a3" value="编价值=编越小战斗属性越高"> 编越小战力越高（硬核）</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">4. 套装羁绊规则</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="a4" value="套装=木桶递进(套装档位取组内最低档位)" checked> ⭐ 木桶递进（全组 T2/T3/T4 升档，强追短板）</label>
          <label class="pick-opt"><input type="radio" name="a4" value="套装=点亮全组即给固定属性"> 点亮全组即给固定属性</label>
        </div>
      </div>
      <div class="pick-row">
        <div class="pick-q">5. 系统归属</div>
        <div class="pick-opts">
          <label class="pick-opt"><input type="radio" name="a5" value="归属=并入现役纪念卡大系统新页签(共用总收藏等级)" checked> ⭐ 并入纪念卡大系统新页签</label>
          <label class="pick-opt"><input type="radio" name="a5" value="归属=独立新系统典藏球星卡"> 独立新系统</label>
        </div>
      </div>

      <div id="pickOut" class="out-line"></div>
      <div class="act-row">
        <button id="btnCopy" class="btn gold" style="padding:8px 16px;">📋 复制养成体系定调发回对话</button>
        <span id="copyTip" class="tip">✅ 已复制！粘贴发我后我们再定数值细节与获取方式。</span>
      </div>
    </div>
  </section>

</div>

<script>
const CARDS = [
  {{ id: 0, grp: 'A', name: '冰雪女王', img: "{imgs['queen2']}", lv: 3, ser: true, slot: true, perk: '全伤害' }},
  {{ id: 1, grp: 'A', name: '圣夜骑士', img: "{imgs['knight']}", lv: 2, ser: false, slot: true, perk: '集结攻击' }},
  {{ id: 2, grp: 'A', name: '霜月华裳', img: "{imgs['queen1']}", lv: 2, ser: false, slot: false, perk: '出征上限' }},
  {{ id: 3, grp: 'B', name: '深渊海妖', img: "{imgs['tiamat2']}", lv: 4, ser: true, slot: true, perk: '海妖伤害' }},
  {{ id: 4, grp: 'B', name: '垂钓星辉', img: "{imgs['amina2']}", lv: 1, ser: false, slot: false, perk: '猎人暴击' }},
  {{ id: 5, grp: 'B', name: '窗边小憩', img: "{imgs['tiamat1']}", lv: 1, ser: false, slot: false, perk: '全军生命' }}
];
const LV_NAMES = ['未有', 'T1 普', 'T2 闪', 'T3 动', 'T4 签', '1/1 特'];
const BASE_PCT = [0, 2, 5, 10, 15, 22];
const SLOT_PCT = [0, 0.5, 1.5, 3, 5, 8];
const SCORE_BASE = [0, 20, 60, 180, 450, 1200];
const SET_PCT = [0, 3, 8, 16, 28, 40];

function renderSand() {{
  const el = document.getElementById('cards6');
  el.innerHTML = CARDS.map(c => `
    <div class="scard lv-${{c.lv}} ${{c.slot && c.lv > 0 ? 'slotted' : ''}} ${{c.ser && c.lv >= 2 ? 'has-ser' : ''}}">
      <div class="scard-img" onclick="toggleSlot(${{c.id}})" title="点击装入/卸下核心卡槽">
        <img src="${{c.img}}" alt="${{c.name}}">
        <span class="tag-slot">已上槽</span>
        <span class="tag-ser">${{c.lv === 5 ? '1/1' : (c.lv === 4 ? '03/10' : '17/50')}}</span>
      </div>
      <div class="scard-name"><span>[${{c.grp}}] ${{c.name}}</span><span style="color:var(--gold)">${{LV_NAMES[c.lv]}}</span></div>
      <div class="scard-ctrl">
        <button class="mini-btn" onclick="cycleLv(${{c.id}})">换档位</button>
        <button class="mini-btn ${{c.ser && c.lv >= 2 ? 'on' : ''}}" onclick="toggleSer(${{c.id}})">有编</button>
      </div>
    </div>
  `).join('');

  const baseSum = CARDS.reduce((s, c) => s + BASE_PCT[c.lv], 0);
  document.getElementById('outBase').textContent = `+${{baseSum}}% 攻/血`;
  document.getElementById('outBaseSub').textContent = `相当于现役 LV6 老纪念卡的 ${{(baseSum / 60).toFixed(2)}} 张量级（可控不崩盘）`;

  const minA = Math.min(...CARDS.filter(c => c.grp === 'A').map(c => c.lv));
  const minB = Math.min(...CARDS.filter(c => c.grp === 'B').map(c => c.lv));
  const setSum = SET_PCT[minA] + SET_PCT[minB];
  document.getElementById('outSet').textContent = setSum > 0 ? `+${{setSum}}% 套装攻防` : '未激活';
  document.getElementById('outSetSub').textContent = `A组最低：${{LV_NAMES[minA]}}(+${{SET_PCT[minA]}}%) ｜ B组最低：${{LV_NAMES[minB]}}(+${{SET_PCT[minB]}}%)`;

  const slotted = CARDS.filter(c => c.slot && c.lv > 0);
  document.getElementById('outSlotCnt').textContent = `${{slotted.length}} / 3 槽`;
  document.getElementById('outSlotVal').textContent = slotted.length
    ? slotted.map(c => `${{c.perk}}+${{SLOT_PCT[c.lv]}}%`).join(' · ')
    : '无稀有词条';

  let pills = slotted.map(c => `<span class="slot-pill">★ ${{c.name}} (${{LV_NAMES[c.lv]}})</span>`);
  for (let i = slotted.length; i < 3; i++) pills.push('<span class="slot-pill empty">+ 空卡槽（点左图装入）</span>');
  document.getElementById('slotPills').innerHTML = pills.join('');

  const score = CARDS.reduce((s, c) => s + Math.round(SCORE_BASE[c.lv] * (c.ser && c.lv >= 2 ? (c.lv === 5 ? 3 : 1.8) : 1)), 0);
  const colLv = 1 + Math.floor(score / 300);
  document.getElementById('outScore').textContent = `${{score.toLocaleString()}} 分 · 收藏家 Lv.${{colLv}}`;
}}

window.cycleLv = (id) => {{
  const c = CARDS.find(x => x.id === id);
  c.lv = (c.lv + 1) % 6;
  if (c.lv === 0) c.slot = false;
  if (c.lv === 5) c.ser = true;
  renderSand();
}};
window.toggleSer = (id) => {{
  const c = CARDS.find(x => x.id === id);
  if (c.lv < 2) return;
  c.ser = !c.ser;
  renderSand();
}};
window.toggleSlot = (id) => {{
  const c = CARDS.find(x => x.id === id);
  if (c.lv === 0) return;
  if (c.slot) {{ c.slot = false; }}
  else {{
    const active = CARDS.filter(x => x.slot && x.lv > 0);
    if (active.length >= 3) active[0].slot = false;
    c.slot = true;
  }}
  renderSand();
}};
window.applyPreset = (mode) => {{
  const cfg = {{
    f2p:   [[1,0,1],[1,0,1],[1,0,0],[1,0,1],[0,0,0],[0,0,0]],
    mid:   [[3,1,1],[2,0,1],[2,0,0],[3,0,1],[2,0,0],[1,0,0]],
    whale: [[5,1,1],[4,1,1],[4,1,0],[5,1,1],[4,1,0],[4,1,0]]
  }}[mode];
  CARDS.forEach((c, i) => {{ c.lv = cfg[i][0]; c.ser = !!cfg[i][1]; c.slot = !!cfg[i][2]; }});
  renderSand();
}};
renderSand();

function updatePick() {{
  const vs = ['a1','a2','a3','a4','a5'].map(n => document.querySelector(`input[name="${{n}}"]:checked`).value);
  document.getElementById('pickOut').textContent = '【球星卡养成线定调】 ' + vs.join(' ｜ ');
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
