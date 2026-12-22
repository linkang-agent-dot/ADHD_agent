"""礼包弹窗写死黑五件 → 圣诞版。图1=现役件（铺灰底放大），图2=上一版红漆鎏金冬青外框（风格锚）。
透明件：gpt 稿配准回现役件，alpha 直接用现役件（尺寸/透明边/轮廓零变化）。
python xmas_pieces.py submit [NAME...] | poll | final NAME VER
"""
import os, sys, json, subprocess, time, glob, urllib.request, ssl
import numpy as np, cv2
from PIL import Image
from scipy import ndimage

BS = chr(92)
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')   # 礼包圣诞化/
CUR = D + '/_现役件'; WORK = D + '/_work'
STYLE = os.path.dirname(D) + '/C_凌霜换装礼包/LS_pack_popup_frame_983x1600.png'
G = 'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
for d in ('inputs', 'tasks', 'raw'): os.makedirs(f'{WORK}/{d}', exist_ok=True)

COMMON = ("STYLE LOCK: same polished 2D game-UI rendering as Image 1 (bevels, metal highlights, painted texture). "
          "EDIT IMAGE 1 ONLY: keep its exact outline, silhouette, size, proportions, layout of every ornament and every edge pixel-aligned; "
          "do not add anything that sticks out of the original outline, do not move or resize anything. "
          "Christmas restyle by colors and materials only, matching Image 2 (red lacquer, polished gold, small holly leaves with red berries, "
          "small gold snowflakes). No text, no letters, no numbers. Keep the flat plain #808080 gray background around it exactly as in Image 1.")
PIECES = {
    'hb_plate_black': ('2:3', 3, "This is a video backing plate: a gold scroll-work frame with an opaque dark interior and a lower dark band. "
        "Keep all gold scroll-work gold. Turn the black interior into deep pine-green velvet with a soft warm golden glow in the center "
        "and faint tiny gold snowflakes; turn the lower dark band into deep red lacquer. Replace the small fleur ornaments with tiny holly sprigs of the same size."),
    'hb_title_banner_black': ('3:1', 2, "This is a title banner: a long scroll banner with gold rolled ends and a gold crown crest on top. "
        "Keep every gold part gold and keep the crest shape. Turn the black banner body into rich crimson-red velvet with a subtle darker red damask pattern; "
        "the rolled scroll ends become crimson with gold edges; add tiny holly berries into the crest ornament without changing its outline. Leave the banner body empty for a title."),
    'img_heros_card_skin_title7': ('3:1', 6, "This is a small label tag: a dark capsule with gold ornamental ends. "
        "Keep the gold ends gold (tiny holly accents allowed inside them). Turn the black capsule body into deep crimson-red lacquer with a soft inner glow. Keep the body empty for a short word."),
    'festival_daily_blackgold_rect': ('16:9', 1, "This is a wide bonus-panel plate: a thin gold beveled border with small corner ornaments and a warm brown interior. "
        "Keep the thin gold border and corner ornaments gold (small holly sprigs at the 4 corner ornaments). "
        "Turn the brown interior into deep pine-green velvet with a soft warm center glow and very faint tiny gold snowflakes; keep it calm and empty for item icons."),
    'HoneyBlackGold_CertificateIcon': ('1:1', 0.8166, "This is a collectible certificate ticket item icon: two stacked gold-and-black tickets with a crown and laurel emblem. "
        "Keep the ticket outline, the stacked second ticket, the bevel and perspective exactly. Turn the black panels into deep crimson-red lacquer; "
        "keep the gold borders and corner stars gold; replace the crown-and-laurel emblem in the same place and size with a gold holly wreath around a gold Christmas star."),
    'festival_fullscreen_bg': ('9:16', 0.9481, "This is a full-screen background illustration of a grand gold-and-black marble arch corridor with an autumn maple-leaf garland. "
        "Keep the same composition, camera, perspective, arches, pillars, chandelier, marble floor and lighting layout. "
        "Make it Christmas night: replace all autumn maple leaves with lush evergreen pine garlands with red velvet bows, holly and gold ornaments; "
        "small decorated Christmas trees with warm lights at the bases of the pillars; soft falling snow glimpsed through the far end; "
        "warm candle light, red and gold baubles. No people, no text. This image is full-bleed, it has no gray background."),
}

