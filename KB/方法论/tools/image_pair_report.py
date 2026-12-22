"""Build auditable side-by-side screenshot reports without modifying sources.

--manifest JSON: {title,intro,items:[{id,title,left:{path,label,kind,time?},
right:{path,label,kind,time?},observations:[],proposal,gaps:[]}]}.
Video sides require a reviewed timestamp in seconds. Missing sides are explicit.
--out DIR creates JPG pairs, a self-contained HTML report and provenance JSON.
--verify additionally renders the final HTML with headless Chromium.
"""
from pathlib import Path
import argparse
import base64
import hashlib
import html
import json
import subprocess
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.stdout.reconfigure(encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', size)


def draw_wrapped(draw, xy, text, width, size=22, color='#243341'):
    x, y = xy
    line = ''
    for ch in text:
        if draw.textlength(line + ch, font=font(size)) > width:
            draw.text((x, y), line, fill=color, font=font(size))
            y += size + 8
            line = ''
        line += ch
    if line:
        draw.text((x, y), line, fill=color, font=font(size))
    return y + size + 8


def load_side(side, dest, tag):
    if not side.get('path'):
        return None, {'kind': 'missing', 'label': side['label']}
    src = Path(side['path'])
    if not src.is_file():
        raise FileNotFoundError(src)
    used = src
    if 'time' in side:
        used = dest / 'frames' / (tag + '.png')
        used.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                        '-ss', str(side['time']), '-i', str(src), '-frames:v', '1', str(used)],
                       check=True, capture_output=True, encoding='utf-8', errors='replace')
    im = Image.open(used).convert('RGB')
    im.load()
    return im, {**side, 'source_sha256': sha(src), 'image_path': str(used),
                'image_sha256': sha(used), 'size': list(im.size)}


