import base64, io, os
from PIL import Image

STUDY = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study"
OUT_DIR = os.path.join(STUDY, "concepts_v1")
DESK = r"C:\Users\linkang\Desktop\x3_warm_rescue_v1_concepts.html"
KB_HTML = os.path.join(OUT_DIR, "x3_warm_rescue_v1_concepts.html")

CARDS = [
    ("方案 A · 00–04s 开场雨窗", "【X3 酒馆打烊暴雨夜】铅框雨窗拍门求助（冷雨蓝 × 屋内暖炉）", "A1_tavern_rain_window_1.png",
     "1:1 对应 T3978 开场拍车窗钩子：深夜倾盆暴雨中世纪石板街，F40 湿透拍打酒馆铅格玻璃门窗、惊恐回头张望街角（Please, open the door!），冷蓝暴雨与门内暖金壁炉光瞬间拉满庇护感。"),
    ("方案 A（首推）· 室内主景", "【X3 酒馆壁炉私座】石砌壁炉火光 × 酒桶窗雨 × 贴身照顾", "A2_tavern_fireside_booth_1.png",
     "100% 紧扣 X3《Tavern Legend》品牌基因！打烊后的暗木酒馆壁炉旁卡座：左侧跃动金橘炉火映照湿发水珠，背景虚化酒桶、酒瓶架、暖黄壁灯与狂砸雨滴的拱形酒馆窗。擦干→披毛绒红斗篷→故意先递错冰麦酒再换冒热气热红酒→炉火耳语 Forget the guest room... take me to yours."),
    ("方案 B（备选）· 车厢主景", "【X3 暴雨贵族马车厢】黑木红绒密闭空间 × 摇曳铜油灯", "B1_carriage_rain_interior_1.png",
     "1:1 复刻 T3978 密闭车厢贴身距离感，把现代轿车换成中世纪暗木镶金＋深红天鹅绒贵族马车，晃动铜油灯照亮湿发与锁骨水珠，窗外暴雨中世纪酒馆街灯虚化，结尾驶抵酒馆门前耳语。"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=88, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

blocks = []
for badge, title, fn, desc in CARDS:
    p = os.path.join(OUT_DIR, fn)
    if not os.path.exists(p):
        continue
    blocks.append(f"""
    <div class="card">
      <div class="badge">{badge}</div>
      <h2>{title}</h2>
      <div class="imgbox" onclick="zoom(this)" data-t="{badge} · {title}"><img src="{to_uri(p)}"/></div>
      <p>{desc}</p>
    </div>""")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>X3 温情救美（F40 × T3978）场景与氛围定妆对比</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:24px;background:#0e1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#a6b0c0;font-size:13px;margin-bottom:18px;line-height:1.6}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;max-width:1320px;margin:0 auto}}
.card{{background:#161b23;border:1px solid #2b3444;border-radius:12px;padding:14px}}
.badge{{display:inline-block;background:#c89b3c;color:#111;font-weight:700;font-size:12px;padding:3px 9px;border-radius:4px;margin-bottom:8px}}
h2{{margin:0 0 10px;font-size:15px;color:#f6f0e2}}
.imgbox{{width:100%;aspect-ratio:9/16;overflow:hidden;border-radius:8px;border:1px solid #354054;cursor:zoom-in;background:#000}}
.imgbox img{{width:100%;height:100%;object-fit:cover;display:block}}
p{{font-size:13px;color:#c0cad8;line-height:1.55;margin:10px 0 0}}
.modal{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:99;align-items:center;justify-content:center;flex-direction:column}}
.modal.open{{display:flex}} .modal img{{max-height:92vh;max-width:92vw;border-radius:8px}}
</style></head><body>
<div style="max-width:1320px;margin:0 auto">
<h1>X3 温情救美（F40 银发御姐 × T3978 结构）｜场景与氛围对比定妆</h1>
<div class="sub">
  参考原型：<b>T3978 雨夜搭车</b>（CPI $0.36｜CTR 13.2%｜IR 52.3%｜M35 77%｜×4.82） × <b>X3 现役女英雄 F40</b>（×2.51｜M35 86%） × <b>泥甲级暗黑写实 CG 质感</b>。<br/>
  点击任意图可全屏放大对比 <b>方案 A（X3 打烊酒馆壁炉私座）</b> vs <b>方案 B（X3 暴雨红绒贵族马车厢）</b>。
</div>
</div>
<div class="grid">{''.join(blocks)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (DESK, KB_HTML):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", DESK, os.path.getsize(DESK))
