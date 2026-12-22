import subprocess, json, re, os, sys, csv, io
REPO = 'C:/x3-project'
REF = 'origin/dev_festival'
OUT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(OUT, 'demo', 'img'); os.makedirs(IMG, exist_ok=True)

def git(*a, binary=False):
    r = subprocess.run(['git', '-C', REPO, *a], capture_output=True)
    return r.stdout if binary else r.stdout.decode('utf-8', 'replace')

def tsv(name):
    rows = []
    for line in git('show', f'{REF}:gdconfig/tsv/{name}.tsv').split('\n')[6:]:
        if line.strip(): rows.append(line.split('\t'))
    return rows

# ---- DK map
dk = {}
for f in git('ls-tree', '--name-only', f'{REF}', 'client/Assets/Res/Config/DisplayKey/').split():
    if not f.endswith('.asset'): continue
    txt = git('show', f'{REF}:{f}')
    for m in re.finditer(r'- key: (\S+)\s+objPath: (.+)', txt):
        dk[m.group(1)] = m.group(2).strip()

def fetch(dkkey, tag, maxw=420):
    p = dk.get(dkkey)
    if not p: return None, 'DK未注册'
    full = f'client/{p}'
    data = git('show', f'{REF}:{full}', binary=True)
    if not data: return None, f'文件缺失 {p}'
    if data.startswith(b'version https://git-lfs'):
        r = subprocess.run(['git', '-C', REPO, 'lfs', 'smudge'], input=data, capture_output=True)
        data = r.stdout
        if not data or data.startswith(b'version https://git-lfs'): return None, 'LFS未拉取'
    ext = os.path.splitext(p)[1].lower()
    if ext not in ('.png', '.jpg', '.jpeg'): return None, f'非图片({ext})'
    raw = os.path.join(IMG, f'_raw_{tag}{ext}'); open(raw, 'wb').write(data)
    out = os.path.join(IMG, f'{tag}.webp')
    try:
        from PIL import Image
        im = Image.open(raw); im.thumbnail((maxw, maxw * 2))
        im.save(out, 'WEBP', quality=82); os.remove(raw)
        return f'img/{tag}.webp', 'ok'
    except Exception as e:
        return None, f'图片读取失败 {e}'

# ---- references: item id -> where used
_oc = {}
def owners(g):
    if g in _oc: return _oc[g]
    o = []
    for line in git('grep', '-n', '-w', g, REF, '--', 'gdconfig/tsv').splitlines():
        try: _, path, ln, body = line.split(':', 3)
        except ValueError: continue
        fn = os.path.basename(path).replace('.tsv', '')
        if fn == 'Reward__Reward' or fn.startswith('Text'): continue
        c = body.split('	')
        o.append({'table': fn, 'id': c[0], 'text': ' | '.join(x for x in c[1:8] if x and not x.startswith('{'))[:140]})
    _oc[g] = o[:5]; return _oc[g]

def refs(item):
    res = []
    out = git('grep', '-n', '-w', str(item), REF, '--', 'gdconfig/tsv')
    for line in out.splitlines():
        try:
            _, path, ln, body = line.split(':', 3)
        except ValueError: continue
        fn = os.path.basename(path).replace('.tsv', '')
        if fn in ('Item__Item', 'Hero__HeroSkin', 'Hero__HeroSkinChroma') or fn.startswith('Text'): continue
        cols = body.split('\t')
        if fn == 'Reward__Reward' and (len(cols) < 4 or cols[3] != str(item)): continue
        if cols[0] == str(item) and fn != 'Mecha__MechaSkin': continue
        e = {'table': fn, 'id': cols[0], 'name': ' '.join(c for c in cols[1:3] if c)[:80]}
        if fn == 'Reward__Reward' and len(cols) > 1:
            e['group'] = cols[1]; e['owners'] = owners(cols[1])
        res.append(e)
    return res

