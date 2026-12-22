# README.md + 决策记录 + final.json 曲线 → 单文件自包含 HTML（无外链、无图片文件）
import json, re, html, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, '../模拟_20261201')


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<span class="ref">\1</span>', s)   # 本地链接转成纯文本，单文件不外链
    return s.replace('\\|', '|')


def md(text):
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            j = i + 1
            while not lines[j].startswith('```'): j += 1
            out.append('<pre>' + html.escape('\n'.join(lines[i + 1:j])) + '</pre>'); i = j + 1; continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in re.split(r'(?<!\\)\|', lines[i].strip())[1:-1]]); i += 1
            h = rows[0]; body = [r for r in rows[2:]]
            t = '<div class="tw"><table><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in h) + '</tr>'
            t += ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body)
            out.append(t + '</table></div>'); continue
        m = re.match(r'^(#{1,4}) (.*)', l)
        if m: out.append(f'<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>'); i += 1; continue
        if l.startswith('> '): out.append(f'<p class="note">{inline(l[2:])}</p>'); i += 1; continue
        if re.match(r'^\s*(- |\d+\. )', l):
            items = []
            while i < len(lines) and re.match(r'^\s*(- |\d+\. )', lines[i]):
                items.append(re.sub(r'^\s*(- |\d+\. )', '', lines[i])); i += 1
            out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + '</ul>'); continue
        if l.strip(): out.append(f'<p>{inline(l)}</p>')
        i += 1
    return '\n'.join(out)


F = json.load(open('final.json', encoding='utf-8'))


def svg():
    w, h, pl, pb, pt, pr = 720, 280, 44, 30, 12, 12
    xs = lambda e: pl + (w - pl - pr) * e / 1500; ys = lambda v: pt + (h - pt - pb) * (1 - v / 3.6)
    def line(arr, k, cls):
        return '<path class="%s" fill="none" d="%s"/>' % (cls, ' '.join(f"{'M' if j == 0 else 'L'}{xs(p['e']):.1f},{ys(p[k]):.1f}" for j, p in enumerate(arr)))
    g = ''.join(f'<line class="grid" x1="{pl}" x2="{w - pr}" y1="{ys(v):.1f}" y2="{ys(v):.1f}"/><text class="ax" x="{pl - 5}" y="{ys(v) + 4:.1f}" text-anchor="end">{v}</text>' for v in [0, 1, 2, 3])
    g += ''.join(f'<text class="ax" x="{xs(e):.1f}" y="{h - 10}" text-anchor="middle">{e}</text>' for e in [0, 300, 700, 1000, 1500])
    g += ''.join(f'<line class="mark" x1="{xs(d["p50"]):.1f}" x2="{xs(d["p50"]):.1f}" y1="{pt}" y2="{h - pb}"/>' for d in F['reach']['dmg'])
    b, hf = F['curves']['base_fine'], F['curves']['half_fine']
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="累计返还率">{g}{line(b, "cum", "s1")}{line(b, "cur_cum", "s2")}{line(hf, "cum", "s3")}</svg>'
            '<div class="legend"><span class="k1"></span>异族·维持原值<span class="k2"></span>现役黑五 P2<span class="k3"></span>异族·×0.5（真重跑）　竖线 = 7 个伤害档的中位到达点</div>')


CSS = open('../模拟_20261201/build_html.py', encoding='utf-8').read().split('CSS = """')[1].split('"""')[0]
CSS += '.s3{stroke:var(--mute);stroke-width:1.6;stroke-dasharray:2 3}.k3{background:var(--mute)}.note{color:var(--mute);font-size:13px;margin:4px 0}code{font-size:12px;background:var(--line);padding:0 3px;border-radius:3px}pre{background:var(--card);border:1px solid var(--line);padding:10px;overflow-x:auto;font-size:12px}td{white-space:normal;min-width:48px}h3{font-size:16px;margin:22px 0 8px}.ref{text-decoration:underline dotted}'
readme = open('README.md', encoding='utf-8').read()
dec = open('_决策记录_按模块.md', encoding='utf-8').read()
body = md(readme).replace('<h2>1. 体验路径', '<div class="box">' + svg() + '</div><h2>1. 体验路径', 1)
page = (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>异族大富翁数值收口</title><style>{CSS}</style></head><body><main>{body}<hr>{md(dec)}</main></body></html>')
assert '<img' not in page and 'http' not in page.split('<body>')[1]
open('异族大富翁_收口_20261201.html', 'w', encoding='utf-8').write(page)
print('ok', len(page))
