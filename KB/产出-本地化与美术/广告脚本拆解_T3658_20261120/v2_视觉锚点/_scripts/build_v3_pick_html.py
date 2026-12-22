import base64, io, os
from PIL import Image

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
OUT_HTML = r"C:\Users\linkang\Desktop\v3_ark_heroine_pick.html"
OUT_KB = os.path.join(BASE, "v3_ark_heroine_pick.html")

CARDS = [
    ("参考标杆", "T3658 泥甲女骑士原帧（画风对照）", os.path.join(BASE, "_refs", "ref_t3658_knight.jpg"), "对照用：3D 暗黑奇幻游戏 CG 质感、瓷肌冷艳银发、暖灯 vs 暴雨冷蓝。"),
    ("候选 A1 ★推荐", "银白湿发＋墨蓝斗篷 · 方舟栈桥排队登船", os.path.join(BASE, "v3_ark_candidates", "ark_v3_silver_1.png"), "左=巨型方舟物资舱入口；右后=灯火登船栈桥＋排队难民＋海面救援小艇；右手腕袖口明显露出青蓝鱼鳞。"),
    ("候选 A2", "银白湿发＋墨蓝斗篷 · 陡峭巨船高舷梯", os.path.join(BASE, "v3_ark_candidates", "ark_v3_silver_2.png"), "背后高耸巨船船体与陡峭登船阶梯，同样带排队难民、救援小艇和手腕青蓝鳞片。"),
    ("候选 B1", "深栗湿发＋暗红斗篷 · 方舟登船梯队列", os.path.join(BASE, "v3_ark_candidates", "ark_v3_crimson_1.png"), "暗红斗篷与手腕青蓝鳞片强红蓝撞色，完整方舟船舷与登船难民队列。"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((900, 1600), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=88, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

items = []
for badge, title, p, desc in CARDS:
    uri = to_uri(p)
    items.append(f"""
    <div class="card">
      <div class="head"><span class="badge">{badge}</span><h2>{title}</h2></div>
      <div class="imgbox" onclick="zoom(this)" data-t="{title}"><img src="{uri}"/></div>
      <p>{desc}</p>
    </div>""")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>v3 主锚点选型｜泥甲画风 × 方舟登船检疫 × 第一人手腕漏鳞</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:22px 24px 48px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#9aa4b5;font-size:13px;margin-bottom:18px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;max-width:1760px;margin:0 auto}}
.card{{background:#151a22;border:1px solid #2a3140;border-radius:12px;padding:12px;display:flex;flex-direction:column}}
.head{{display:flex;align-items:center;gap:8px;margin-bottom:8px}}
.badge{{background:#c89b3c;color:#111;font-weight:700;font-size:11px;padding:2px 7px;border-radius:4px;white-space:nowrap}}
h2{{margin:0;font-size:13.5px;color:#f5f2ea}}
.imgbox{{width:100%;aspect-ratio:9/16;overflow:hidden;border-radius:8px;border:1px solid #30394a;cursor:zoom-in;background:#000}}
.imgbox img{{width:100%;height:100%;object-fit:cover;display:block}}
p{{font-size:12.5px;color:#b8c2d0;line-height:1.5;margin:10px 0 0}}
.modal{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:99;align-items:center;justify-content:center;flex-direction:column}}
.modal.open{{display:flex}} .modal img{{max-height:92vh;max-width:92vw;border-radius:8px}}
</style></head><body>
<h1>v3 主锚点选型｜对齐 T3658 泥甲画风 ＋ 诺亚方舟登船检疫背景 ＋ 第一人手腕漏鳞</h1>
<div class="sub">选定 A1 / A2 / B1 后，立刻以它为母版刷新整套关键帧（第二人换漏颈侧/锁骨细鳃＋蓝鳞），直接进 GRFal Seedance 2.5 出片。点击任意图放大。</div>
<div class="grid">{''.join(items)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (OUT_HTML, OUT_KB):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", OUT_HTML, os.path.getsize(OUT_HTML))
