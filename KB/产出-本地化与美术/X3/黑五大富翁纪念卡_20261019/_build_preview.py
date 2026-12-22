# -*- coding: utf-8 -*-
"""生成单文件自包含审图页 预览.html（图片全部 base64 内嵌）。
重跑：python _build_preview.py   （P4 文件不存在时自动跳过该卡）"""
import base64, io, os, json, html
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
CARDS = json.load(open(os.path.join(ROOT, '_cards.json'), encoding='utf-8'))


def b64(path, w=None, fmt='JPEG'):
    im = Image.open(path)
    if fmt == 'PNG':
        buf = io.BytesIO(); im.save(buf, 'PNG'); mime = 'png'
    else:
        im = im.convert('RGB')
        if w and im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86); mime = 'jpeg'
    return f'data:image/{mime};base64,' + base64.b64encode(buf.getvalue()).decode()


def fig(path, cap, tag='', w=560, fmt='JPEG'):
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        return ''
    t = f'<span class="tag {"rec" if tag.startswith("推荐") or tag.startswith("✅") else ""}">{tag}</span>' if tag else ''
    return (f'<figure><img src="{b64(p, w, fmt)}" alt="{html.escape(cap)}"><figcaption>{t}'
            f'{html.escape(cap)}<br><code>{html.escape(path)}</code></figcaption></figure>')


parts = []
for c in CARDS:
    sc = c.get('style_cmp')
    if sc and os.path.exists(os.path.join(ROOT, sc)):
        parts.append(f'<section><h2>画风对照：{html.escape(c["title"])}（皮肤首帧 | r2 | r3 新候选）</h2>'
                     f'<figure class="wide"><img src="{b64(os.path.join(ROOT, sc), 2400)}" alt="画风对照"><figcaption><code>{html.escape(sc)}</code></figcaption></figure></section>')
parts.append('<section><h2>对照：现役卡 93 夜玫瑰（绯月假面）</h2><div class="row">'
             + fig('_参考图/nightrose_t2_face1.png', '93 face1（现役）', w=420)
             + fig('_参考图/nightrose_t2_face2.png', '93 face2（现役）', w=420)
             + fig('_参考图/nightrose_t2_memory_1.png', '93 memory_1（现役）', w=360)
             + '</div></section>')
for c in CARDS:
    if not os.path.exists(os.path.join(ROOT, c['face1'][0][0])):
        continue
    s = [f'<section><h2>{html.escape(c["title"])}</h2>',
         f'<p class="name">卡名：<b>{html.escape(c["name"])}</b></p>',
         f'<p class="desc">{html.escape(c["desc"])}</p>']
    for key, label in (('face1', 'face1（一阶，全身）'), ('face2', 'face2（二阶，同场景同框）'),
                       ('memory1', '回忆一 memory_1（576×1024）'), ('memory2', '回忆二 memory_2（576×1024）')):
        items = c.get(key, [])
        if not items and not c.get(key + '_script'):
            continue
        s.append(f'<h3>{label}{"（图待出）" if not items else ""}</h3><div class="row">')
        for path, cap, tag in items:
            s.append(fig(path, cap, tag, w=420 if key.startswith('memory') else 560))
        s.append('</div>')
        if key in ('memory1', 'memory2') and c.get(key + '_script'):
            sc = c[key + '_script']
            s.append(f'<div class="script"><p><b>「{html.escape(sc["title"])}」</b> {html.escape(sc["plot"])}</p><ol>')
            for who, line in sc['lines']:
                s.append(f'<li><span class="who">{html.escape(who)}</span>{html.escape(line)}</li>')
            s.append('</ol></div>')
    s.append('<h3>道具图标 256×256（从推荐 face1 派生）</h3><div class="row">')
    s.append(fig(c['icon'], '道具图标', fmt='PNG'))
    s.append(fig(c['icon_cmp'], '对比现役 93 图标', w=512, fmt='PNG'))
    s.append('</div>')
    if c.get('notes'):
        s.append('<h3>自检</h3><ul>' + ''.join(f'<li>{html.escape(n)}</li>' for n in c['notes']) + '</ul>')
    s.append('</section>')
    parts.append(''.join(s))

page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五纪念卡审图</title>
<style>
:root{{--bg:#16171c;--card:#20222a;--fg:#e8e8ec;--mute:#9aa0ad;--acc:#7fb4ff;--rec:#3fb27f}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,"Microsoft YaHei",sans-serif}}
main{{max-width:1500px;margin:0 auto;padding:16px}}
h1{{font-size:22px}} h2{{font-size:19px;border-bottom:1px solid #333;padding-bottom:6px}} h3{{font-size:16px;color:var(--acc)}}
section{{background:var(--card);border-radius:10px;padding:12px 16px;margin:16px 0}}
.row{{display:flex;flex-wrap:wrap;gap:12px}}
figure{{margin:0;flex:0 1 300px;max-width:100%}} figure img{{width:100%;border-radius:6px;display:block}}
figure.wide{{flex:1 1 100%}}
figcaption{{font-size:13px;color:var(--mute);margin-top:4px;word-break:break-all}}
code{{font-size:11px}}
.tag{{display:inline-block;background:#555;color:#fff;border-radius:4px;padding:0 6px;margin-right:6px;font-size:12px}}
.tag.rec{{background:var(--rec)}}
.name{{font-size:17px}} .desc{{color:#d6d0c0}}
.script{{background:#1a1c22;border-radius:8px;padding:8px 14px;margin-top:8px}}
.who{{display:inline-block;min-width:3em;color:var(--acc)}}
</style></head><body><main>
<h1>X3 黑五大富翁纪念卡 · 卡面候选（2026-10-19）</h1>
<p>只落 KB，未碰仓库 / DK / 配置。卡面母版 1360×2048（金框烤进图），落库版 680×1024；剧情图 576×1024。绿色「推荐」= 建议选项。</p>
{''.join(parts)}
</main></body></html>'''
open(os.path.join(ROOT, '预览.html'), 'w', encoding='utf-8').write(page)
print('预览.html', round(len(page) / 1e6, 2), 'MB')
