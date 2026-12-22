# df11 并 df 前撞号改号（10-28 用户：改我们 df11 这侧，不动 zoe 海誓之约）。cwd = worktree 根，按「表+行+字段名」只改目标格子。
import re, sys
T = 'gdconfig/tsv/'
ITEM = {'82038': '82044', '82039': '82045', '82040': '82046', '82041': '82047', '82042': '82048'}
AO = {'103910': '103912'}; OBT = {'100592': '100597'}; EMB = {'14': '16'}; KVK = {'117': '119'}
RWD = {'41990054': '41990454', '41990055': '41990455', '41990056': '41990456'}
log = []
def load(p):
    b = open(T + p, 'rb').read(); L = b.split(b'\n')
    hi = next(i for i, l in enumerate(L[:300]) if l.split(b'\t')[0] == b'ID'); return L, L[hi].rstrip(b'\r').split(b'\t')
def save(p, L): open(T + p, 'wb').write(b'\n'.join(L))
def each(p, fn):
    L, h = load(p); n = 0
    for i, l in enumerate(L):
        cr = l.endswith(b'\r'); f = l.rstrip(b'\r').split(b'\t')
        g = fn([x.decode('utf-8', 'surrogateescape') for x in f], [x.decode() for x in h])
        if g is not None:
            L[i] = b'\t'.join(x.encode('utf-8', 'surrogateescape') for x in g) + (b'\r' if cr else b''); n += 1
    save(p, L); return n
def col0(mp):
    def fn(f, h):
        if f[0] in mp: log.append((f[0], mp[f[0]])); f[0] = mp[f[0]]; return f
    return fn
def tok(cell, mp): return '|'.join(mp.get(x, x) for x in cell.split('|'))
r = {}
r['Item 主键'] = each('Item__Item.tsv', col0(ITEM))
def item1242(f, h):
    if f[0] == '1242':
        for k, v in enumerate(f):
            if '100592' in v.split('|'): f[k] = tok(v, OBT); return f
r['Item 1242 获取途径'] = each('Item__Item.tsv', item1242)
def rwd(f, h):
    ch = False
    if f[0] in RWD: f[0] = RWD[f[0]]; ch = True
    if len(f) > 3 and f[2] == '1' and f[3] in ITEM: f[3] = ITEM[f[3]]; ch = True
    return f if ch else None
r['Reward 行号+道具引用'] = each('Reward__Reward.tsv', rwd)
def hs(f, h):
    if f[0] == '104404':
        c = h.index('AdvanceCost'); f[c] = tok(f[c], ITEM); return f
r['HeroSkin 104404 进阶消耗'] = each('Hero__HeroSkin.tsv', hs)
r['ActvOnline 主键'] = each('ActvOnline__ActvOnline.tsv', col0(AO))
def emb(f, h):
    ch = False
    if f[0] in EMB: f[0] = EMB[f[0]]; ch = True
    c = h.index('ChildActvID') if 'ChildActvID' in h else None
    if c is not None and len(f) > c and f[c] in AO: f[c] = AO[f[c]]; ch = True
    return f if ch else None
r['EmbeddedTask 主键+子活动'] = each('ActvOnline__ActvEmbeddedTask.tsv', emb)
def gs(f, h):
    if any(x in AO for x in f[1:]): return [AO.get(x, x) if k else x for k, x in enumerate(f)]
r['GroupSchedule 子活动'] = each('ActvOnline__ActvGroupSchedule.tsv', gs)
r['ItemObtain 主键'] = each('ItemObtain__ItemObtain.tsv', col0(OBT))
r['KvkTask 主键'] = each('ActvKVKTask__ActvKvkTask.tsv', col0(KVK))
KEYS = {}
for o, n in ITEM.items():
    for pre in ('TXT_Item_Name_', 'TXT_Item_Desc_', 'TXT_Item_Subtitle_', 'TXT_Item_ObtainTips_'): KEYS[pre + o] = pre + n
for o, n in AO.items():
    for pre in ('TXT_ActvOnline_ActvName_', 'TXT_ActvOnline_ActvDesc_'): KEYS[pre + o] = pre + n
for o, n in OBT.items():
    for pre in ('TXT_ItemObtain_ObtainName_', 'TXT_ItemObtain_ObtainDesc_'): KEYS[pre + o] = pre + n
def txt(f, h):
    parts = f[0].split('|')
    if any(p in KEYS for p in parts): f[0] = '|'.join(KEYS.get(p, p) for p in parts); return f
r['Text key 改名'] = each('i18n/Text__Text.tsv', txt)
for k, v in r.items(): print(f'{k}: {v} 行')
