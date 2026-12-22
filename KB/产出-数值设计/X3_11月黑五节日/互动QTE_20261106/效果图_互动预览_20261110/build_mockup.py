"""互动预览效果图：福箱页加「互动预览」按钮 + 点开后的带框小窗。

底图＝万圣福箱实机录屏帧（同一 UIActvCrafting 界面，挂的是夜玫瑰；艾琳娜期界面结构相同）。
按钮＝复用现役 ▶ 宣传CG按钮(BtnPlayCG)的金圈，圈内换成层3「亲昵」按钮图标(img_club_interact_intimate)的金色双心。
小窗＝标题条与 × 取自同界面现役「至尊套装」弹窗；边框＝艾琳娜现役互动边框 img_heroclub_elina_104703_interact_frame_bg；
框内画面＝艾琳娜现役层3 视频第0帧（正式版为 QTE 片播到第一个等待段的画面）。

用法：python build_mockup.py <素材目录> <输出目录>
素材目录需含：f45.png f49_full.png elina_l3_f0.png assets/img_club_interact_intimate.png assets/img_heroclub_elina_104703_interact_frame_bg.png
"""
import base64
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
GAME_W, GAME_H = 940, 1740            # 录屏左侧游戏区
FONT = "C:/Windows/Fonts/msyhbd.ttc"


def p(name):
    return os.path.join(SRC, name)


