r"""x3_sprite_recolor.py — 把一张现役 UI sprite 换色成同形变体（保留 alpha/明暗细节，只改色相饱和），并克隆 .meta 换新 guid

用法：
    python x3_sprite_recolor.py <源png> <目标png> --hue 0.075 [--sat 0.78] [--vmul 1.75] [--vadd 0.08] [--sat-gate 0.15]
    例：python x3_sprite_recolor.py "Assets/Res/UI/Spirits/MechaMain/img_task_ card_siren_bg_content.png" ^
        Assets/Res/UI/Spirits/ActvDigKeys/img_Activity_digkey_row_bg_special.png --hue 0.075 --sat 0.78 --vmul 1.75 --vadd 0.08

参数：
  --hue      目标色相 0~1（橙 0.075 / 金 0.12 / 绿 0.33 / 青 0.5 / 蓝 0.6 / 紫 0.75 / 红 0.0）
  --sat      目标饱和度（默认保持源饱和×1.15）
  --vmul/--vadd  明度 v' = min(1, v*vmul + vadd)；深色底板转亮色系时要提（青绿→橙 用 1.75/0.08）
  --sat-gate 源像素饱和度低于此值视为灰色/描边，不改色相只调明度（保住白高光和黑描边）

为什么要它（2026-09-14 挖孔奖励预览「特殊地形整行橙底」案）：
- 需要「同一形状、换个颜色」的底板时，与其找美术/AI 重出，直接由现役件派生：形状、九宫边距、尺寸零偏差。
- 单纯 hue 旋转会把低饱和的青绿底转成褪色的棕（实测），必须同时定饱和 + 提明度。
- .meta 克隆后改 guid（uuid4 hex）即可，spriteBorder/textureType/平台压缩全部继承；Unity 下次刷新自动导入。
坑：源 png 若已在 Sprite Atlas 里，新图默认不进图集（packingTag 继承了也要看 atlas 规则），DrawCall 多一个，一般无所谓。
"""
import argparse
import colorsys
import os
import re
import uuid

from PIL import Image


def recolor(src, dst, hue, sat=None, vmul=1.0, vadd=0.0, sat_gate=0.15):
    im = Image.open(src).convert('RGBA')
    px = im.load()
    w, h = im.size
    out = Image.new('RGBA', im.size)
    po = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            v2 = min(1.0, v * vmul + vadd)
            if s > sat_gate:
                s2 = sat if sat is not None else min(1.0, s * 1.15)
                r2, g2, b2 = colorsys.hsv_to_rgb(hue, s2, v2)
            else:
                r2, g2, b2 = colorsys.hsv_to_rgb(hh, s, v2)
            po[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    os.makedirs(os.path.dirname(dst) or '.', exist_ok=True)
    out.save(dst)
    meta_src = src + '.meta'
    if os.path.exists(meta_src):
        meta = open(meta_src, encoding='utf-8').read()
        guid = uuid.uuid4().hex
        meta = re.sub(r'^guid: \w+', 'guid: ' + guid, meta, count=1, flags=re.M)
        open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(meta)
    else:
        guid = None
    return im.size, guid


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--hue', type=float, required=True)
    ap.add_argument('--sat', type=float, default=None)
    ap.add_argument('--vmul', type=float, default=1.0)
    ap.add_argument('--vadd', type=float, default=0.0)
    ap.add_argument('--sat-gate', type=float, default=0.15)
    a = ap.parse_args()
    size, guid = recolor(a.src, a.dst, a.hue, a.sat, a.vmul, a.vadd, a.sat_gate)
    print('saved', a.dst, size, 'meta guid', guid)
