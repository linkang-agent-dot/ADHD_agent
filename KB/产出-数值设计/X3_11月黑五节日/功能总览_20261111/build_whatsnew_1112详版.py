"""11-12 版构建：照马戏节「_马戏节_验收_7.29_单文件版.html」的版式（帷幕+跑马灯、HERO 统计格、罗马数字分章、票根卡、灯箱），
内容换黑五 29 个模块，每张卡加材料状态与缺口。单文件自包含：图片 WebP data URI；视频 base64 放惰性 <script>，点开才解码。
真源：catalog.py（功能范围）+ work_breakdown.py（三类工作）+ status_1112.py（状态/缺口/导览映射）+ media_manifest_v2.json（视频）。"""
from pathlib import Path
from datetime import datetime
from PIL import Image
import base64, html, io, json, hashlib
from catalog import MODULES, SLOT
from work_breakdown import TYPES, WORK
from status_1112 import S, SECTIONS, TOUR_T, TOUR_TITLES, TOUR_DATE

ROOT = Path(__file__).resolve().parent
OUT = ROOT / '黑五全部功能_分类与实机汇总.html'
MEDIA = json.loads((ROOT / 'media_manifest_v2.json').read_text(encoding='utf-8'))
TOUR = ROOT / 'media' / 'tour_1111'
VT = {'slot': '老虎机 · 16 页完整功能导览', 'special': '黑五特惠 · 三主题三档', 'coupon': '双倍礼包 · 领券与专区', 'coupon_more': '双倍礼包 · 购买与奖励',
      'coupon_points': '双倍礼包 · 通用积分规则', 'siren': '海妖阶段奖 · 界面与重登', 'siren_claim': '海妖阶段奖 · 真挖格跨档领奖', 'puzzle': '海妖拼图 · 40 铲领奖防重',
      'album_book': '集卡册 · 主流程', 'album_bundle': '黑金皮肤礼包 · 第 5 版', 'door': '黑金门头 · 实机动效', 'oap': '网页累充 · 历史流程演示',
      'tour': '黑五各活动页面 · 实机导览'}
VD = {'slot': '11-11', 'special': '11-09', 'coupon': '11-10', 'coupon_more': '11-10', 'coupon_points': '11-10', 'siren': '11-04', 'siren_claim': '11-04',
      'puzzle': '11-02', 'album_book': '10-30', 'album_bundle': '11-01', 'door': '10-19', 'oap': '10-26', 'tour': TOUR_DATE}
STATE = {'live': ('实机录屏', 'st-live'), 'page': ('实机页面', 'st-page'), 'old': ('仅历史片', 'st-old'), 'none': ('待补材料', 'st-none'), 'nomain': ('主仓无此内容', 'st-nomain')}
e = lambda x: html.escape(str(x), quote=True)
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

ASSETS = {}; PROV = {}
def asset(path):
    p = Path(path); key = hashlib.sha256(str(p).encode()).hexdigest()[:16]
    if key not in ASSETS:
        assert p.is_file(), p
        im = Image.open(p).convert('RGB'); before = im.size; im.thumbnail((1000, 1400))
        b = io.BytesIO(); im.save(b, 'WEBP', quality=82, method=5)
        ASSETS[key] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
        PROV[key] = {'source': str(p), 'original_size': before, 'report_size': im.size}
    return key

