# -*- coding: utf-8 -*-
"""美术资源总览 HTML（单文件自包含，可直接转发）。

用法：python x3_art_gallery_html.py <spec.json> <out.html>

spec.json:
{
  "title": "万圣美术资源总览",
  "subtitle": "……",
  "sections": [
    {"name": "至尊皮肤 CG", "note": "说明", "items": [
       {"path": "a.mp4", "label": "夜玫瑰宣传CG v1", "tag": "待定", "note": "…"},
       {"path": "b.png", "label": "…"},
       {"glob": "dir/*.png", "exclude": ["_预览图", "_作废"]}     // 批量，label 取文件名
    ]}
  ]
}

为什么：美术验收要一页看全（图 + 视频 + 状态标签），并且能单文件发给美术/制作人。
- 图：缩略图 ≤480px + 点击看大图 ≤1600px，都用 WebP(带透明) base64 内嵌；透明图用棋盘格底，一眼看出抠没抠干净。
- 视频：ffmpeg 压到短边 ≤540、CRF 30 后 base64 内嵌（原片动辄 10MB+，压完 1~3MB）。
- 每格标原始尺寸 / 文件大小 / 路径，方便对规格。
"""
import base64, glob, html, io, json, os, subprocess, sys, tempfile
from PIL import Image

IMG_EXT = ('.png', '.jpg', '.jpeg', '.webp')
VID_EXT = ('.mp4', '.mov', '.webm')


def b64img(im, maxside, q=82):
    im = im.copy()
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGBA')
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=q, method=4)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


def b64video(path, short=540, crf=32):
    tmp = os.path.join(tempfile.mkdtemp(), 'v.mp4')
    vf = "scale='if(gt(iw,ih),-2,%d)':'if(gt(iw,ih),%d,-2)'" % (short, short)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vf', vf, '-c:v', 'libx264', '-preset', 'slow',
                    '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', tmp], check=True)
    data = open(tmp, 'rb').read()
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                            '-show_entries', 'format=duration', '-of', 'json', path], capture_output=True, text=True)
    j = json.loads(probe.stdout or '{}')
    st = (j.get('streams') or [{}])[0]
    info = '%sx%s · %.1fs' % (st.get('width'), st.get('height'), float(j.get('format', {}).get('duration', 0)))
    return 'data:video/mp4;base64,' + base64.b64encode(data).decode(), info, len(data)


def expand(items, base):
    out = []
    for it in items:
        if 'glob' in it:
            for p in sorted(glob.glob(os.path.join(base, it['glob']))):
                name = os.path.basename(p)
                if any(x in name for x in it.get('exclude', [])):
                    continue
                if p.lower().endswith(IMG_EXT + VID_EXT):
                    out.append({'path': p, 'label': os.path.splitext(name)[0], 'tag': it.get('tag', ''), 'note': it.get('note', '')})
        else:
            d = dict(it)
            d['path'] = os.path.join(base, it['path'])
            out.append(d)
    return out


