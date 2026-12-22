import base64, io, os
from PIL import Image

V3 = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v3_final_frames"
OUT_DESK = r"C:\Users\linkang\Desktop\x3_siren_v3_storyboard.html"
OUT_KB = os.path.join(V3, "x3_siren_v3_storyboard.html")

CARDS = [
    ("01｜00–03s", "开场：裹严高领 · 漏手腕青蓝鳞", "01_B1_开场裹严漏手腕鳞.png",
     "【第一人裹法1】暗红高领厚斗篷把脖子/胸口裹死，推银币凭证时袖口滑开清晰漏出手腕青蓝鱼鳞；右半屏大幅扩大黑海巨浪/救援小艇/雷云/登船难民栈桥。"),
    ("02｜03–07s", "举证比对：ELARA 羊皮纸凭证", "02_B1_旅人凭证比对.png",
     "同脸同高领同大海背景：前景双手举起旧羊皮纸旅人凭证（B1 手绘素描＋ELARA＋暗红海螺火漆印），后期叠黑金 ✓ MATCH 核验条。"),
    ("03b｜07–12s", "放行入舱：绿灯＋空窗＋舱门合", "03b_B1_空窗绿灯大海洋.png",
     "右灯转绿，她已走入左侧方舟舱门且木门闭合，窗外空出、大海洋与排队难民尽收眼底，作为 S03 首→尾放行镜头的尾帧。"),
    ("04b｜12–14.5s", "★ 0缓冲跳剪：第二人换裹法漏颈鳃", "04b_B1_第二人换裹法漏颈鳃.png",
     "【第二人裹法2】长暗红袖把双腕裹死（手背全白零鳞片！），但奔跑喘气领口滑斜，锁骨与颈侧清晰露出鲜红细鳃裂＋发光青蓝鱼鳞！"),
    ("02b｜14.5–17.5s", "同证撞车：爆红警报＋颈鳃清晰", "02b_B1_第二人举证惊恐漏颈鳃.png",
     "前景旅人凭证（ELARA＋头像＋海螺印）与 02 像素级 100% 一致！背后第二人抓窗框绝望呼喊，颈侧细鳃＋蓝鳞给眼尖观众致命线索。"),
    ("03｜19.5s起", "映像镜切入：船内 CREW ONLY 回眸", "03_B1_船内回眸首帧.png",
     "第一个女子已进入方舟暗廊、右手按在 CREW ONLY 铆钉木门上缓回头（100% 人类态首帧），大画幅呈现在映像镜视界内。"),
    ("04｜23.5s止", "★ 船内大画幅：连续海妖化尾帧", "04_B1_海妖化尾帧.png",
     "由 03 同机位直出：幽蓝竖瞳冷笑＋脸颊与颈侧蓝鳞细鳃＋按门右手生鳞张蹼。供 Seedance 2.5 做 03→04 零跳帧连续变身。"),
    ("08｜23.5–25s", "猛转内舱门：门后伪装人声", "08_B1_内舱紧闭门.png",
     "第一人称猛转头直面紧闭 CREW ONLY 木门＋防备皮手套，门轻颤、门后传来平静柔弱女声 Don't let her in. 制造毛骨悚然反差。"),
    ("05｜28–31.5s", "★ 明确失败结局：双海妖同框", "05_B1_双海妖失败结局.png",
     "误判点放行→绿灯亮：门外第二人收泪冷笑伸出青蓝鳞爪蹼手按铜盘，左侧舱门阴影里第一只海妖同步探脸冷笑！叠血红标 WRONG CHOICE · SIRENS ABOARD 接 4.5s 片尾。"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

blocks = []
for badge, title, fn, desc in CARDS:
    uri = to_uri(os.path.join(V3, fn))
    blocks.append(f"""
    <div class="card">
      <div class="head"><span class="badge">{badge}</span><h2>{title}</h2></div>
      <div class="imgbox" onclick="zoom(this)" data-t="{badge} · {title}"><img src="{uri}"/></div>
      <p>{desc}</p>
    </div>""")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>X3 上船检疫 v3 定版｜全套 9 帧分镜（B1 错位裹法漏鳞＋大海洋方舟＋双海妖失败结局）</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:22px 24px 60px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#9aa4b5;font-size:13px;margin-bottom:18px;line-height:1.6}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;max-width:1520px;margin:0 auto}}
@media(max-width:1000px){{.grid{{grid-template-columns:repeat(2,1fr)}}}}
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
<h1>X3 上船检疫 v3 终版分镜｜B1 错位裹法漏特征 × 诺亚方舟大海洋 × 双海妖失败结局</h1>
<div class="sub">
  <b>总时长</b>：36.0s（正文 31.5s + 复用 T3658 现成 4.5s TAVERN LEGEND 片尾） · <b>线索闭环</b>：第一人高领裹死脖子→漏<b>右手腕青蓝鳞片</b>；第二人长袖裹死手腕→漏<b>颈侧/锁骨鲜红细鳃＋蓝鳞</b>；最终双海妖同框明确失败。<br/>
  点击任意图片放大原图。确认无误即刻全量派发 GRFal Seedance 2.5 分段视频 + 英文女声配音 + 黑金 UI 后期合成成片。
</div>
<div class="grid">{''.join(blocks)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (OUT_DESK, OUT_KB):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", OUT_DESK, os.path.getsize(OUT_DESK))
