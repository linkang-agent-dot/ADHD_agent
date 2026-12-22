"""Slot machine 3791: daily chain (lucky-box 719 shape) + anchor packs. Edits tsv in the given worktree.
Line endings are mixed per line (LF / CRLF); every line keeps its own ending."""
import io, sys, os

WT = sys.argv[1]
T = os.path.join(WT, 'gdconfig', 'tsv')
NOTE = '老虎机v2：每日连锁照福箱719+锚点照130109（11-17用户定）'
CR = '\r'


def read(name):
    with io.open(os.path.join(T, name), encoding='utf-8', newline='') as f:
        return f.read().split('\n')


def write(name, lines):
    with io.open(os.path.join(T, name), 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(lines))


def cells(line):
    return line[:-1].split('\t') if line.endswith(CR) else line.split('\t')


def join(c, like):
    return '\t'.join(c) + (CR if like.endswith(CR) else '')


def header(lines, must):
    for l in lines[:300]:
        c = cells(l)
        if c[0] == 'ID' and must in c:
            h = {}
            for j, k in enumerate(c):
                if k:
                    assert k not in h, ('dup header', k)
                    h[k] = j
            return h
    raise SystemExit('no header ' + must)


def find(lines, key, col=0):
    hits = [i for i, l in enumerate(lines) if len(cells(l)) > col and cells(l)[col] == key]
    assert len(hits) == 1, (key, hits)
    return hits[0]


def edit(lines, i, fn):
    c = cells(lines[i]); fn(c); lines[i] = join(c, lines[i])


# ---------------- ChainPack ----------------
L = read('Pack__ChainPack.tsv'); h = header(L, 'PackList')
def f(c):
    assert c[h['PackList']] == '3791100|3791101|3791102|3791103|3791104|3791105|3791106'
    c[h['PackList']] = '3791100|3791101|3791107|3791102|3791108|3791103|3791109|3791104|3791110|3791111|3791112|3791105|3791113'
    c[h['Name']] = '活动豪礼'
    c[h['备注']] = NOTE + '；13档免费/付费交替；美酒3791106已摘'
edit(L, find(L, '3791'), f); write('Pack__ChainPack.tsv', L)

# ---------------- Pack ----------------
L = read('Pack__Pack.tsv'); h = header(L, 'Allowance')
for pid in ['3791100', '3791101', '3791102', '3791103', '3791104', '3791105']:
    def f(c, pid=pid):
        c[h['列1']] = NOTE
        if pid == '3791105':
            assert c[h['BuyCount']] == '2'; c[h['BuyCount']] = '5'
    edit(L, find(L, pid), f)
def f(c):
    c[h['IsOn']] = '0'; c[h['列1']] = NOTE + '；美酒下架(IsOn=0,不删行)'
edit(L, find(L, '3791106'), f)

free_line = L[find(L, '3791100')]; paid_line = L[find(L, '3791105')]; anchor_line = L[find(L, '130109')]
new_rows = []
for pid, rw in [('3791107', '379608'), ('3791108', '379609'), ('3791109', '379610'), ('3791110', '379611'), ('3791112', '379613'), ('3791113', '379614')]:
    c = cells(free_line); c[h['ID']] = pid; c[h['Content']] = rw; c[h['列1']] = NOTE + '；连锁免费档'
    new_rows.append((pid, join(c, free_line)))
c = cells(paid_line); c[h['ID']] = '3791111'; c[h['Content']] = '379612'; c[h['BuyCount']] = '1'
c[h['Name']] = '特惠连锁首购'; c[h['列1']] = NOTE + '；特惠连锁首购(照212150)'
new_rows.append(('3791111', join(c, paid_line)))
anchors = [('3791121', '4.99', '105', '379621', '849', '130109'), ('3791122', '9.99', '107', '379622', '848', '130110'),
           ('3791123', '19.99', '111', '379623', '847', '130111'), ('3791124', '49.99', '116', '379624', '846', '130112'),
           ('3791125', '99.99', '115', '379625', '845', '130113')]
for pid, usd, price, rw, prio, src in anchors:
    s = cells(L[find(L, src)]); c = cells(anchor_line)
    c[h['ID']] = pid; c[h['列1']] = NOTE + '；锚点' + usd; c[h['列5']] = usd; c[h['Price']] = price
    c[h['ContentID']] = '103791'; c[h['Content']] = rw; c[h['Icon']] = 'DK_icon_global_bf_celeste_slotcoin'
    c[h['Name']] = '星璃老虎机币礼包'; c[h['Priority']] = prio; c[h['GuildGift']] = s[h['GuildGift']]
    c[h['Tag']] = ''; c[h['Allowance']] = ''
    assert c[h['PackType']] == '30' and c[h['TimeCycleID']] == '6001' and c[h['BuyCount']] == '0', pid
    new_rows.append((pid, join(c, anchor_line)))
