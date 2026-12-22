"""星璃老虎机加「互动预览」按钮的位置效果图（11-12）。
底图＝功能总览实机截图 slot.jpg（656 宽≈1080 设计宽，比例 0.607）；按钮＋标签裁自福箱效果图 A（940 宽，比例 0.870）。
位置＝宣传 CG ▶ 按钮右侧同一行，中心水平 +170（设计单位），与代码 SlotInteractPreviewOffset 一致。
用法：python build_slot_mockup.py
"""
from PIL import Image, ImageDraw, ImageFont
import os
KB = r"C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日"
base = Image.open(os.path.join(KB, r"功能总览_20261111\media\slot.jpg")).convert("RGB")
game = base.crop((0, 0, 656, base.height))
src = Image.open(os.path.join(KB, r"互动QTE_20261106\效果图_互动预览_20261110\A_福箱页_加互动预览按钮.png")).convert("RGBA")
# 只取金圈（圆形遮罩，源图圈心约 (205,1020) 半径 47），标签另行描边绘制，免得把福箱底色一起贴过来
r = 47
btn = src.crop((205 - r, 1020 - r, 205 + r, 1020 + r))
k = 0.607 / 0.870
btn = btn.resize((round(btn.width * k), round(btn.height * k)), Image.LANCZOS)
mask = Image.new("L", btn.size, 0); ImageDraw.Draw(mask).ellipse((0, 0, btn.width - 1, btn.height - 1), fill=255)
cg = (192, 455)                                  # 实机 ▶ 中心
cx, cy = cg[0] + round(170 * 0.607), cg[1]
game.paste(btn, (cx - btn.width // 2, cy - btn.height // 2), mask)
lf = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 17)
ImageDraw.Draw(game).text((cx, cy + round(92 * 0.607)), "互动预览", font=lf, fill=(255, 255, 255),
                          stroke_width=2, stroke_fill=(40, 20, 10), anchor="mm")
by = cy - btn.height // 2
game.save("A_老虎机_加互动预览按钮.png")
ann = game.copy(); d = ImageDraw.Draw(ann)
f = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 18)
d.rectangle((cx - 48, by - 6, cx + 48, cy + 72), outline=(0, 255, 120), width=3)
d.text((cx + 56, by + 10), "互动预览\n宣传CG右侧同排(+170)\n不压转轮/抽奖按钮", font=f, fill=(0, 255, 120), stroke_width=2, stroke_fill=(0, 0, 0))
ann.save("A_老虎机_加互动预览按钮_标注.png")
print("ok", cx, by, btn.size)
