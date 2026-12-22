import base64, io, os
from PIL import Image

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V4 = os.path.join(BASE, "v4_fitted_frames")
OUT_DESK = r"C:\Users\linkang\Desktop\x3_siren_v4_storyboard.html"
OUT_KB = os.path.join(V4, "x3_siren_v4_storyboard.html")

CARDS = [
    ("镜 01｜00.0–03.0s", "【检疫窗】开场递币：贴身伪装＋丝绒颈饰遮脖 → 漏手腕青蓝鳞", "01_v4_贴身伪装_漏手腕鳞.png",
     "完全去掉厚裹！高颜值修身暗红皮马甲＋小披肩＋暗红丝绒高领颈饰（自然遮脖），递银币凭证时袖口滑开清晰漏出右手腕青蓝鱼鳞。对白：Please... let me aboard."),
    ("镜 02｜03.0–07.0s", "【检疫窗】举证比对：ELARA 羊皮纸旅人凭证", "02_v4_旅人凭证比对.png",
     "同人同装同大海洋方舟背景：前景皮手套举起旧羊皮纸旅人凭证（手绘头像＋ELARA＋海螺火漆印），后期叠黑金 ✓ MATCH 核验条与 [LET HER ABOARD]。"),
    ("镜 03｜07.0–12.0s", "【检疫窗】放行入舱：红灯转绿＋她进左侧船门＋空窗", "03b_v4_空窗绿灯大海洋.png",
     "严格照 T3712 原片：此时不切船内，镜头留在检疫台目送她推开左侧方舟木门进入、木门关合、右灯变绿、窗外空出大海洋与排队难民。"),
    ("镜 04｜12.0–14.5s", "【检疫窗】★ 0缓冲跳剪：第二人戴皮护腕遮腕 → 换漏颈侧细鳃", "04b_v4_第二人皮护腕漏颈鳃.png",
     "同脸同修身马甲，换靠配饰伪装：双腕戴暗棕带扣皮护腕（手腕严密遮死零鳞片），但没戴颈饰→喘气惊恐时颈侧与锁骨清晰露出鲜红细鳃＋发光青蓝鱼鳞！"),
    ("镜 05｜14.5–17.5s", "【检疫窗】同证撞车：爆红 ⚠ DUPLICATE PASS", "02b_v4_第二人举证惊恐漏颈鳃.png",
     "再次举起完全相同的 ELARA 旅人凭证（像素级一致），底部爆红双栏撞证警报！她急喊 You let the wrong one in! 弹出查看按钮 [CHECK DECK MIRROR]。"),
    ("镜 06｜17.5–19.5s", "【▶ 切入船内画幅】映像镜：第一人已站在 CREW ONLY 门前", "03_v4_船内回眸首帧.png",
     "对齐原片 00:22–00:24 顺序：撞证后切入船内暗廊大画幅！先 0.8s 闪门外空雨夜，立刻切到船内走廊——第一个女子正按在 CREW ONLY 木门上缓缓回头（100% 人类态首帧）。"),
    ("镜 07｜19.5–23.5s", "【船内画幅】★ 连续海妖化尾帧（03→04 无缝变身）", "04_v4_海妖化尾帧.png",
     "与镜 06 像素级同机位同背景：幽蓝竖瞳冷笑＋耳后至颈侧青蓝鱼鳞与鲜红细鳃＋按门右手长满蓝鳞张开薄蹼，供 Seedance 2.5 一镜连续变身！"),
    ("镜 08｜23.5–25.0s", "【▶ 转看内舱门】紧闭 CREW ONLY 门＋门后伪装人声", "08_v4_内舱紧闭门.png",
     "第一人称猛转头直面身侧紧闭的 CREW ONLY 铆钉木门，双手微抬防备；门轻颤，门后传来与人形一模一样的柔弱女声：Don't let her in."),
    ("镜 09｜25.0–28.0s", "【▶ 切回检疫窗】选错拍：玩家以为门外是真人 → 点放行", "04b_v4_第二人皮护腕漏颈鳃.png",
     "猛转回检疫窗！门外第二人哀求 Please—she's not me! 玩家刚看到船内变海妖，误判门外是真人类，光标按下黑金按钮 [LET HER ABOARD] 解锁绿灯！（实为镜 09 首帧接镜 10 变脸）"),
    ("镜 10｜28.0–31.5s", "【检疫窗】★ 明确失败结局：双海妖同框 → 接 4.5s 片尾", "05_v4_双海妖失败结局.png",
     "绿灯刚亮，门外第二人收泪冷笑伸出蓝鳞爪蹼手按铜盘（Thank you, Captain.），左侧方舟门阴影里第一只海妖同步探脸冷笑！顶部炸血红标 WRONG CHOICE · SIRENS ABOARD → 31.5s 接 4.5s TAVERN LEGEND 片尾。"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

blocks = []
for badge, title, fn, desc in CARDS:
    uri = to_uri(os.path.join(V4, fn))
    blocks.append(f"""
    <div class="card">
      <div class="head"><span class="badge">{badge}</span><h2>{title}</h2></div>
      <div class="imgbox" onclick="zoom(this)" data-t="{badge} · {title}"><img src="{uri}"/></div>
      <p>{desc}</p>
    </div>""")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>X3 上船检疫 v4 顺排终版｜镜01→镜10（贴身穿搭伪装 × 严格对齐 T3712 时序）</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:22px 24px 60px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#9aa4b5;font-size:13px;margin-bottom:18px;line-height:1.6}}
.flow{{background:#18202c;border:1px solid #2e3b4e;border-radius:8px;padding:10px 14px;margin-bottom:18px;font-size:13px;color:#f3d285;max-width:1520px;margin-left:auto;margin-right:auto}}
.grid{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;max-width:1680px;margin:0 auto}}
@media(max-width:1280px){{.grid{{grid-template-columns:repeat(3,1fr)}}}}
.card{{background:#151a22;border:1px solid #2a3140;border-radius:12px;padding:10px;display:flex;flex-direction:column}}
.head{{display:flex;flex-direction:column;gap:4px;margin-bottom:8px}}
.badge{{background:#c89b3c;color:#111;font-weight:700;font-size:11px;padding:2px 7px;border-radius:4px;align-self:flex-start}}
h2{{margin:0;font-size:13px;color:#f5f2ea;line-height:1.35}}
.imgbox{{width:100%;aspect-ratio:9/16;overflow:hidden;border-radius:8px;border:1px solid #30394a;cursor:zoom-in;background:#000}}
.imgbox img{{width:100%;height:100%;object-fit:cover;display:block}}
p{{font-size:12px;color:#b8c2d0;line-height:1.45;margin:8px 0 0}}
.modal{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:99;align-items:center;justify-content:center;flex-direction:column}}
.modal.open{{display:flex}} .modal img{{max-height:92vh;max-width:92vw;border-radius:8px}}
</style></head><body>
<div style="max-width:1680px;margin:0 auto">
<h1>X3 上船检疫 v4 顺排终版｜镜 01 → 镜 10（贴身穿搭伪装 × 严格对齐 T3712 原片顺序）</h1>
<div class="sub">
  已按你要求做完两项修正：① 彻底去掉笨重厚裹，改为<b>修身暗红马甲贴身人类穿搭</b>（第一人戴丝绒颈饰遮脖→漏手腕蓝鳞；第二人戴皮护腕遮腕→换漏颈侧细鳃＋蓝鳞）；② 卡片严格按<b>镜 01 → 镜 10</b> 顺排，清楚标明「切船内画幅 → 转看内门 → 切回检疫窗」的先后顺序。点击任意图放大。
</div>
</div>
<div class="flow">
  时序核对（1:1 对齐 T3712 原片）：镜01–03 检疫窗放第一人入船 → 镜04–05 第二人撞证爆红 → <b>镜06–07 切船内画幅（第一人回头变海妖）</b> → <b>镜08 转看紧闭内门</b> → <b>镜09–10 切回检疫窗（误判放行 → 双海妖失败结局）</b> → 4.5s TAVERN LEGEND 片尾
</div>
<div class="grid">{''.join(blocks)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (OUT_DESK, OUT_KB):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", OUT_DESK, os.path.getsize(OUT_DESK))
