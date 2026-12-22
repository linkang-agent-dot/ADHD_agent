# 海兽贴图掩膜换色：只换紫/蓝紫区(H 0.55~0.95, S>smin)，暗部鳞片/腹甲保留。
# 用法: python beast_recolor.py <src_D.tga> <out.png> <hue0-1> [sat_mul] [val_mul] [val_add] [smin=0.08] [mode=flat|blackgold]
# blackgold：按明度曲线 ((V-0.4)/0.6)^1.6 换色，亮部金/中暗部黑。10-16 用户定二期=黑金配黑五包装
# ☠smin 别用 0.25：SeaDragon2 的暗紫鳞片/飘带饱和度只有 0.1~0.25，阈值高了会漏换（10-16 实测漏 11 万像素，实机上是一圈紫飘带）
# 例(A 金潮): python beast_recolor.py W_K_SeaDragon2_D.tga out.png 0.11 0.85 1.15 0.08
import sys, numpy as np
from PIL import Image
import matplotlib.colors as mc
src, out, hue = sys.argv[1], sys.argv[2], float(sys.argv[3])
sm, vm, va = (float(x) for x in (sys.argv[4:7] + ["1", "1", "0"][len(sys.argv[4:7]):]))
smin = float(sys.argv[7]) if len(sys.argv) > 7 else 0.08
mode = sys.argv[8] if len(sys.argv) > 8 else 'flat'
im = Image.open(src); alpha = im.getchannel("A") if im.mode == "RGBA" else None
hsv = mc.rgb_to_hsv(np.asarray(im.convert("RGB")).astype(np.float32) / 255)
H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
m = (H > 0.55) & (H < 0.95) & (S > smin)
if mode == 'blackgold':
    # 明度曲线：亮部(V≥0.85)留金，中间调压黑，暗部纯黑 ⇒ 黑底金边
    # v2(10-16 用户嫌黑边明显)：黑点 0.4→0.22、gamma 1.6→1.15、底 0.03→0.10 ⇒ 鳍边是暗铜过渡不是黑线
    nv = np.clip((V - 0.22) / 0.78, 0, 1) ** 1.15 * vm + 0.10
    hsv[..., 0] = np.where(m, hue, H)
    hsv[..., 1] = np.where(m, np.clip(S * sm, 0, 1), S)
    hsv[..., 2] = np.where(m, np.clip(nv, 0, 1), V)
else:
    hsv[..., 0] = np.where(m, hue, H); hsv[..., 1] = np.where(m, np.clip(S * sm, 0, 1), S); hsv[..., 2] = np.where(m, np.clip(V * vm + va, 0, 1), V)
res = Image.fromarray((mc.hsv_to_rgb(hsv) * 255).astype(np.uint8))
if alpha: res.putalpha(alpha)
res.save(out); print("saved", out)
