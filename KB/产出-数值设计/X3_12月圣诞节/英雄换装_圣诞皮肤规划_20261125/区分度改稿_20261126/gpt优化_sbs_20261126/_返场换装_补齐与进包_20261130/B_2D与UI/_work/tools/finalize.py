"""把选中的 gpt 改色稿对齐回原皮现役件、套原件 alpha，出入包规格 PNG + 验收数据。
python finalize.py CODE KIND VER
- 对齐：gpt 稿缩到输入画布 → ECC 仿射配准到原件（灰度）→ 缩回原件尺寸。
- alpha：直接用原件 alpha（剪裁锁死，轮廓 100% 同原皮）；半透明边缘 RGB 取最近不透明像素的颜色，避免灰底渗边。
- 验收：配准相关系数、原件轮廓外是否画出了新东西（非灰像素占比）、轮廓内是否有大片灰底（漏画）。
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
REF = B + '/_现役参考'
SUF = {'LS': '43_Skin01', 'LN': '45_Skin02', 'YM': '42_Skin05', 'FA': '30_Lv1', 'FB': '30_Lv1'}
NEW = {'LS': '43_Skin05', 'LN': '45_Skin04', 'YM': '42_Skin06', 'FA': '30_Skin03', 'FB': '30_Skin04'}
PRE = {'F': 'Role_F_', 'C': 'Role_C_', 'H': 'Img_C_H_'}
SCALE = {'F': 1, 'C': 3, 'H': 4}

def orig(code, kind):
    if kind == 'F' and code in ('FA', 'FB'):
        return Image.open(B + '/_work/inputs/FX_anchor_F_rgba.png').convert('RGBA')
    return Image.open(f'{REF}/{PRE[kind]}{SUF[code]}.png').convert('RGBA')

def run(code, kind, ver):
    o = orig(code, kind); W, H = o.size
    inp = np.array(Image.open(f'{B}/_work/inputs/{code}_{kind}_in.png').convert('RGB'))
    ih, iw = inp.shape[:2]
    g = Image.open(f'{B}/_work/raw/{code}_{kind}_v{ver}.png').convert('RGB')
    # gpt 画幅比例与输入可能略不同：先按高度对齐缩放，再在宽度方向居中裁/补灰
    s = ih / g.height; g = g.resize((round(g.width * s), ih), Image.LANCZOS)
    can = Image.new('RGB', (iw, ih), (128, 128, 128)); can.paste(g, ((iw - g.width) // 2, 0))
    gen = np.array(can)
    a_in = cv2.cvtColor(inp, cv2.COLOR_RGB2GRAY).astype(np.float32)
    a_gen = cv2.cvtColor(gen, cv2.COLOR_RGB2GRAY).astype(np.float32)
    # 用前景掩码（偏离灰底）做配准，避免颜色变化干扰
    def fg(x): return (np.abs(x.astype(np.float32) - 128).max(2) > 18).astype(np.float32)
    m_in, m_gen = cv2.GaussianBlur(fg(inp), (0, 0), 3), cv2.GaussianBlur(fg(gen), (0, 0), 3)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        cc, warp = cv2.findTransformECC(m_in, m_gen, warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    except cv2.error:
        cc = float('nan')
    aligned = cv2.warpAffine(gen, warp, (iw, ih), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(128, 128, 128))
    rgb = np.array(Image.fromarray(aligned).resize((W, H), Image.LANCZOS)).astype(np.uint8)
    alpha = np.array(o)[..., 3]
    # 改色稿轮廓比原件略窄时，原件 alpha 内会露出灰底：只在轮廓内沿边带里找「接近 #808080 的低饱和像素」并修补
    band = max(6, W // 40)
    edge_band = (alpha > 0) & ~ndimage.binary_erosion(alpha > 0, iterations=band)
    grayish = (np.abs(rgb.astype(np.int16) - 128).max(2) < 16) & ((rgb.max(2).astype(int) - rgb.min(2)) < 10)
    leak = edge_band & grayish
    leak = ndimage.binary_dilation(leak, iterations=1) & (alpha > 0)
    rgb = cv2.inpaint(rgb, leak.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
    leak_pct = round(float(leak.sum()) / max(1, (alpha > 0).sum()) * 100, 3)
    # 半透明边：取最近不透明像素颜色
    solid = alpha >= 250
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    fixed = rgb.copy(); semi = (alpha > 0) & ~solid
    fixed[semi] = rgb[iy[semi], ix[semi]]
    fixed[alpha == 0] = 0
    out = np.dstack([fixed, alpha])
    dst_dir = f'{B}/{code}'; os.makedirs(dst_dir, exist_ok=True)
    name = f'{code}_{PRE[kind]}{W}x{H}.png'
    Image.fromarray(out, 'RGBA').save(f'{dst_dir}/{name}')
    # 验收
    dev = np.abs(rgb.astype(np.int16) - 128).max(2) > 24
    outside = alpha == 0
    ring = ndimage.binary_dilation(alpha > 0, iterations=max(3, W // 150))
    extra = (dev & outside & ~ring).sum() / max(1, outside.sum())
    inside = alpha >= 250
    holes = ((~dev) & inside).sum() / max(1, inside.sum())
    ow = np.array(o)[..., :3].astype(np.float32); diff = np.abs(ow - rgb).mean(2)[inside].mean()
    rep = {'code': code, 'kind': kind, 'ver': ver, 'size': [W, H], 'mode': 'RGBA', 'ecc_cc': round(float(cc), 4),
           'warp': np.round(warp, 4).tolist(), 'new_content_outside_silhouette_pct': round(extra * 100, 3),
           'gray_holes_inside_pct': round(holes * 100, 3), 'mean_abs_rgb_change_inside': round(float(diff), 1),
           'alpha_identical_to_original': True, 'edge_gray_leak_inpainted_pct': leak_pct, 'file': f'{code}/{name}',
           'repo_name': f'{PRE[kind]}{NEW[code]}.png'}
    json.dump(rep, open(f'{dst_dir}/{code}_{kind}_qa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False))

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
