import base64, io, os, shutil
from PIL import Image

BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V6 = os.path.join(BASE, "v6_siren_final")
V7 = os.path.join(BASE, "v7_barrier_final")
OUT_DESK = r"C:\Users\linkang\Desktop\x3_siren_v7_final_storyboard.html"
OUT_KB = os.path.join(V7, "x3_siren_v7_final_storyboard.html")

# Consolidate all 9 unique final frames into V7 folder
copies = [
    (os.path.join(V7, "02_candidates", "v7_02_1.png"), "02_v7_隔断窗_旅人凭证.png"),
    (os.path.join(V7, "03b_candidates", "v7_03b_1.png"), "03b_v7_隔断窗_空窗绿灯.png"),
    (os.path.join(V7, "04b_neck_clean", "v7_04b_clean_1.png"), "04b_v7_隔断窗_第二人拍玻璃.png"),
    (os.path.join(V7, "02b_neck_candidates", "v7_02b_neck_1.png"), "02b_v7_隔断窗_同证惊恐.png"),
    (os.path.join(V6, "03_v6_船内回眸首帧.png"), "03_v7_船内回眸首帧.png"),
    (os.path.join(V6, "04_candidates", "v6_04_1.png"), "04_v7_船内海妖化尾帧.png"),
    (os.path.join(BASE, "08_内舱紧闭门帧.png"), "08_v7_内舱紧闭门.png"),
    (os.path.join(V6, "10_candidates", "v6_10_crew_open_1.png"), "10_v7_CREW门开双海妖.png"),
]
for src, dst_fn in copies:
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(V7, dst_fn))

CARDS = [
    ("镜 01｜00.0–03.0s", "【检疫隔断窗】开场递币：深海贝壳扣大衣 · 袖口露蓝绿海妖鳞", "01_v7_隔断窗_深海衣_袖口蓝绿鳞.png",
     "老式方舟铆钉木框＋雨痕船用玻璃隔断＋底端递物槽；深海暗青湿润航海大衣＋贝壳扣，袖口自然露出湿润海蓝绿珠光海妖鳞（不发光、电影写实感），窗外大片虚化怒涛黑海与孤灯救援船。"),
    ("镜 02｜03.0–07.0s", "【检疫隔断窗】举证比对：ELARA 羊皮纸旅人凭证", "02_v7_隔断窗_旅人凭证.png",
     "隔着雨痕玻璃窗，窗内皮手套举起旧羊皮纸旅人凭证（手绘头像＋ELARA＋暗红海螺火漆印），后期叠泥甲黑金 ✓ MATCH 核验条与 [LET HER ABOARD]。"),
    ("镜 03｜07.0–12.0s", "【检疫隔断窗】放行入舱：绿灯＋左门闭合＋空窗大海洋", "03b_v7_隔断窗_空窗绿灯.png",
     "严格按原片顺序不切船内：右灯转绿，目送她推开左侧方舟门进舱、门闭合，雨痕玻璃隔断外空出大片黑海巨浪与远处救援船。"),
    ("镜 04｜12.0–14.5s", "【检疫隔断窗】★ 0缓冲跳剪：第二人拍玻璃（颈部领口露蓝绿鳞）", "04b_v7_隔断窗_第二人拍玻璃.png",
     "门刚关上瞬间，同脸同深海大衣的第二人满脸惊恐扑到窗前、手掌狠拍湿润隔离玻璃，另一只手经底槽塞进凭证；与第一人袖口漏鳞区分，第二人双手腕完全干净，改为<b>颈侧与敞开衣领处</b>自然露出湿润海蓝绿鳞片。"),
    ("镜 05｜14.5–17.5s", "【检疫隔断窗】同证撞车：爆红 ⚠ DUPLICATE PASS（颈部露鳞）", "02b_v7_隔断窗_同证惊恐.png",
     "窗内举起像素级一模一样的 ELARA 旅人凭证，背后第二人双手贴玻璃崩溃呼喊 You let the wrong one in!（双腕无鳞、颈侧领口隐露深海蓝绿鳞）；底部爆红双栏撞证警报，弹查看按钮 [CHECK DECK MIRROR]。"),
    ("镜 06｜17.5–19.5s", "【▶ 切入船内画幅】映像镜：第一人已站在 CREW ONLY 门前", "03_v7_船内回眸首帧.png",
     "撞证后切船内暗廊大画幅：第一个深海贝壳扣大衣女子正背对镜头、右手按在 CREW ONLY 铆钉木门上缓缓回头（100% 人类态首帧）。"),
    ("镜 07｜19.5–23.5s", "【船内画幅】★ 连续海妖化尾帧（03→04 无缝变身）", "04_v7_船内海妖化尾帧.png",
     "与镜 06 像素级同机位同背景：海蓝竖瞳冷笑＋脸颊与颈侧湿润深海蓝绿珠光鳞片＋真实暗湿细鳃＋按门右手生海蓝绿鳞张蹼，供 Seedance 2.5 一镜连续变身。"),
    ("镜 08｜23.5–25.0s", "【▶ 转看内舱门】紧闭 CREW ONLY 门＋门后伪装人声", "08_v7_内舱紧闭门.png",
     "第一人称猛转头直面身侧紧闭的 CREW ONLY 铆钉木门＋防备皮手套；门轻颤，门后传来完美伪装的柔弱女声：Don't let her in."),
    ("镜 09｜25.0–28.0s", "【▶ 切回检疫隔断窗】选错拍：误判门外是真人 → 按键放行", "04b_v7_隔断窗_第二人拍玻璃.png",
     "猛转回隔断窗，窗外第二人拍玻璃哀求 Please—she's not me! 玩家刚看到船内变海妖，误判门外是真人，光标按下黑金按钮 [LET HER ABOARD] 放她进船！"),
    ("镜 10｜28.0–31.5s", "【▶ CREW ONLY 门推开】★ 双海妖并肩踏入 → 失败红标接 4.5s 片尾", "10_v7_CREW门开双海妖.png",
     "第二只进船绕到船舱与第一只汇合！一只深海蓝绿鳞蹼爪手缓缓推开你死守的 CREW ONLY 木门，两只一模一样的海妖并肩冷笑踏入值班室（Thank you, Captain.）→ 顶部炸血红标 WRONG CHOICE · SIRENS ABOARD → 31.5s 接 4.5s TAVERN LEGEND 片尾！"),
]

