"""11-12 版构建：照马戏节「_马戏节_验收_7.29_单文件版.html」的版式（帷幕+跑马灯、HERO 统计格、罗马数字分章、票根卡、灯箱），
内容换黑五 29 个模块，每张卡加材料状态与缺口。单文件自包含：图片 WebP data URI；视频 base64 放惰性 <script>，点开才解码。
真源：catalog.py（功能范围）+ work_breakdown.py（三类工作）+ status_1112.py（状态/缺口/导览映射）+ media_manifest_v2.json（视频）。"""
from pathlib import Path
from datetime import datetime
from PIL import Image
import base64, html, io, json, hashlib, shutil
from catalog import MODULES, SLOT
from work_breakdown import TYPES, WORK
from status_1112 import S, SECTIONS, TOUR_T, TOUR_TITLES, TOUR_DATE

ROOT = Path(__file__).resolve().parent
OUT = ROOT / '黑五全部功能_分类与实机汇总.html'
MEDIA = {k: v for k, v in json.loads((ROOT / 'media_manifest_v2.json').read_text(encoding='utf-8')).items()
         if k not in {'coupon', 'coupon_more', 'coupon_points'}}  # 用户最终口径：双倍券只用截图说明
TOUR = ROOT / 'media' / 'tour_1111'
SHOTS = ROOT / 'media' / 'shots_1112'
INBOX = Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\B补图_20261112\shots')
VT = {'slot': '老虎机 · 16 页完整功能导览', 'special': '黑五特惠 · 三主题三档', 'coupon': '双倍礼包 · 领券与专区', 'coupon_more': '双倍礼包 · 购买与奖励',
      'coupon_points': '双倍礼包 · 通用积分规则', 'siren': '海妖阶段奖 · 界面与重登', 'siren_claim': '海妖阶段奖 · 真挖格跨档领奖', 'puzzle': '海妖拼图 · 40 铲领奖防重',
      'album_book': '集卡册 · 主流程', 'album_bundle': '黑金皮肤礼包 · 第 5 版', 'door': '黑金门头 · 实机动效', 'oap': '网页累充 · 历史流程演示',
      'tour': '黑五各活动页面 · 实机导览', 'flashsale': '限时抢购 · 买到 2/5/10 份逐档领奖'}
