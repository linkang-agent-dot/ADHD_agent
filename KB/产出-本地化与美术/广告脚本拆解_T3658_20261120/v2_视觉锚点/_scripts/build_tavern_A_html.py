import base64, io, os, shutil
from PIL import Image

STUDY = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study"
CONC = os.path.join(STUDY, "concepts_v1")
OUT = os.path.join(STUDY, "tavern_A_final")
os.makedirs(OUT, exist_ok=True)
DESK = r"C:\Users\linkang\Desktop\x3_f40_tavern_A_storyboard.html"
KB_HTML = os.path.join(OUT, "x3_f40_tavern_A_storyboard.html")

for src_fn, dst_fn in [
    ("A1_tavern_rain_window_1.png", "A1_rain_window.png"),
    ("A2_tavern_fireside_booth_1.png", "A2_fireside_drenched.png"),
]:
    sp = os.path.join(CONC, src_fn)
    if os.path.exists(sp):
        shutil.copy2(sp, os.path.join(OUT, dst_fn))

CARDS = [
    ("镜 01｜00.0–04.0s", "【打烊暴雨夜 · 酒馆雨窗拍门】开场 0 秒抓眼钩子", "A1_rain_window.png",
     "深夜暴雨中世纪石板街，F40 湿透拍打酒馆铅格玻璃门窗、惊恐回头望街角哀求：\"Please, open the door!\" 门内暖烛光与门外冷蓝暴雨形成极致庇护温差。"),
    ("镜 02｜04.0–08.0s", "【壁炉私座 · 湿透抱臂轻颤】好感条启动 ♥ 15%", "A2_fireside_drenched.png",
     "坐进打烊酒馆壁炉旁卡座：左侧熊熊石砌炉火映照湿发水珠，背景虚化酒桶、酒架、暖灯与雨窗；她抱臂轻颤：\"I'm completely drenched.\" 顶部弹出黑金红心好感条。"),
    ("镜 03｜08.0–13.0s", "【互动① · 白亚麻巾擦湿发】闭眼轻叹 ♥ 15%→45%", "A3_towel_1.png",
     "底部三选一 [LINEN TOWEL / COMB / BRUSH] 光标点 [LINEN TOWEL]：厚软白亚麻酒馆毛巾轻擦她湿发，她微仰头闭眼享受：\"Ooh, you're good...\""),
    ("镜 04｜13.0–18.0s", "【互动② · 披毛领红斗篷】炉火暖意融化 ♥ 45%→72%", "A4_cloak_1.png",
     "她轻颤 \"Still cold...\" → 光标点 [FUR CLOAK] 披上厚实毛领暗红天鹅绒披风；湿发渐干、脸颊透暖红，她偷瞄你抿笑：\"Ahh... so warm. Caught you.\""),
    ("镜 05｜18.0–22.5s", "【互动③A · 选错拍】故意先递冰麦酒 · 气鼓鼓反差萌", "A5_iced_fail_1.png",
     "她撒娇 \"Something hot... please?\" → 底部三选一 [COLD WATER / MULLED WINE / ICED ALE]，故意先点错 [ICED ALE]（结霜冰锡杯）→ 她气鼓鼓嘟嘴皱眉，闪出可爱碎心 💔 TRY AGAIN（♥ 72%→62%）。"),
    ("镜 06｜22.5–27.0s", "【互动③B · 秒换热红酒】暖白热气腾腾 · 温柔原谅", "A6_mulled_wine_1.png",
     "立刻改选冒着暖白热气的古铜杯热香料红酒 [MULLED WINE] 递到她手心，她双手捧杯暖手、眉眼弯笑：\"Okay, you're forgiven.\"（♥ 62%→90%）。"),
    ("镜 07｜27.0–31.5s", "【炉火耳语 · 终极暴击】♥ 100% MAX 接 4.5s 片尾", "A7_whisper_1.png",
     "窗外暴雨未停、壁炉暖光摇曳；她放下热酒杯、裹着毛领披风身体前倾凑近耳畔，眼神拉丝轻语：\"Forget the guest room... take me to yours.\" → ♥ 100% MAX → 4.5s TAVERN LEGEND 片尾！"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=88, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

blocks = []
for badge, title, fn, desc in CARDS:
    p = os.path.join(OUT, fn)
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
<title>X3 温情救美｜方案 A（F40 × 打烊暴雨酒馆壁炉私座）全套 7 镜定妆分镜</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:22px 24px 60px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#9aa4b5;font-size:13px;margin-bottom:14px;line-height:1.6}}
.flow{{background:#18202c;border:1px solid #2e3b4e;border-radius:8px;padding:10px 14px;margin-bottom:18px;font-size:13px;color:#f3d285;max-width:1680px;margin-left:auto;margin-right:auto}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;max-width:1680px;margin:0 auto}}
@media(max-width:1280px){{.grid{{grid-template-columns:repeat(3,1fr)}}}}
.card{{background:#151a22;border:1px solid #2a3140;border-radius:12px;padding:10px;display:flex;flex-direction:column}}
.badge{{background:#c89b3c;color:#111;font-weight:700;font-size:11px;padding:2px 7px;border-radius:4px;align-self:flex-start;margin-bottom:6px}}
h2{{margin:0 0 8px;font-size:13px;color:#f5f2ea;line-height:1.35}}
.imgbox{{width:100%;aspect-ratio:9/16;overflow:hidden;border-radius:8px;border:1px solid #30394a;cursor:zoom-in;background:#000}}
.imgbox img{{width:100%;height:100%;object-fit:cover;display:block}}
p{{font-size:12px;color:#b8c2d0;line-height:1.45;margin:8px 0 0}}
.modal{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:99;align-items:center;justify-content:center;flex-direction:column}}
.modal.open{{display:flex}} .modal img{{max-height:92vh;max-width:92vw;border-radius:8px}}
</style></head><body>
<div style="max-width:1680px;margin:0 auto">
<h1>X3 温情救美｜方案 A（F40 银发御姐 × 打烊暴雨酒馆壁炉私座）全套 7 镜定妆</h1>
<div class="sub">
  对标原型：<b>T3978 雨夜搭车</b>（CPI $0.36｜CTR 13.2%｜IR 52.3%｜M35 77%｜×4.82） × <b>X3 现役女英雄 F40</b>（×2.51｜M35 86%）。<br/>
  全套 7 镜 100% 像素级锁定同一张脸＋石砌壁炉＋酒桶酒架＋雨窗蜡烛，零对话字幕，Seedance 2.5 直出英文原生嘴型＋黑金红心好感 UI＋4.5s TAVERN LEGEND 片尾。点击任意图放大。
</div>
</div>
<div class="flow">
  镜01 暴雨拍酒馆雨窗 → 镜02 壁炉旁湿透抱臂(♥15%) → 镜03 白亚麻巾擦发(♥45%) → 镜04 披毛领红斗篷(♥72%) → <b>镜05 先递错冰麦酒嘟嘴(💔TRY AGAIN)</b> → <b>镜06 秒换冒热气热红酒(♥90%)</b> → <b>镜07 炉火旁贴耳轻语(♥100%)</b> → 4.5s 片尾
</div>
<div class="grid">{''.join(blocks)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (DESK, KB_HTML):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", DESK, os.path.getsize(DESK))
