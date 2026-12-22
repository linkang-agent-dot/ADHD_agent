import base64, io, os
from PIL import Image

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V5 = os.path.join(BASE, "v5_natural_test")
OUT_DESK = r"C:\Users\linkang\Desktop\x3_siren_v5_natural_check.html"
OUT_KB = os.path.join(V5, "x3_siren_v5_natural_check.html")

CARDS = [
    ("标杆对照", "T3658 泥甲女骑士原帧", os.path.join(BASE, "_refs", "ref_t3658_knight.jpg"),
     "对照标准：克制真实的雨夜质感、接地气写实穿搭、大光圈背景虚化、融入光影的自然线索（不发光、不 Cosplay）。"),
    ("v5 第一人｜01", "自然写实：暴雨粗呢大衣 · 袖口微滑露贴肤冷银微鳞", os.path.join(V5, "01_v5_自然漏手腕微鳞.png"),
     "去掉荧光蓝贴纸与花哨海报背景！真实暴雨暗灰粗呢大衣＋大光圈虚化大片怒涛黑海与孤灯救援船；袖口微滑露出贴肤半透明冷银鱼鳞（不发光、自然克制）。"),
    ("v5 第二人｜04b", "自然写实：同款大衣 · 衣领湿乱露耳下有机细鳃", os.path.join(V5, "04b_v5_自然漏颈侧微鳃.png"),
     "穿完全同一件大衣不换装备：双袖自然垂落盖住手腕，惊恐喘气时领口歪斜，右侧颈部阴影里露出贴肤自然的有机细鳃与淡银微鳞，无荧光无血口。"),
    ("v5 终局｜10 ★新", "CREW ONLY 门推开 · 双海妖并肩踏入值班室", os.path.join(V5, "10_v5_CREW门开双海妖.png"),
     "按你拍板的空间闭环：玩家误判放行第二人进船后，两只一模一样的海妖在船舱汇合、一起推开身侧紧闭的 CREW ONLY 铆钉木门并肩逼近！全自然贴肤珍珠冷鳞＋竖瞳＋蹼手，零荧光假感。"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((820, 1460), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=90, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

blocks = []
for badge, title, p, desc in CARDS:
    uri = to_uri(p)
    blocks.append(f"""
    <div class="card">
      <div class="head"><span class="badge">{badge}</span><h2>{title}</h2></div>
      <div class="imgbox" onclick="zoom(this)" data-t="{badge} · {title}"><img src="{uri}"/></div>
      <p>{desc}</p>
    </div>""")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>v5 自然写实对齐 ＋ CREW ONLY 门开双海妖终局</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:24px 24px 60px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#9aa4b5;font-size:13px;margin-bottom:20px;line-height:1.6}}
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
<div style="max-width:1760px;margin:0 auto">
<h1>v5 自然真实感重做对照 ＋ CREW ONLY 门推开双海妖终局</h1>
<div class="sub">彻底去掉荧光贴纸鳞片、Cosplay 红马甲与 AI 奇幻海报感，全面对齐 T3658 泥甲的电影级写实呼吸感，并落实你拍板的「CREW ONLY 门推开双海妖同框」空间闭环终局。点击任意图放大。</div>
</div>
<div class="grid">{''.join(blocks)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (OUT_DESK, OUT_KB):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", OUT_DESK, os.path.getsize(OUT_DESK))