hs = tsv('Hero__HeroSkin')
chroma = {r[0]: r for r in tsv('Hero__HeroSkinChroma') if r and r[0].isdigit()}
XMAS = [r for r in hs if r[0].isdigit() and ('圣诞' in r[1]) ]
heroes = []
for r in XMAS:
    sid = r[0]; r += [''] * 40
    h = dict(id=sid, note=r[1], name=r[2], hero=r[3], hide=r[4], quality=r[18], item=r[11],
             base=r[22], frag=r[23], video=r[20], showreq=r[21][:200],
             dk_ch=r[5], dk_f=r[6], dk_card=r[9])
    h['chroma'] = chroma.get(sid, [None]*8)[1] if sid in chroma else None
    if sid in chroma:
        c = chroma[sid] + ['']*8
        h['chroma_sort'], h['c1'], h['c2'], h['tvideo'] = c[2], c[4], c[5], c[6]
    h['img_card'], h['img_card_st'] = fetch(h['dk_card'], f'h{sid}_card', 360)
    h['img_ch'], h['img_ch_st'] = fetch(h['dk_ch'], f'h{sid}_ch', 300)
    h['img_f'], h['img_f_st'] = fetch(h['dk_f'], f'h{sid}_f', 520)
    h['video_reg'] = 'ok' if h['video'] in dk else ('空' if not h['video'] else 'DK未注册')
    items = [i for i in [h['item'], h['frag']] if i]
    h['refs'] = []
    for i in items:
        for ii in i.split('|'):
            if ii: h['refs'] += [dict(x, item=ii) for x in refs(ii)]
    heroes.append(h)
    print(sid, h['name'], h['img_ch_st'], h['img_f_st'], len(h['refs']), file=sys.stderr)

# ---- other cosmetics
others = []
def add(kind, sid, name, icon_dk, items, extra=''):
    o = dict(kind=kind, id=sid, name=name, icon=icon_dk, extra=extra, items=items)
    o['img'], o['img_st'] = fetch(icon_dk, f'o{abs(hash(kind))%1000}_{sid}', 260)
    o['refs'] = []
    for i in items:
        for ii in i.split('|'):
            if ii and ',' not in ii: o['refs'] += [dict(x, item=ii) for x in refs(ii)]
    others.append(o); print(kind, sid, name, o['img_st'], len(o['refs']), file=sys.stderr)

items = tsv('Item__Item')
def items_for(type_col_val, target):
    return [r[0] for r in items if len(r) > 8 and r[8].split('|')[0] == str(target) and r[7] == type_col_val]

for r in tsv('Skin__Skin'):
    if len(r) > 8 and any(k in ''.join(r[:8]) for k in ('圣诞', 'Christmas', 'Xmas', 'christmas', 'xmas')):
        kind = '航迹' if r[2] == '2' else '岛屿皮肤'
        add(kind, r[0], r[1], r[8], items_for('14', r[0]), r[5])
for r in tsv('Skin__Skin'):
    if r[0] == '13871006': add('主城特效', r[0], r[1], r[8], ['9000104'], r[5])
for r in tsv('Ship__ShipSkin'):
    if r[0] in ('48', '49', '50'): add('船只皮肤', r[0], r[1], r[2], items_for('9', r[0]))
for r in tsv('Mecha__MechaSkin'):
    if '圣' in r[1]: add('海妖皮肤', r[0], r[1], r[11] if len(r) > 11 else '', [r[6]])
for r in tsv('Personalize__PersonalizeAvatarFrameCfg'):
    if len(r) > 5 and ('圣诞' in r[5]):
        add('头像框', r[0], r[9] if len(r) > 9 else '', r[4], items_for('4', r[0]), r[5])

packs = {}
for pid, dkc in (('2081008', 'DK_img_skin_pack_frost_xmaspine_cover'), ('2081012', 'DK_img_skin_pack_elysia_icesilver_cover')):
    packs[pid] = fetch(dkc, f'pack{pid}', 480)
json.dump(dict(packs=packs, heroes=heroes, others=others, ref=REF, head=git('log', '-1', '--format=%h %cd', '--date=format:%m-%d %H:%M', REF).strip()),
          open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