def fmt_size(n):
    return '%.1f MB' % (n / 1048576) if n > 1048576 else '%d KB' % (n // 1024)


def build(spec, base):
    cards_html, nav, total = [], [], 0
    for si, sec in enumerate(spec['sections']):
        sid = 's%d' % si
        items = expand(sec['items'], base)
        nav.append('<a href="#%s">%s <span>%d</span></a>' % (sid, html.escape(sec['name']), len(items)))
        cards = []
        for it in items:
            p = it['path']
            if not os.path.exists(p):
                print('MISSING', p)
                continue
            fsize = os.path.getsize(p)
            tag = it.get('tag', '')
            tagh = '<b class="tag t-%s">%s</b>' % ({'待定': 'warn', '待修': 'bad', '已上线': 'ok', '已落库': 'ok', '生成中': 'warn'}.get(tag, 'n'), html.escape(tag)) if tag else ''
            note = '<div class="note">%s</div>' % html.escape(it['note']) if it.get('note') else ''
            if p.lower().endswith(VID_EXT):
                src, info, enc = b64video(p, short=it.get('short', 540))
                total += enc
                media = '<video src="%s" controls loop muted playsinline preload="metadata"></video>' % src
                meta = '%s · 原片 %s' % (info, fmt_size(fsize))
                cls = 'card vid'
            else:
                im = Image.open(p)
                im.load()
                alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
                thumb, big = b64img(im, 480), b64img(im, 1200, 78)
                total += len(thumb) + len(big)
                media = '<img src="%s" data-big="%s" loading="lazy" class="%s">' % (thumb, big, 'alpha' if alpha else '')
                meta = '%dx%d%s · %s' % (im.width, im.height, ' · 透明' if alpha else '', fmt_size(fsize))
                cls = 'card'
            rel = os.path.relpath(p, base)
            cards.append('<div class="%s"><div class="m">%s</div><div class="cap"><div class="lbl">%s %s</div>'
                         '<div class="meta">%s</div>%s<div class="path" title="%s">%s</div></div></div>'
                         % (cls, media, html.escape(it['label']), tagh, meta, note, html.escape(rel), html.escape(rel)))
        secnote = '<p class="snote">%s</p>' % html.escape(sec['note']) if sec.get('note') else ''
        cards_html.append('<section id="%s"><h2>%s</h2>%s<div class="grid%s">%s</div></section>'
                          % (sid, html.escape(sec['name']), secnote, ' wide' if sec.get('wide') else '', ''.join(cards)))
    return TEMPLATE.replace('{{TITLE}}', html.escape(spec['title'])).replace('{{SUB}}', html.escape(spec.get('subtitle', ''))) \
        .replace('{{NAV}}', ''.join(nav)).replace('{{BODY}}', ''.join(cards_html)), total


TEMPLATE = r'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}</title><style>
:root{--bg:#141217;--panel:#1e1b22;--line:#322c38;--fg:#ece6f0;--dim:#9a90a3;--acc:#ff8a3d;--ok:#5fd18a;--warn:#f2c14e;--bad:#ff5d5d}
@media (prefers-color-scheme: light){:root:not([data-theme="dark"]){--bg:#f6f3f8;--panel:#fff;--line:#e2dbe8;--fg:#221d27;--dim:#6f6578}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 "Microsoft YaHei",system-ui,sans-serif}
header{padding:20px 16px 8px;max-width:1500px;margin:auto}h1{margin:0;font-size:24px}h1 em{color:var(--acc);font-style:normal}
.sub{color:var(--dim);margin-top:4px}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 16px;display:flex;gap:8px;flex-wrap:wrap;max-width:1500px;margin:auto}
nav a{color:var(--fg);text-decoration:none;padding:4px 10px;border:1px solid var(--line);border-radius:14px;background:var(--panel);font-size:13px}
nav a span{color:var(--dim)}nav a:hover{border-color:var(--acc)}
main{max-width:1500px;margin:auto;padding:0 16px 60px}section{padding-top:18px}h2{font-size:18px;margin:6px 0;border-left:4px solid var(--acc);padding-left:8px}
.snote{color:var(--dim);margin:0 0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}.grid.wide{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.card.vid{grid-column:span 1}
.m{background:#0c0b0e;display:flex;align-items:center;justify-content:center;aspect-ratio:3/4}
.m img{max-width:100%;max-height:100%;cursor:zoom-in}
.m img.alpha{background:repeating-conic-gradient(#555 0 25%,#777 0 50%) 0 0/16px 16px}
.m video{width:100%;height:100%;object-fit:contain;background:#000}
.cap{padding:8px 10px;display:flex;flex-direction:column;gap:2px}.lbl{font-weight:600;word-break:break-all}
.meta,.path{color:var(--dim);font-size:12px}.path{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.note{font-size:12px;color:var(--warn)}
.tag{font-size:11px;padding:1px 6px;border-radius:8px;margin-left:4px;font-weight:600}.t-ok{background:#1f4d33;color:var(--ok)}.t-warn{background:#4d3f17;color:var(--warn)}.t-bad{background:#4d1c1c;color:var(--bad)}.t-n{background:#333;color:#ddd}
#lb{position:fixed;inset:0;background:rgba(0,0,0,.88);display:none;align-items:center;justify-content:center;z-index:20;cursor:zoom-out}
#lb img{max-width:96vw;max-height:94vh}#lb img.alpha{background:repeating-conic-gradient(#555 0 25%,#777 0 50%) 0 0/20px 20px}
@media (max-width:600px){.grid,.grid.wide{grid-template-columns:repeat(2,1fr)}}
</style></head><body>
<header><h1>{{TITLE}}</h1><div class="sub">{{SUB}}</div></header><nav>{{NAV}}</nav><main>{{BODY}}</main>
<div id="lb"><img></div>
<script>
const lb=document.getElementById('lb'),li=lb.querySelector('img');
document.addEventListener('click',e=>{const t=e.target;if(t.tagName==='IMG'&&t.dataset.big){li.src=t.dataset.big;li.className=t.className;lb.style.display='flex'}else if(t===lb||t===li){lb.style.display='none'}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')lb.style.display='none'});
</script></body></html>'''


if __name__ == '__main__':
    spec_path, out = sys.argv[1], sys.argv[2]
    spec = json.load(open(spec_path, encoding='utf-8'))
    base = spec.get('base', os.path.dirname(os.path.abspath(spec_path)))
    page, total = build(spec, base)
    open(out, 'w', encoding='utf-8').write(page)
    print('written', out, fmt_size(os.path.getsize(out)))