def prep(name):
    sc = PIECES[name][1]
    im = Image.open(f'{CUR}/{name}.png').convert('RGBA')
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    p = f'{WORK}/inputs/{name}_in.png'; bg.convert('RGB').save(p); return p

def submit(name):
    tj = f'{WORK}/tasks/{name}.json'
    if os.path.exists(tj): print('skip', name); return
    inp = prep(name)
    prompt = (PIECES[name][2] + ' ' + COMMON) if name != 'festival_fullscreen_bg' else (
        "EDIT IMAGE 1: " + PIECES[name][2] + " Same painterly 2D game background style as Image 1; color palette and ornament style from Image 2.")
    params = {'prompt': prompt, 'model': 'gpt', 'num_images': 2, 'aspect_ratio': PIECES[name][0]}
    r = subprocess.run(['python', G, '--tool', 'generate_image', '--submit-only', '--params', json.dumps(params, ensure_ascii=False),
                        '--file', f'reference_images={inp}', '--file', f'reference_images={STYLE}'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    o = r.stdout.strip()
    try: d = json.loads(o[o.find('{'):])
    except Exception: d = {'raw': o, 'err': r.stderr[-600:]}
    d['params'] = params; d['name'] = name
    json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(name, d.get('task_id'), d.get('error'), d.get('validation_errors'))

def poll():
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    while True:
        pending = 0
        for tj in sorted(glob.glob(WORK + '/tasks/*.json')):
            d = json.load(open(tj, encoding='utf-8'))
            if d.get('done') or not d.get('task_id'): continue
            o = subprocess.run(['python', G, '--check-task', d['task_id']], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
            try: s = json.loads(o[o.find('{'):])
            except Exception: pending += 1; continue
            if s.get('success') and s.get('result'):
                urls = s['result'] if isinstance(s['result'], list) else [s['result']]; files = []
                for i, u in enumerate(urls):
                    fn = f"{WORK}/raw/{d['name']}_v{i + 1}.png"
                    with urllib.request.urlopen(u, context=ctx, timeout=180) as resp: open(fn, 'wb').write(resp.read())
                    files.append(fn)
                d.update(done=True, result=urls, files=files); print('DONE', d['name'], flush=True)
            elif s.get('status') == 'failed' or (s.get('success') is False and s.get('status') not in ('running', 'pending')):
                d.update(done=True, failed=s); print('FAIL', d['name'], str(s)[:300], flush=True)
            else: pending += 1
            json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if pending == 0: break
        time.sleep(20)

def final(name, ver, out_name=None):
    os.makedirs(D + '/圣诞件', exist_ok=True)
    o = Image.open(f'{CUR}/{name}.png'); W, H = o.size
    g = Image.open(f'{WORK}/raw/{name}_v{ver}.png').convert('RGB')
    out_path = f"{D}/圣诞件/{out_name or ('xmas_' + name)}.png"
    if o.mode == 'RGB':   # 全屏底图：等比铺满再中心裁到原尺寸
        k = max(W / g.width, H / g.height); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS)
        x0, y0 = (g.width - W) // 2, (g.height - H) // 2; g.crop((x0, y0, x0 + W, y0 + H)).save(out_path)
        rep = {'name': name, 'ver': ver, 'size': [W, H], 'mode': 'RGB', 'file': out_path.replace(D + '/', '')}
        print(json.dumps(rep, ensure_ascii=False)); return rep
    inp = np.array(Image.open(f'{WORK}/inputs/{name}_in.png').convert('RGB')); ih, iw = inp.shape[:2]
    s = min(iw / g.width, ih / g.height); g = g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)
    can = Image.new('RGB', (iw, ih), (128, 128, 128)); can.paste(g, ((iw - g.width) // 2, (ih - g.height) // 2)); gen = np.array(can)
    def fg(x): return cv2.GaussianBlur((np.abs(x.astype(np.float32) - 128).max(2) > 18).astype(np.float32), (0, 0), 3)
    warp = np.eye(2, 3, dtype=np.float32)
    try: cc, warp = cv2.findTransformECC(fg(inp), fg(gen), warp, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    except cv2.error: cc = float('nan')
    al = cv2.warpAffine(gen, warp, (iw, ih), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    rgb = np.array(Image.fromarray(al).resize((W, H), Image.LANCZOS))
    alpha = np.array(o.convert('RGBA'))[..., 3]
    band = max(3, min(W, H) // 40)
    edge = (alpha > 0) & ~ndimage.binary_erosion(alpha > 0, iterations=band)
    gray = (np.abs(rgb.astype(int) - 128).max(2) < 16) & ((rgb.max(2).astype(int) - rgb.min(2)) < 10)
    leak = ndimage.binary_dilation(edge & gray, iterations=1) & (alpha > 0)
    rgb = cv2.inpaint(rgb, leak.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
    solid = alpha >= 250
    if solid.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
        semi = (alpha > 0) & ~solid; rgb[semi] = rgb[iy[semi], ix[semi]]
    rgb[alpha == 0] = 0
    Image.fromarray(np.dstack([rgb, alpha]), 'RGBA').save(out_path)
    rep = {'name': name, 'ver': ver, 'size': [W, H], 'mode': 'RGBA', 'ecc_cc': round(float(cc), 4), 'alpha_identical': True,
           'edge_gray_leak_pct': round(float(leak.sum()) / max(1, (alpha > 0).sum()) * 100, 2), 'file': out_path.replace(D + '/', '')}
    print(json.dumps(rep, ensure_ascii=False)); return rep

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'submit':
        for n in (a[1:] or list(PIECES)): submit(n)
    elif a[0] == 'poll': poll()
    elif a[0] == 'final': final(a[1], int(a[2]))


def hires(name, ver):
    """同 final 的配准，但停在输入放大尺度；alpha 用现役 alpha 同比放大（给按显示比例重排用，避免二次放大发糊）。"""
    os.makedirs(WORK + '/hires', exist_ok=True)
    o = Image.open(f'{CUR}/{name}.png').convert('RGBA')
    inp = np.array(Image.open(f'{WORK}/inputs/{name}_in.png').convert('RGB')); ih, iw = inp.shape[:2]
    g = Image.open(f'{WORK}/raw/{name}_v{ver}.png').convert('RGB')
    s = min(iw / g.width, ih / g.height); g = g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)
    can = Image.new('RGB', (iw, ih), (128, 128, 128)); can.paste(g, ((iw - g.width) // 2, (ih - g.height) // 2)); gen = np.array(can)
    def fg(x): return cv2.GaussianBlur((np.abs(x.astype(np.float32) - 128).max(2) > 18).astype(np.float32), (0, 0), 3)
    warp = np.eye(2, 3, dtype=np.float32)
    cc, warp = cv2.findTransformECC(fg(inp), fg(gen), warp, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    rgb = cv2.warpAffine(gen, warp, (iw, ih), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    alpha = np.array(o.resize((iw, ih), Image.LANCZOS))[..., 3]
    band = max(3, min(iw, ih) // 40)
    edge = (alpha > 0) & ~ndimage.binary_erosion(alpha > 0, iterations=band)
    gray = (np.abs(rgb.astype(int) - 128).max(2) < 16) & ((rgb.max(2).astype(int) - rgb.min(2)) < 10)
    leak = ndimage.binary_dilation(edge & gray, iterations=1) & (alpha > 0)
    rgb = cv2.inpaint(rgb, leak.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
    solid = alpha >= 250
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    semi = (alpha > 0) & ~solid; rgb[semi] = rgb[iy[semi], ix[semi]]; rgb[alpha == 0] = 0
    p = f'{WORK}/hires/{name}.png'; Image.fromarray(np.dstack([rgb, alpha]), 'RGBA').save(p); print(name, iw, ih, round(float(cc), 4)); return p

if __name__ == '__main__' and sys.argv[1] == 'hires':
    hires(sys.argv[2], int(sys.argv[3]))