new_rows.sort(key=lambda x: int(x[0]))
at = find(L, '3791106') + 1
L[at:at] = [r for _, r in new_rows]
write('Pack__Pack.tsv', L)

# ---------------- Reward ----------------
L = read('Reward__Reward.tsv'); h = header(L, 'RewardID')
grp = lambda l: cells(l)[1] if len(cells(l)) > 1 else None
i0 = [i for i, l in enumerate(L) if grp(l) == '379601']; assert len(i0) == 1
def f(c):
    assert c[h['ItemID']] == '3791001' and c[h['MinNum']] == '1'; c[h['MinNum']] = '5'
edit(L, i0[0], f)
tpl = L[i0[0]]
groups = [('379608', [('3791001', 6)]), ('379609', [('3791001', 13)]), ('379610', [('3791001', 25)]), ('379611', [('3791001', 63)]),
          ('379612', [('3791001', 500), ('1002', 50000), ('2022', 500), ('3791002', 300), ('52003', 5)]),
          ('379613', [('3791001', 94)]), ('379614', [('3791001', 125)])]
for g, base in [('379621', 25), ('379622', 50), ('379623', 100), ('379624', 250), ('379625', 500)]:
    groups.append((g, [('3791001', base), ('1002', base * 100), ('2022', base)]))
rid = 98503901; out = []
for g, items in groups:
    for k, (item, n) in enumerate(items, 1):
        c = cells(tpl); c[h['ID']] = str(rid); c[h['RewardID']] = g; c[h['ItemID']] = item
        c[h['MinNum']] = str(n); c[h['DisplayOrder']] = str(k); out.append(join(c, tpl)); rid += 1
assert rid - 1 == 98503926, rid
last = max(i for i, l in enumerate(L) if grp(l) == '379607')
L[last + 1:last + 1] = out
write('Reward__Reward.tsv', L)

# ---------------- ItemObtain ----------------
L = read('ItemObtain__ItemObtain.tsv'); h = header(L, 'ObtainType')
src = L[find(L, '100594')]; c = cells(src)
c[h['ID']] = '100602'; c[h['备注']] = '星璃老虎机币锚点快捷购买(老虎机v2,照100594)'; c[h['Sort']] = '785'
c[h['Value']] = '3791121|3791122|3791123|3791124|3791125'
c[h['ObtainIcon']] = 'DK_icon_global_bf_celeste_slotcoin'; c[h['ObtainName']] = '星璃老虎机币'
L.insert(find(L, '100601') + 1, join(c, src)); write('ItemObtain__ItemObtain.tsv', L)

# ---------------- Item ----------------
L = read('Item__Item.tsv'); h = header(L, 'ObtainID')
def f(c):
    assert c[h['ObtainID']] == '965207|965209|965210'; c[h['ObtainID']] = '100602|965207|965209|965210'
edit(L, find(L, '3791001'), f); write('Item__Item.tsv', L)

# ---------------- i18n ----------------
L = read('i18n/Text__Text.tsv')
row = lambda key: L[find(L, key)]
src_free, src_pack, src_sp, src_719, src_item = (row('TXT_Pack_Name_3791100'), row('TXT_Pack_Name_3791101'),
                                                 row('TXT_Pack_Name_212150'), row('TXT_ChainPack_Name_719'), row('TXT_Item_Name_3791001'))
width = len(cells(src_free))
def mk(key, src):
    c = [key, 'AI', ''] + cells(src)[3:]; c += [''] * (width - len(c)); return join(c[:width], src_free)
add = [mk('TXT_Pack_Name_' + p, src_free) for p in ['3791107', '3791108', '3791109', '3791110', '3791112', '3791113']]
add.append(mk('TXT_Pack_Name_3791111', src_sp))
add += [mk('TXT_Pack_Name_' + p, src_pack) for p in ['3791121', '3791122', '3791123', '3791124', '3791125']]
add.append(mk('TXT_ItemObtain_ObtainName_100602', src_item))
i = find(L, 'TXT_ChainPack_Name_3791')
def f(c):
    s = cells(src_719); c[3:] = s[3:len(c)]
edit(L, i, f)
L[i + 1:i + 1] = add
write('i18n/Text__Text.tsv', L)
print('ok')
