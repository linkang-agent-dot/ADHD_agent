# -*- coding: utf-8 -*-
"""块3 配置：钓鱼专属活动组 178 + 图鉴/排行两个子活动页签（ActvType 87 纯壳 + UIOverride 直达页签）。
行级编辑 + 断言。用法: python -X utf8 cfg_block3_group.py <worktree>
"""
import sys, os, csv, io

WT = sys.argv[1]
T = lambda p: os.path.join(WT, 'gdconfig/tsv', p)


def load(p):
    raw = open(p, 'rb').read()
    nl = b'\r\n' if b'\r\n' in raw[:4096] else b'\n'
    return raw.decode('utf-8'), nl.decode()


def save(p, s):
    open(p, 'w', encoding='utf-8', newline='').write(s)


def spans(s, nl, pred):
    out = []; start = 0
    for line in s.split(nl):
        if pred(line.split('\t', 1)[0]):
            out.append((start, start + len(line)))
        start += len(line) + len(nl)
    return out


def one(s, nl, key):
    h = spans(s, nl, lambda k: k == key)
    assert len(h) == 1, (key, len(h))
    return h[0]


def get_row(s, nl, key):
    a, b = one(s, nl, key); return s[a:b].split('\t')


def set_row(s, nl, key, r):
    a, b = one(s, nl, key); return s[:a] + '\t'.join(r) + s[b:]


def insert_after(s, nl, anchor, r):
    a, b = one(s, nl, anchor); return s[:b] + nl + '\t'.join(r) + s[b:]


def header(p, idx=5):
    rows = list(csv.reader(io.StringIO(open(p, encoding='utf-8').read()), delimiter='\t'))
    return {name: k for k, name in enumerate(rows[idx]) if name}


GROUP = '178'
CHILDREN = ('10072107', '10072108', '10072109')
NEW = [('10072110', '钓鱼图鉴', 'UIFishingGameAtlasTab'), ('10072111', '钓鱼排行', 'UIFishingGameRankTab')]
PLACEHOLDER_ICON = 'DK_FishingGame_Tab_main_20261016'  # 图鉴/排行页签图标待美术，先用主页签图

# ---------- ActvGroup 178（克隆通用组 101 的边框/按钮套件） ----------
p = T('ActvOnline__ActvGroup.tsv'); s, nl = load(p)
assert not spans(s, nl, lambda k: k == GROUP)
r = get_row(s, nl, '101')
r[0] = GROUP; r[1] = ''; r[2] = '钓鱼大师'; r[3] = PLACEHOLDER_ICON; r[4] = '97'
anchor = max((k for k in (l.split('\t', 1)[0] for l in s.split(nl)) if k.isdigit() and int(k) < int(GROUP)), key=int)
s = insert_after(s, nl, anchor, r)
save(p, s)

# ---------- ActvOnline：主活动 + 三个原子活动挂 178；新增图鉴/排行两个子活动 ----------
p = T('ActvOnline__ActvOnline.tsv'); s, nl = load(p); H = header(p)
for aid in ('10072106',) + CHILDREN:
    r = get_row(s, nl, aid)
    assert r[H['GroupId']] in ('', '0'), (aid, r[H['GroupId']])
    r[H['GroupId']] = GROUP
    s = set_row(s, nl, aid, r)
tpl = get_row(s, nl, '10072108')
anchor = '10072109'
for aid, name, ui in NEW:
    assert not spans(s, nl, lambda k: k == aid)
    r = list(tpl)
    r[H['ID']] = aid; r[H['ActvName']] = name; r[H['ContentID']] = '0'; r[H['ActvType']] = '87'
    r[H['ActvIcon']] = PLACEHOLDER_ICON; r[H['ActvImg']] = ''
    r[H['GroupId']] = GROUP
    while len(r) <= H['UIOverride']:
        r.append('')
    r[H['UIOverride']] = ui
    s = insert_after(s, nl, anchor, r); anchor = aid
save(p, s)

# ---------- i18n：组名 = 钓鱼活动名；图鉴/排行页签名复用现有文案 ----------
p = T('i18n/Text__Text.tsv'); s, nl = load(p)


def append_key(s, owner_key, new_key):
    assert new_key not in s, new_key
    h = spans(s, nl, lambda k: owner_key in k.split('|'))
    assert len(h) == 1, (owner_key, len(h))
    a, b = h[0]
    r = s[a:b].split('\t'); r[0] = r[0] + '|' + new_key
    return s[:a] + '\t'.join(r) + s[b:]


s = append_key(s, 'Text_FishingGame_EVENT_actv_fishing_title', 'TXT_ActvGroup_MainEntranceName_' + GROUP)
s = append_key(s, 'Text_FishingGame_EVENT_actv_fishing_guide', 'TXT_ActvOnline_ActvName_10072110')
s = append_key(s, 'Text_RankNoReward_Title', 'TXT_ActvOnline_ActvName_10072111')
save(p, s)
print('block3 config done')