def build(manifest, dest):
    dest.mkdir(parents=True, exist_ok=True)
    records, cards = [], []
    for item in manifest['items']:
        pair = Image.new('RGB', (1140, 1160), '#f6f3ec')
        draw = ImageDraw.Draw(pair)
        draw.text((24, 14), item['id'] + '  ' + item['title'], fill='#1d2c39', font=font(28))
        record = {'id': item['id'], 'title': item['title'], 'gaps': item.get('gaps', [])}
        for index, key in enumerate(('left', 'right')):
            side = item[key]
            im, proof = load_side(side, dest, item['id'] + '-' + key)
            record[key] = proof
            x = 20 + index * 560
            draw_wrapped(draw, (x + 2, 64), side['label'], 532, 21)
            draw_wrapped(draw, (x + 2, 124), side.get('kind', '缺图'), 532, 17, '#786949')
            draw.rectangle((x, 178, x + 540, 1138), fill='#202730')
            if im:
                scaled = ImageOps.contain(im, (540, 960), Image.Resampling.LANCZOS)
                pair.paste(scaled, (x + (540 - scaled.width) // 2, 178 + (960 - scaled.height) // 2))
            else:
                draw_wrapped(draw, (x + 28, 520), '缺图：' + side['label'], 480, 26, '#ffffff')
        image_path = dest / ('compare-' + item['id'] + '.jpg')
        pair.save(image_path, quality=94, subsampling=0)
        record['pair_path'] = str(image_path)
        record['pair_sha256'] = sha(image_path)
        records.append(record)
        img = 'data:image/jpeg;base64,' + base64.b64encode(image_path.read_bytes()).decode()
        esc = html.escape
        obs = ''.join('<li>' + esc(x) + '</li>' for x in item['observations'])
        gaps = '<p class="gap">待补：' + esc('；'.join(item['gaps'])) + '</p>' if item.get('gaps') else ''
        origin = ''.join('<p><b>' + esc(k) + '</b> ' + esc(str(item[k])) + '</p>' for k in ('left', 'right'))
        cards.append(f'<section id="{esc(item["id"])}"><h2>{esc(item["id"])} · {esc(item["title"])}</h2>'
                     f'<img alt="{esc(item["title"])}：左远航赛，右X3标杆" src="{img}">'
                     f'<div class="notes"><b>看风格差异</b><ul>{obs}</ul><p><b>推荐方向：</b>{esc(item["proposal"])}</p>{gaps}'
                     f'<details><summary>图源与日期（可追溯）</summary>{origin}</details></div></section>')
    nav = ''.join(f'<a href="#{html.escape(i["id"])}">{html.escape(i["title"])}</a>' for i in manifest['items'])
    document = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>' + html.escape(manifest['title']) + '</title><style>'
                'body{margin:0;background:#ece8e0;color:#26333f;font:16px/1.65 "Microsoft YaHei",sans-serif}'
                'main{max-width:1180px;margin:auto;padding:28px 18px}h1{font-size:30px;line-height:1.35}h2{font-size:23px;margin:0 0 18px}'
                'header{padding:18px 0 24px}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}nav a{padding:7px 12px;background:#fff;border:1px solid #c8c0b1;border-radius:5px;color:inherit;text-decoration:none}'
                'section{margin:0 0 26px;padding:22px;background:#fff;border:1px solid #d2caba;border-radius:8px;scroll-margin-top:14px}'
                'section img{display:block;width:100%;height:auto;object-fit:contain;background:#f6f3ec}ul{padding-left:24px}li{margin:8px 0}'
                '.notes{padding:18px 2px 0}.gap{padding:12px;background:#fff1d7;border-left:4px solid #b77b20}details{font-size:14px;overflow-wrap:anywhere;color:#6a655b}summary{cursor:pointer;font-size:16px}'
                '@media(max-width:600px){main{padding:14px 8px}section{padding:12px}h1{font-size:24px}h2{font-size:20px}}'
                '</style><main><header><h1>' + html.escape(manifest['title']) + '</h1><p>' + html.escape(manifest['intro']) + '</p>'
                '<p><b>左：远航赛历史画面；右：X3现役参照。</b>每张图保留整屏构图，不做重画。此页评审材质、边框、标题、按钮和页签，不用历史数值判断当前业务。</p><nav>'
                + nav + '</nav></header>' + ''.join(cards) + '</main></html>')
    target = dest / '远航赛风格并排评审.html'
    target.write_text(document, encoding='utf-8')
    (dest / 'image-provenance.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'html': str(target), 'pairs': len(records), 'bytes': target.stat().st_size}, ensure_ascii=False))
    return target


def verify(target):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 1280, 'height': 1000}, device_scale_factor=1)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(target.as_uri(), wait_until='load')
        imgs = page.locator('section img').evaluate_all('(xs)=>xs.map(x=>({ok:x.complete&&x.naturalWidth>0,embedded:x.src.startsWith("data:"),w:x.naturalWidth,h:x.naturalHeight}))')
        proofs = target.parent / 'browser-check'
        proofs.mkdir(exist_ok=True)
        for card in page.locator('section').all():
            card.screenshot(path=str(proofs / (card.get_attribute('id') + '.png')))
        page.set_viewport_size({'width': 390, 'height': 844})
        page.screenshot(path=str(proofs / 'mobile.png'))
        overflow = page.evaluate('document.documentElement.scrollWidth>innerWidth')
        result = {'pairs': len(imgs), 'all_images_decoded': all(x['ok'] for x in imgs),
                  'all_images_embedded': all(x['embedded'] for x in imgs), 'images': imgs,
                  'mobile_overflow': overflow, 'page_errors': errors, 'html_sha256': sha(target)}
        browser.close()
    result['pass'] = bool(imgs) and result['all_images_decoded'] and result['all_images_embedded'] and not errors and not overflow
    (target.parent / 'browser-verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    if not result['pass']:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding='utf-8-sig'))
    target = build(manifest, Path(args.out))
    if args.verify:
        verify(target)
