"""按 theme_pieces.md 的「显示尺寸」宽高比重排（零变形）：
等比缩到目标高（或宽），差出来的长度只在「花纹沿该方向均匀」的区段里补：
- 横向件（标题横幅 / 染色标签 / 加赠底板）：在两端饰件和中间徽饰之间，左右各复制一段同高的平铺区，接缝 16px 交叉淡化。
- 视频框：两侧金轨在中段是笔直的，中段纵向补长（中间是被视频盖住的底）。
python relayout.py  → 圣诞件/ 下出 FrostXmasPine_* 临时名件 + relayout.json
"""
import os, json
import numpy as np
from PIL import Image

BS = chr(92)
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
HI, OUT = D + '/_work/hires', D + '/圣诞件'

def load(n): return np.array(Image.open(f'{HI}/{n}.png').convert('RGBA')).astype(np.float32)
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{n}')
def resize(a, w, h): return np.array(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)).astype(np.float32)

def insert_cols(a, x, add, fade=16):
    """在列 x 处插入 add 列：内容取 [x-add-fade, x) 的平铺块（不足时循环），两侧接缝交叉淡化。"""
    blk_w = add + fade
    src = a[:, max(0, x - blk_w):x]
    while src.shape[1] < blk_w: src = np.concatenate([src, src], 1)
    src = src[:, -blk_w:]
    left, right = a[:, :x], a[:, x:]
    t = np.linspace(0, 1, fade)[None, :, None]
    # 新块的前 fade 列和 left 的最后 fade 列融合，得到 add 列净增
    blend = left[:, -fade:] * (1 - t) + src[:, :fade] * t
    return np.concatenate([left[:, :-fade], blend, src[:, fade:], right], 1)

def insert_chunked(a, x, add, chunk, fade):
    while add > 0:
        c = min(chunk, add); a = insert_cols(a, x, c, fade); add -= c
    return a

def horizontal(name, out, TW, TH, cut_fracs, chunk=60, fade=12):
    a = load(name); s = TH / a.shape[0]; w = round(a.shape[1] * s); a = resize(a, w, TH)
    need = TW - w; parts = [need // len(cut_fracs)] * len(cut_fracs); parts[-1] += need - sum(parts)
    # 从右往左插，前面的位置不受影响
    for f, add in sorted(zip(cut_fracs, parts), reverse=True):
        a = insert_chunked(a, round(w * f), add, chunk, fade)
    assert a.shape[:2] == (TH, TW), a.shape
    save(a, out); return {'src_hires': name, 'scale': round(s, 4), 'scaled_w': w, 'inserted_px': need, 'cuts_at_frac': cut_fracs, 'chunk_px': chunk, 'fade_px': fade}

def video_frame(out, TW=684, TH=1200, y0f=0.30, y1f=0.60):
    a = load('hb_plate_black'); s = TW / a.shape[1]; h = round(a.shape[0] * s); a = resize(a, TW, h)
    y0, y1 = round(h * y0f), round(h * y1f); mid = resize(a[y0:y1], TW, (y1 - y0) + (TH - h))
    r = np.concatenate([a[:y0], mid, a[y1:]], 0); assert r.shape[:2] == (TH, TW)
    save(r, out); return {'src_hires': 'hb_plate_black', 'scale': round(s, 4), 'scaled_h': h, 'stretched_rows': [y0, y1],
                          'stretch_pct_of_band': round((TH - h) / (y1 - y0) * 100, 1), 'note': '只拉直轨段+被视频盖住的底'}

if __name__ == '__main__':
    rep = {
        'FrostXmasPine_VideoFrame_684x1200.png': video_frame('FrostXmasPine_VideoFrame_684x1200.png'),
        'FrostXmasPine_TitleBanner_1392x296.png': horizontal('hb_title_banner_black', 'FrostXmasPine_TitleBanner_1392x296.png', 1392, 296, [0.22, 0.80], chunk=40, fade=10),
        'FrostXmasPine_DyeTag_360x120.png': horizontal('img_heros_card_skin_title7', 'FrostXmasPine_DyeTag_360x120.png', 360, 120, [0.37, 0.63], chunk=10, fade=4),
        'FrostXmasPine_BonusPanel_1320x404.png': horizontal('festival_daily_blackgold_rect', 'FrostXmasPine_BonusPanel_1320x404.png', 1320, 404, [0.14, 0.86], chunk=48, fade=12),
    }
    json.dump(rep, open(OUT + '/relayout.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