def text_outline(draw, xy, s, size, fill=(255, 255, 255), stroke=(40, 20, 10), anchor="mm"):
    f = ImageFont.truetype(FONT, size)
    draw.text(xy, s, font=f, fill=fill, stroke_width=max(2, size // 10), stroke_fill=stroke, anchor=anchor)


def circle_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse((size[0] / 2 - r, size[1] / 2 - r, size[0] / 2 + r, size[1] / 2 + r), fill=255)
    return m


# ---------- A：福箱页 + 新按钮 ----------
base = Image.open(p("f45.png")).convert("RGBA").crop((0, 0, GAME_W, GAME_H))
PLAY_C, R = (95, 1017), 50
ring = base.crop((PLAY_C[0] - R, PLAY_C[1] - R, PLAY_C[0] + R, PLAY_C[1] + R)).copy()
# 抹掉 ▶：圈内深色盘
inner_col = ring.getpixel((22, 50))
disc = Image.new("RGBA", ring.size, (16, 10, 8, 255))
ring.paste(disc, (0, 0), circle_mask(ring.size, 37))
hearts = Image.open(p("assets/img_club_interact_intimate.png")).convert("RGBA").crop((66, 66, 190, 190)).resize((60, 60), Image.LANCZOS)
ring.alpha_composite(hearts, (20, 20))
btn = Image.new("RGBA", ring.size, (0, 0, 0, 0))
btn.paste(ring, (0, 0), circle_mask(ring.size, R - 1))
NEW_C = (205, 1017)
mock_a = base.copy()
mock_a.alpha_composite(btn, (NEW_C[0] - R, NEW_C[1] - R))
d = ImageDraw.Draw(mock_a)
text_outline(d, (NEW_C[0], NEW_C[1] + R + 18), "互动预览", 24)

# 标注版
anno_a = mock_a.copy()
da = ImageDraw.Draw(anno_a)
da.rounded_rectangle((NEW_C[0] - R - 8, NEW_C[1] - R - 8, NEW_C[0] + R + 8, NEW_C[1] + R + 40), radius=10, outline=(255, 60, 60), width=4)
text_outline(da, (NEW_C[0] + R + 20, NEW_C[1] - 10), "新增：互动预览", 26, fill=(255, 90, 90), stroke=(0, 0, 0), anchor="lm")
text_outline(da, (NEW_C[0] + R + 20, NEW_C[1] + 24), "复用宣传CG按钮同款金圈", 20, fill=(255, 220, 220), stroke=(0, 0, 0), anchor="lm")

# ---------- B：带框小窗 ----------
dim = base.copy()
# v4（用户 11-10「明显有遮挡」）：遮罩加深让边带外沿融进背景；小窗缩到约 58% 屏宽；
# 标题条与 × 整体放在边框上沿之外留间距、不压边框；「标题＋边框」整体上下居中。
# 遮罩颜色＝边框角上像素（即补的边带色），让边带外沿和遮罩同色、不显硬矩形；代码里同样运行时读边框 (2,2) 像素。
_band = Image.open(p("framefix/img_heroclub_elina_104703_interact_frame_bg.png")).convert("RGB").getpixel((2, 2))
dim.alpha_composite(Image.new("RGBA", dim.size, _band + (228,)))
FW, FH = 545, 872                      # 约 58% 屏宽，5:8
BANNER_H, GAP = 62, 16                 # 标题条高（取自现役弹窗条 333..628 x 342..404）、与边框间距
_total = BANNER_H + GAP + FH
_top = (GAME_H - _total) // 2
FX, FY = (GAME_W - FW) // 2, _top + BANNER_H + GAP
# v3：回到现役结构——视频与边框同尺寸叠放、视频等比铺满（ScaleAndCrop），边框在最上层。
# v1/v2 漏边的真因是 11 月边框图不贴边（!5359/5360/5361 已修）；用修好的边框同尺寸叠放即不漏。
# v2 的内缩方案作废。
VIDEO_RECT_1000 = (0, 0, 1000, 1600)            # 同尺寸铺满
sx, sy = FW / 1000, FH / 1600
vl, vt, vr, vb = (int(VIDEO_RECT_1000[0] * sx), int(VIDEO_RECT_1000[1] * sy),
                  int(VIDEO_RECT_1000[2] * sx), int(VIDEO_RECT_1000[3] * sy))
rw, rh = vr - vl, vb - vt
video = Image.open(p("elina_l3_f0.png")).convert("RGBA")
vw, vh = video.size
# cover 填满内缩矩形（等比，居中裁）
scale = max(rw / vw, rh / vh)
video = video.resize((int(vw * scale) + 1, int(vh * scale) + 1), Image.LANCZOS)
ox, oy = (video.width - rw) // 2, (video.height - rh) // 2
video = video.crop((ox, oy, ox + rw, oy + rh))
frame = Image.open(p("framefix/img_heroclub_elina_104703_interact_frame_bg.png")).convert("RGBA").resize((FW, FH), Image.LANCZOS)   # 修后贴边版（!5359）
win = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
win.alpha_composite(video, (vl, vt))
win.alpha_composite(frame)
mock_b = dim.copy()
mock_b.alpha_composite(win, (FX, FY))

# 标题条：取现役「至尊套装」条，左右端保留、中段横向拉长后写新标题
pop = Image.open(p("f49_full.png")).convert("RGBA")
banner = pop.crop((333, 344, 628, 404))
bw, bh = banner.size
cap = 40
left, right = banner.crop((0, 0, cap, bh)), banner.crop((bw - cap, 0, bw, bh))
mid_slice = banner.crop((cap + 2, 0, cap + 6, bh))
title = "新亲密互动，等你解锁"
mid_w = 400
mid = mid_slice.resize((mid_w, bh), Image.NEAREST)
new_banner = Image.new("RGBA", (cap * 2 + mid_w, bh))
new_banner.alpha_composite(left, (0, 0))
new_banner.alpha_composite(mid, (cap, 0))
new_banner.alpha_composite(right, (cap + mid_w, 0))
db = ImageDraw.Draw(new_banner)
text_outline(db, (new_banner.width // 2, bh // 2), title, 30, fill=(255, 226, 150), stroke=(60, 30, 5))
BX = (GAME_W - new_banner.width) // 2
mock_b.alpha_composite(new_banner, (BX, _top))
# × 关闭：取现役弹窗的 ×，放在标题条右侧，与标题条垂直居中，不压边框
xbtn = pop.crop((755, 339, 801, 385))
mock_b.alpha_composite(xbtn, (BX + new_banner.width + 8, _top + (bh - xbtn.height) // 2))

anno_b = mock_b.copy()
dbb = ImageDraw.Draw(anno_b)
dbb.rectangle((FX - 6, FY - 6, FX + FW + 6, FY + FH + 6), outline=(255, 60, 60), width=4)
text_outline(dbb, (GAME_W // 2, FY + FH + 40), "框内＝互动视频缩小播放，播到第一个QTE的等待画面停住", 22, fill=(255, 220, 220), stroke=(0, 0, 0))
text_outline(dbb, (GAME_W // 2, FY + FH + 74), "边框＝该皮现役互动边框；标题在框外上方，不压画面", 22, fill=(255, 220, 220), stroke=(0, 0, 0))

for name, im in [("A_福箱页_加互动预览按钮", mock_a), ("A_福箱页_加互动预览按钮_标注", anno_a),
                 ("B_互动预览小窗", mock_b), ("B_互动预览小窗_标注", anno_b)]:
    im.convert("RGB").save(os.path.join(OUT, name + ".png"))


def b64(im, w=470):
    im = im.convert("RGB")
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>互动预览效果图</title>
<style>body{{background:#16130f;color:#eee;font-family:"Microsoft YaHei",sans-serif;margin:16px}}
.row{{display:flex;flex-wrap:wrap;gap:20px}} figure{{margin:0}} img{{max-width:100%;border:1px solid #444}}
figcaption{{margin:6px 0 0;color:#e8c98a}} li{{margin:4px 0}}</style></head><body>
<h2>艾琳娜至尊 · 福箱「互动预览」效果图（2026-11-10）</h2>
<ul>
<li>底图＝万圣福箱实机录屏帧（同一 UIActvCrafting 界面；艾琳娜期结构相同，界面里显示的是夜玫瑰）。</li>
<li>按钮：放在 ▶ 宣传CG 右侧同一行，复用 ▶ 的金圈，圈内是层3「亲昵」按钮的双心图标；显示条件＝这期至尊皮的层3 有 QTE 时间轴。</li>
<li>小窗：不全屏。框＝该皮互动边框（已修贴边版，!5359），与视频同尺寸叠放、边框在最上层，和现役俱乐部完全同结构，整窗等比缩小；播到第一个 QTE 等待画面停住；标题「新亲密互动，等你解锁」在框外上方，标题条和 × 取自同界面的「至尊套装」弹窗。</li>
<li>框内画面暂用艾琳娜现役层3 第0帧示意；正式为新 QTE 片。</li>
</ul>
<h3>现役对齐参数（UIHeroClub.prefab @ origin/dev_festival 0911e60c17e）</h3>
<table border="1" cellpadding="4" style="border-collapse:collapse;font-size:13px">
<tr><th>节点</th><th>锚点</th><th>尺寸/偏移</th><th>组件</th><th>层级</th></tr>
<tr><td>Root/Cg</td><td>(0,0)~(1,1) 铺满</td><td>高 -207，y +12.8</td><td>黑底 Image + RectMask2D（padding 0）</td><td>容器</td></tr>
<tr><td>Cg/FirstFrame</td><td>铺满 Cg</td><td>0</td><td>Image</td><td>1</td></tr>
<tr><td>Cg/VideoRoot（嵌套 Res/Video/Prefab/VideoRoot.prefab）</td><td>铺满 Cg</td><td>0</td><td>视频播放器，ScaleMode 默认 ScaleAndCrop（等比铺满裁边）</td><td>2</td></tr>
<tr><td>Cg/FrameOverlay</td><td>铺满 Cg</td><td>0</td><td>Image（DK_InteractBackground），不吃点击</td><td>3（最上）</td></tr>
</table>
<p>结论：现役是「三层同尺寸叠放、视频等比铺满」，<b>不漏靠的是边框图本身贴满画布四边</b>（夜玫瑰 104203 等 9 张第 0 行/列 100% 不透明，实机帧：万圣录屏 review_r23 第 46s）。艾琳娜 104703 / 星璃 104404 两张边框外沿透明 → 俱乐部和小窗都会漏；已补边带修复（!5359 dev_festival / !5360 dev_festival_11 / !5361 dev）。<br>
小窗做法：<b>节点结构与参数原样复用</b>（容器 + VideoRoot + FrameOverlay，全部铺满、FrameOverlay 最上层、ScaleAndCrop），<b>不做任何内缩</b>，整窗等比缩小到约屏宽 58%；标题条与 × 在边框上沿之外、不压边框，标题＋边框整体上下居中；遮罩加深让边带融进背景。v2 的内缩方案作废。</p>
<div class="row">
<figure><img src="{b64(mock_a)}"><figcaption>A 福箱页（干净版）</figcaption></figure>
<figure><img src="{b64(anno_a)}"><figcaption>A 福箱页（标注版）</figcaption></figure>
<figure><img src="{b64(mock_b)}"><figcaption>B 预览小窗（干净版）</figcaption></figure>
<figure><img src="{b64(anno_b)}"><figcaption>B 预览小窗（标注版）</figcaption></figure>
</div></body></html>"""
with open(os.path.join(OUT, "互动预览_效果图_艾琳娜福箱_v4.html"), "w", encoding="utf-8") as fh:
    fh.write(html)
print("ok", OUT)