mods = {m['id']: m for m in MODULES}
assert set(mods) == set(S) == set(WORK), (set(mods) ^ set(S))
assert sorted(sum((s[4] for s in SECTIONS), [])) == sorted(mods)
dur = lambda s: '%d:%02d' % (int(s) // 60, round(s % 60) % 60)
VIDEOS = {k: {'title': VT[k], 'date': VD[k], 'dur': float(v['probe']['format']['duration'])} for k, v in MEDIA.items()}

CARDS = {}
for mid, m in mods.items():
    st = S[mid]; imgs = []
    for im in m['images']:
        imgs.append({'a': asset(im['path']), 'cap': im['caption'], 'kind': im['kind']})
    for k in st['tour']:
        imgs.append({'a': asset(TOUR / (k + '.png')), 'cap': TOUR_TITLES[k], 'kind': f'{TOUR_DATE} 实机截图'})
    vids = [{'k': k, 't': 0} for k in m['videos']]
    if st['tour']:
        vids.append({'k': 'tour', 't': max(0, TOUR_T[st['tour'][0]] - 4.5), 'label': '导览 · ' + TOUR_TITLES[st['tour'][0]].split('（')[0]})
    poster = imgs[0]['a'] if imgs else (asset(MEDIA[m['videos'][0]]['poster']) if m['videos'] else None)
    CARDS[mid] = {'imgs': imgs, 'vids': vids, 'poster': poster}

n_shots = len({i['a'] for c in CARDS.values() for i in c['imgs'] if '包装' not in i['kind']})
cnt = {k: sum(S[m]['state'] == k for m in S) for k in STATE}
with_material = cnt['live'] + cnt['page']

def card(mid, badge, no):
    m, st, c = mods[mid], S[mid], CARDS[mid]
    label, cls = STATE[st['state']]
    work = WORK[mid]
    kinds = ' · '.join(TYPES[k]['name'] for k in TYPES if k in work)
    did = '；'.join(sum((work[k] for k in ('new', 'art', 'reuse') if k in work), []))
    if c['poster']:
        first = c['vids'][0] if c['vids'] else None
        play = f'<span class="play">▶ {len(c["vids"])} 段视频</span>' if c['vids'] else ''
        mediahtml = (f'<div class="media" data-mod="{mid}" data-i="0"><span class="badge">{e(badge)}</span>'
                     f'<span class="state {cls}">{label}</span>{play}<img data-asset="{c["poster"]}" alt="{e(m["title"])}">'
                     + (f'<span class="count">{len(c["imgs"])} 张图</span>' if len(c['imgs']) > 1 else '') + '</div>')
    else:
        mediahtml = (f'<div class="media empty"><span class="badge">{e(badge)}</span><span class="state {cls}">{label}</span>'
                     f'<div class="ph"><b>{label}</b><small>{e(st["gap"][0] if st["gap"] else "")}</small></div></div>')
    vbtn = ''.join(f'<button class="vbtn" data-video="{v["k"]}" data-t="{v["t"]}">▶ {e(v.get("label") or VIDEOS[v["k"]]["title"])}'
                   f'<i>{VIDEOS[v["k"]]["date"]} · {dur(VIDEOS[v["k"]]["dur"])}</i></button>' for v in c['vids'])
    chips = ''.join(f'<span class="chip">{e(f)}</span>' for f in m['features'][:4])
    gaps = ''.join(f'<li>{e(g)}</li>' for g in st['gap'])
    return f'''<article class="ticket" data-state="{st['state']}"><div class="stub"><span>NO.{no:02}</span></div><div class="body">{mediahtml}
<div class="txt"><h3>{e(m['title'])}</h3><div class="zh">{e(m['ids'])} · {kinds}</div><p>{e(m['summary'])}<br><b>本期：</b>{e(did)}</p>
<div class="chips">{chips}</div>{f'<div class="vids">{vbtn}</div>' if vbtn else ''}
{f'<div class="gap"><b>还缺</b><ul>{gaps}</ul></div>' if gaps else '<div class="gap ok"><b>材料齐</b>本期范围已有实录。</div>'}</div></div></article>'''

no = 0; secs = []
for roman, name, desc, badge, ids in SECTIONS:
    cards = []
    for mid in ids:
        no += 1; cards.append(card(mid, badge, no))
    c = {k: sum(S[i]['state'] == k for i in ids) for k in STATE}
    tally = ' · '.join(f'{STATE[k][0]} {v}' for k, v in c.items() if v)
    secs.append(f'<section id="s{roman}"><div class="sec-head"><div class="sec-no serif">{roman}</div><h2>{name}</h2><div class="rule"></div><span class="tally">{len(ids)} 项 · {tally}</span></div>'
                f'<p class="sec-desc">{desc}</p><div class="grid">{"".join(cards)}</div></section>')

gstate = lambda mid, g: 'nomain' if '主仓当前无此内容' in g or S[mid]['state'] == 'nomain' else S[mid]['state']
GROWS = [(mid, g, gstate(mid, g)) for _, _, _, _, ids in SECTIONS for mid in ids for g in S[mid]['gap']]
rows = ''.join(f'<tr data-state="{gs}"><td>{e(mods[mid]["title"])}</td><td><span class="state inline {STATE[gs][1]}">{STATE[gs][0]}</span></td><td>{e(g)}</td></tr>' for mid, g, gs in GROWS)
gapsec = (f'<section id="sVI"><div class="sec-head"><div class="sec-no serif">VI</div><h2>还缺什么材料</h2><div class="rule"></div><span class="tally">{len(GROWS)} 条</span></div>'
          f'<p class="sec-desc">每条对应上面一张卡。<b>主仓无此内容</b> = 本期新改动不在当前共享主仓，主仓升级后才能补拍；<b>待补材料</b> = 主仓有，但本轮没拍到。</p>'
          f'<div class="filters"><button data-f="all" aria-pressed="true">全部</button>' + ''.join(f'<button data-f="{k}" aria-pressed="false">{v[0]} · {sum(1 for r in GROWS if r[2]==k)}</button>' for k, v in STATE.items()) + '</div>'
          f'<div class="tablewrap"><table class="gaps"><thead><tr><th>功能</th><th>材料状态</th><th>缺口</th></tr></thead><tbody>{rows}</tbody></table></div></section>')

CSS = (ROOT / 'whatsnew.css').read_text(encoding='utf-8')
JS = (ROOT / 'whatsnew.js').read_text(encoding='utf-8')
nav = ''.join(f'<a href="#s{r}">{r} · {n}</a>' for r, n, *_ in SECTIONS) + '<a href="#sVI">VI · 还缺什么</a>'
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 黑五 · 功能与实机总览</title><style>{CSS}</style></head><body>
<div class="curtain"></div><div class="bulbs" style="margin-top:18px"></div>
<header class="hero"><div class="kicker">X3 · 2026 · 黑五 · 11.12 功能盘点</div><h1 class="title serif">黑色星期五</h1><div class="whatsnew serif">WHAT'S NEW</div>
<p class="sub">本页 = 黑五本期<b>全部 29 个功能</b>：每项做了什么、做到哪、有没有实机图 / 片、还缺什么（实机均截自本地服）</p>
<div class="stats"><div class="stat"><b>29</b><span>功能模块</span></div><div class="stat"><b>{n_shots}</b><span>实机截图</span></div><div class="stat"><b>{len(MEDIA)}</b><span>录屏片段</span></div>
<div class="stat"><b>{with_material}</b><span>有实机材料</span></div><div class="stat warn"><b>{cnt["none"] + cnt["old"]}</b><span>待补 / 仅旧片</span></div><div class="stat nomain"><b>{len({r[0] for r in GROWS if r[2]=="nomain"})}</b><span>主仓无此内容</span></div></div>
<p class="legend">{''.join(f'<span class="state inline {v[1]}">{v[0]}</span>' for v in STATE.values())}</p></header>
<nav class="toc">{nav}</nav><main>{''.join(secs)}{gapsec}</main>
<footer><p><b>素材来源</b>　{TOUR_DATE} 晚本地服 3080 实机导览（测试号 32448，从活动入口逐页打开，原片 <code>media\\tour_1111\\</code>）；老虎机 11-11 Codex 验收；其余为各功能已归档实录，日期标在每段视频上。共享主仓当时是 11-11 老虎机叠加态，不是最新 dev_festival。</p>
<p><b>本页范围</b>　24 个核心模块 + 5 个协作配套；排除钓鱼与互动语音皮肤（尚未开发完成），已取消的扭蛋机、第三周福箱二期不计。打开页面 ≠ 购买 / 发奖 / 结算已验，各卡「还缺」逐条写明。</p>
<p><b>版本锚</b>　2026-11-12 生成（build_whatsnew.py）。<span style="opacity:.6">／ 点图看全部截图（← → 翻页），点 ▶ 播放；视频点开才解码。</span></p></footer>
<div id="lb"><div class="lbbar"><span class="cap"></span><button class="x" aria-label="关闭">×</button></div><button class="nav prev" aria-label="上一张">‹</button><img alt=""><video controls playsinline></video><button class="nav next" aria-label="下一张">›</button></div>
<script id="asset-data" type="application/json">{js(ASSETS)}</script><script id="card-data" type="application/json">{js({k: {'imgs': v['imgs'], 'title': mods[k]['title']} for k, v in CARDS.items()})}</script><script id="video-data" type="application/json">{js(VIDEOS)}</script>
'''
with OUT.open('w', encoding='utf-8') as f:
    f.write(page)
    for k, v in MEDIA.items():
        f.write(f'<script type="application/octet-stream" id="media-{k}">'); f.write(base64.b64encode(Path(v['video']).read_bytes()).decode()); f.write('</script>\n')
    f.write('<script>' + JS + '</script></body></html>')
man = {'updated_at': datetime.now().astimezone().isoformat(), 'html': str(OUT), 'size': OUT.stat().st_size, 'modules': 29, 'state_counts': cnt,
       'screenshots': n_shots, 'videos': len(MEDIA), 'status': S, 'sections': SECTIONS, 'media': MEDIA, 'images': PROV}
(ROOT / '功能与材料清单_v2.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: man[k] for k in ('size', 'state_counts', 'screenshots', 'videos')}, ensure_ascii=False))