def to_uri(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

blocks = []
for badge, title, fn, desc in CARDS:
    uri = to_uri(os.path.join(V7, fn))
    blocks.append(f"""
    <div class="card">
      <div class="head"><span class="badge">{badge}</span><h2>{title}</h2></div>
      <div class="imgbox" onclick="zoom(this)" data-t="{badge} · {title}"><img src="{uri}"/></div>
      <p>{desc}</p>
    </div>""")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"/>
<title>X3 上船检疫 v7 定版｜隔断检疫窗 × 深海贝壳大衣 × 袖口蓝绿海妖鳞 × CREW门开双海妖</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;padding:22px 24px 60px;background:#0d1015;color:#eee;font-family:"Microsoft YaHei",sans-serif}}
h1{{margin:0 0 8px;font-size:21px;color:#f3d285}} .sub{{color:#9aa4b5;font-size:13px;margin-bottom:16px;line-height:1.6}}
.flow{{background:#18202c;border:1px solid #2e3b4e;border-radius:8px;padding:10px 14px;margin-bottom:18px;font-size:13px;color:#f3d285;max-width:1680px;margin-left:auto;margin-right:auto}}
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
<h1>X3 上船检疫 v7 最终定版｜全套 10 镜（隔断玻璃窗 × 深海贝壳大衣 × 海蓝绿鳞片 × CREW门开双海妖）</h1>
<div class="sub">
  全部反馈已收口：① 泥甲级自然写实电影质感＋大光圈虚化大片黑海方舟；② 深海暗青贝壳扣航海大衣＋湿润深海蓝绿珠光海妖鳞（<b>第一人露在袖口，第二人露在颈侧领口</b>，形成差异化暗线）；③ 老式木铁铆钉雨痕船用玻璃隔断＋底端递物槽；④ 严格对齐 T3712 时序＋CREW ONLY 门推开双海妖并肩踏入终局。点击任意图放大。
</div>
</div>
<div class="flow">
  镜01–03 隔断窗放第一人入船 → 镜04–05 第二人拍玻璃撞证爆红 → <b>镜06–07 切船内画幅（回头海妖化）</b> → <b>镜08 转看紧闭 CREW ONLY 门</b> → <b>镜09 切回隔断窗误判放行</b> → <b>镜10 CREW ONLY 门推开双海妖踏入（失败红标）</b> → 4.5s TAVERN LEGEND 片尾
</div>
<div class="grid">{''.join(blocks)}</div>
<div class="modal" id="m" onclick="this.classList.remove('open')"><img id="mi"/><div id="mt" style="color:#f3d285;margin-top:8px"></div></div>
<script>function zoom(e){{document.getElementById('mi').src=e.querySelector('img').src;document.getElementById('mt').textContent=e.dataset.t;document.getElementById('m').classList.add('open');}}</script>
</body></html>"""

for out in (OUT_DESK, OUT_KB):
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
print("WROTE:", OUT_DESK, os.path.getsize(OUT_DESK))