VD = {'slot': '11-11', 'special': '11-09', 'coupon': '11-10', 'coupon_more': '11-10', 'coupon_points': '11-10', 'siren': '11-04', 'siren_claim': '11-04',
      'puzzle': '11-02', 'album_book': '10-30', 'album_bundle': '11-01', 'door': '10-19', 'oap': '10-26', 'tour': TOUR_DATE, 'flashsale': '11-12'}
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
# 用户 11-12「协作配套全部隐藏，不用说明」：第 V 章不渲染（数据仍在 status_1112，恢复=删这行过滤）
SECTIONS = [s for s in SECTIONS if s[0] != 'V']
SHOWN = [mid for s in SECTIONS for mid in s[4]]
NO_CLIP = {'boxdaily', 'sirendaily'}  # 嵌在宿主页里，导览里这两段画面其实是福箱主界面
dur = lambda s: '%d:%02d' % (int(s) // 60, round(s % 60) % 60)
VT['album_jump'] = '集卡册 · 退出后再点黑五狂欢（!5416）'; VD['album_jump'] = '11-12'
for k in MEDIA:
    if k.startswith('tour_'):
        VT[k] = '实机导览 · ' + TOUR_TITLES[k[5:]].split('（')[0]; VD[k] = TOUR_DATE
VIDEOS = {k: {'title': VT[k], 'date': VD[k], 'dur': float(v['probe']['format']['duration']),
              'w': v['probe']['streams'][0]['width'], 'h': v['probe']['streams'][0]['height']} for k, v in MEDIA.items()}

CARDS = {}
for mid, m in mods.items():
    st = S[mid]; imgs = []
    for im in m['images']:
        imgs.append({'a': asset(im['path']), 'cap': im['caption'], 'kind': im['kind']})
    missing = 0
    for fn, cap in reversed(st.get('shots', [])):  # 11-12 补拍（media/shots_1112）；Codex 交的图先到 INBOX，构建时收进来
        if not (SHOTS / fn).is_file() and (INBOX / fn).is_file():
            shutil.copy2(INBOX / fn, SHOTS / fn)
        if not (SHOTS / fn).is_file():
            missing += 1; continue
        imgs.insert(0, {'a': asset(SHOTS / fn), 'cap': cap, 'kind': '11-12 实机截图'})
    for k in st['tour']:
        imgs.append({'a': asset(TOUR / (k + '.png')), 'cap': TOUR_TITLES[k], 'kind': f'{TOUR_DATE} 实机截图'})
    keys = st.get('vids', []) + m['videos'] + st.get('vids_after', []) + ['tour_' + k for k in st['tour'] if k not in NO_CLIP]
    vids = [{'k': k, 'poster': asset(MEDIA[k]['poster'])} for k in keys if k in MEDIA]
    poster = imgs[0]['a'] if imgs else None
    CARDS[mid] = {'imgs': imgs, 'vids': vids, 'poster': poster, 'missing': missing}

n_shots = len({i['a'] for c in CARDS.values() for i in c['imgs'] if '包装' not in i['kind']})
cnt = {k: sum(S[m]['state'] == k for m in S) for k in STATE}
with_material = cnt['live'] + cnt['page']

def card(mid, badge, no):
    m, st, c = mods[mid], S[mid], CARDS[mid]
    label, cls = STATE[st['state']]
    work = WORK[mid]
    kinds = ' · '.join(TYPES[k]['name'] for k in TYPES if k in work)
    did = '；'.join(sum((work[k] for k in ('new', 'art', 'reuse') if k in work), []))
    if c['vids']:  # 卡内视频：滚进屏幕自动静音循环播放，滚出暂停并释放（whatsnew.js）
        v0 = c['vids'][0]; V = VIDEOS[v0['k']]
        mediahtml = (f'<div class="vbox" style="aspect-ratio:{V["w"]}/{V["h"]}"><span class="badge">{e(badge)}</span>'
                     f'<video muted playsinline loop controls preload="none" data-key="{v0["k"]}" data-poster="{v0["poster"]}"></video></div>')
    elif c['imgs']:  # 没视频：实机图，多张可左右切
        sz = PROV[c['imgs'][0]['a']]['report_size']
        nav = (f'<button class="cnav prev" aria-label="上一张">‹</button><button class="cnav next" aria-label="下一张">›</button>'
               f'<span class="count">1 / {len(c["imgs"])}</span>') if len(c['imgs']) > 1 else ''
        mediahtml = (f'<div class="cbox" data-mod="{mid}" data-i="0" style="aspect-ratio:{sz[0]}/{sz[1]}"><span class="badge">{e(badge)}</span>'
                     f'<img data-asset="{c["imgs"][0]["a"]}" alt="{e(m["title"])}">{nav}<span class="cap1">{e(c["imgs"][0]["cap"])}</span></div>')
    else:
        mediahtml = f'<div class="cbox empty"><span class="badge">{e(badge)}</span><div class="ph"><b>{e(st.get("pending") or "暂无实机图")}</b></div></div>'
    sw = ''
    if len(c['vids']) > 1 or (c['vids'] and c['imgs']):
        sw = ''.join(f'<button class="vsw" data-key="{v["k"]}" data-poster="{v["poster"]}" aria-pressed="{str(i == 0).lower()}">▶ {e(VIDEOS[v["k"]]["title"])}'
                     f'<i>{VIDEOS[v["k"]]["date"]} · {dur(VIDEOS[v["k"]]["dur"])}</i></button>' for i, v in enumerate(c['vids']))
        if c['imgs']:
            sw += f'<button class="vimg" data-mod="{mid}">▣ 实机截图 {len(c["imgs"])} 张</button>'
    note = f'<p class="note">{e(st["note"])}</p>' if st.get('note') and c['missing'] else ''
    if st.get('status'): note += f'<p class="note">{e(st["status"])}</p>'  # 11-12 起：当天定下的在途变化，常显
    wide = ' wide' if c['vids'] and VIDEOS[c['vids'][0]['k']]['w'] > VIDEOS[c['vids'][0]['k']]['h'] else ''
    return f'''<article class="ticket{wide}" data-mod="{mid}" data-state="{st['state']}"><div class="stub"><span>NO.{no:02}</span></div><div class="body">{mediahtml}
<div class="txt"><h3>{e(m['title'])}</h3><p><b>功能：</b>{e(m['summary'])}</p><p><b>内容：</b>{e('、'.join(m['features'][:4]))}</p>{note}
{f'<div class="vids">{sw}</div>' if sw else ''}</div></div></article>'''

no = 0; secs = []
for roman, name, desc, badge, ids in SECTIONS:
    cards = []
    for mid in ids:
        no += 1; cards.append(card(mid, badge, no))
    c = {k: sum(S[i]['state'] == k for i in ids) for k in STATE}
    tally = ' · '.join(f'{STATE[k][0]} {v}' for k, v in c.items() if v)
    secs.append(f'<section id="s{roman}"><div class="sec-head"><div class="sec-no serif">{roman}</div><h2>{name}</h2><div class="rule"></div><span class="tally">{len(ids)} 项</span></div>'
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
nav = ''.join(f'<a href="#s{r}">{r} · {n}</a>' for r, n, *_ in SECTIONS)
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 黑五 · 功能与实机总览</title><style>{CSS}</style></head><body>
<div class="curtain"></div><div class="bulbs" style="margin-top:18px"></div>
<header class="hero"><div class="kicker">X3 · 2026 · 黑五 · 11.12 功能盘点</div><h1 class="title serif">黑色星期五</h1><div class="whatsnew serif">WHAT'S NEW</div>
<p class="sub">黑五本期<b>全部 {len(SHOWN)} 个功能</b>：每项是什么功能、有什么内容；卡片滚到眼前自动播放实机录屏，没有录屏的放实机截图</p>
<div class="stats"><div class="stat"><b>{len(SHOWN)}</b><span>功能</span></div>{''.join(f'<div class="stat"><b>{len(sec[4])}</b><span>{sec[1]}</span></div>' for sec in SECTIONS)}</div></header>
<nav class="toc">{nav}</nav><main>{''.join(secs)}</main>
<footer><p><b>素材来源</b>　本地服 3080、测试号 32448 实机：11-11 晚各活动页面导览（按页切成小片）、11-12 补拍截图（私密累充 / 预购 / 集卡册为临时叠加最新 dev_festival 配置后实拍，拍完已还原）；老虎机 11-11 验收片；其余为各功能已归档实录，日期标在每段视频上。</p>
<p><b>本页范围</b>　{len(SHOWN)} 个功能；排除钓鱼与互动语音皮肤（尚未开发完成），已取消的扭蛋机、第三周福箱二期不计。</p>
<p><b>版本锚</b>　2026-11-12 生成（build_whatsnew.py）。<span style="opacity:.6">／ 视频滚到眼前才解码播放、滚走即释放；点画面放大全屏，截图点开可 ← → 翻页。</span></p></footer>
<div id="lb"><div class="lbbar"><span class="cap"></span><button class="x" aria-label="关闭">×</button></div><button class="nav prev" aria-label="上一张">‹</button><img alt=""><button class="nav next" aria-label="下一张">›</button></div>
<script id="asset-data" type="application/json">{js(ASSETS)}</script><script id="card-data" type="application/json">{js({k: {'imgs': v['imgs'], 'title': mods[k]['title']} for k, v in CARDS.items() if k in SHOWN})}</script><script id="video-data" type="application/json">{js(VIDEOS)}</script>
'''
with OUT.open('w', encoding='utf-8') as f:
    f.write(page)
    USED = {v['k'] for mid in SHOWN for v in CARDS[mid]['vids']}
    for k, v in MEDIA.items():
        if k not in USED: continue
        f.write(f'<script type="application/octet-stream" id="media-{k}">'); f.write(base64.b64encode(Path(v['video']).read_bytes()).decode()); f.write('</script>\n')
    f.write('<script>' + JS + '</script></body></html>')
man = {'updated_at': datetime.now().astimezone().isoformat(), 'html': str(OUT), 'size': OUT.stat().st_size, 'modules': len(SHOWN), 'state_counts': cnt,
       'screenshots': n_shots, 'videos': len(USED), 'status': S, 'sections': SECTIONS, 'media': MEDIA, 'images': PROV}
(ROOT / '功能与材料清单_v2.json').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: man[k] for k in ('size', 'state_counts', 'screenshots', 'videos')}, ensure_ascii=False))
