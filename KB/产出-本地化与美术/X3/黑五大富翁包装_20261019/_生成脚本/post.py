# -*- coding: utf-8 -*-
"""黑五大富翁候选后处理（复用万圣 post.py，仅改说明）。
bg  : raw 9:16 -> 居中裁到 9:16 -> 540x960 RGB
透明件: raw 绿幕 -> grfal remove_background -> 裁 bbox -> 按周年原件占位缩放贴入原尺寸画布 -> despill -> verify
用法: python post.py <kind> <raw.png> <out.png>
kind = bg | island | icon
"""
import sys, json, re, subprocess, os, time, urllib.request
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
G = r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
S = r'C:\Users\linkang\.claude\skills\x3-media\scripts' + '\\'
BASE = 'https://grfal.tap4fun.com'


def grfal_json(args):
    t = subprocess.run([sys.executable, G] + args, capture_output=True).stdout.decode('utf-8', 'replace')
    m = re.search(r'\{.*\}', t, re.S)
    return json.loads(m.group(0)) if m else {'_raw': t[:500]}


def urls(d):
    out = []
    def w(v):
        if isinstance(v, str) and re.search(r'\.(png|webp|jpg)$', v.split('?')[0], re.I):
            out.append(v if v.startswith('http') else BASE + v)
        elif isinstance(v, dict):
            [w(x) for x in v.values()]
        elif isinstance(v, list):
            [w(x) for x in v]
    w(d)
    return out


def remove_bg(src, dst):
    d = grfal_json(['--tool', 'remove_background', '--file', 'image_paths=' + src])
    for _ in range(40):
        us = urls(d)
        if us:
            urllib.request.urlretrieve(us[0], dst)
            return
        tid = d.get('task_id')
        if not tid:
            raise RuntimeError('remove_bg 无结果: ' + json.dumps(d, ensure_ascii=False)[:500])
        time.sleep(10)
        d2 = grfal_json(['--check-task', tid])
        d2.setdefault('task_id', tid)
        d = d2
    raise RuntimeError('remove_bg 超时')


def main():
    kind, raw, out = sys.argv[1:4]
    if kind == 'bg':
        im = Image.open(raw).convert('RGB')
        w, h = im.size
        tw = round(h * 9 / 16)
        if tw <= w:
            im = im.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h))
        else:
            th = round(w * 16 / 9)
            im = im.crop((0, (h - th) // 2, w, (h - th) // 2 + th))
        im.resize((540, 960), Image.LANCZOS).save(out)
        print('bg ok', out)
        return
    cut = out[:-4] + '_cut_full.png'
    remove_bg(raw, cut)
    im = Image.open(cut).convert('RGBA')
    a = im.getchannel('A').point(lambda v: 255 if v > 8 else 0)
    im = im.crop(a.getbbox())
    if kind == 'island':   # 周年原件：184x224，主体底边贴 y=203，最大宽≈156、高≈168
        W, H, maxw, maxh, bottom = 184, 224, 156, 168, 203
    else:                  # 入口图标：124x136，参照马戏版 bbox(2,0,122,136)，留 2px 边
        W, H, maxw, maxh, bottom = 124, 136, 120, 132, None
    s = min(maxw / im.width, maxh / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = (W - im.width) // 2
    y = (bottom - im.height) if bottom else (H - im.height) // 2
    canvas.paste(im, (x, y), im)
    tmp = out[:-4] + '_nodespill.png'
    canvas.save(tmp)
    subprocess.run([sys.executable, S + 'despill_alpha.py', '--in', tmp, '--out', out])
    os.remove(tmp)
    r = subprocess.run([sys.executable, S + 'verify_transparency.py', out], capture_output=True)
    print(r.stdout.decode('utf-8', 'replace'))
    print('verify exit', r.returncode)


if __name__ == '__main__':
    main()
