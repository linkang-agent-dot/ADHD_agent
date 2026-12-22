# -*- coding: utf-8 -*-
"""黑五券与团购配置补丁（leader 11-18 拍板）：
1) 双倍券 103740 / 103741 补 ItemRecycle=3740000,2100（口径同 103745 的 1278/1279：1 张返 1 钻 R2100）；
2) 团购 150501 计分白名单（ActvServerRechargeBargainScore，GroupId 1）补齐到跟黑五累充 100652 白名单一致：
   差集 = 100652.RechargePointPackWhitelist − Score(GroupId 1).PackId − 零价包；积分 = 美元向上取整 × 250（跟现有行同口径），
   AllowCash / AllowWebGift / AllowGoldBrick = 1；行号接在表内最大 ID 之后。
宽表按表头英文字段名定位列；每行保留自己的行尾。
python bf_coupon_groupbuy_patch_20261118.py <worktree> [--dry]
"""
import io, math, os, sys

WT = sys.argv[1]
DRY = '--dry' in sys.argv
T = os.path.join(WT, 'gdconfig', 'tsv')
CR = '\r'


def load(f):
    p = os.path.join(T, f)
    return p, io.open(p, encoding='utf-8', newline='').read().split('\n')


def save(p, L):
    if not DRY:
        io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(L))


def cells(l):
    return (l[:-1] if l.endswith(CR) else l).split('\t')


def header(L, must):
    for l in L[:800]:
        c = cells(l)
        if c and c[0] == 'ID' and must in c:
            return {k: i for i, k in enumerate(c) if k}
    raise SystemExit('header not found ' + must)


def rows(L, h):
    start = False
    for i, l in enumerate(L):
        c = cells(l)
        if not start:
            if c and c[0] == 'ID' and all(k in c for k in h):
                start = True
            continue
        if l and c[0].isdigit():
            yield i, c


# 1) ActvOnline ItemRecycle
p, L = load('ActvOnline__ActvOnline.tsv')
h = header(L, 'ItemRecycle')
wl = None
for i, c in rows(L, h):
    if c[0] in ('103740', '103741'):
        assert c[h['ItemRecycle']] == '', (c[0], c[h['ItemRecycle']])
        c[h['ItemRecycle']] = '3740000,2100'
        L[i] = '\t'.join(c) + (CR if L[i].endswith(CR) else '')
        print(c[0], 'ItemRecycle -> 3740000,2100')
    if c[0] == '100652':
        wl = [x for x in c[h['RechargePointPackWhitelist']].replace('|', ',').split(',') if x]
save(p, L)

# 2) Score whitelist
pp, PL = load('Pack__Pack.tsv')
ph = header(PL, 'BuyCount')
price_of = {c[0]: c[ph['Price']] for _, c in rows(PL, ph)}
qp, QL = load('Pack__PackPrice.tsv')
usd = {}
for l in QL:
    c = cells(l)
    if c and c[0].isdigit() and len(c) > 1 and c[1].isdigit():
        usd[c[0]] = int(c[1]) / 100.0

sp, SL = load('ActvServerRechargeBargain__ActvServerRechargeBargainScore.tsv')
sh = header(SL, 'ScorePerUnit')
have = set()
maxid = 0
last_i = None
tmpl = None
for i, c in rows(SL, sh):
    maxid = max(maxid, int(c[0]))
    if c[sh['GroupId']] == '1':
        have.add(c[sh['PackId']])
    last_i, tmpl = i, c
missing = []
for pk in wl:
    if pk in have:
        continue
    pr = price_of.get(pk)
    u = usd.get(pr, 0)
    if not pr or u <= 0:
        print('skip zero/unknown price', pk, pr)
        continue
    missing.append((pk, u))
print('whitelist', len(wl), 'score group1', len(have), 'missing', len(missing))
new = []
for k, (pk, u) in enumerate(missing, 1):
    c = list(tmpl)
    c[sh['ID']] = str(maxid + k)
    c[sh['GroupId']] = '1'
    c[sh['PackId']] = pk
    c[sh['ScorePerUnit']] = str(int(math.ceil(u)) * 250)
    for f in ('AllowCash', 'AllowWebGift', 'AllowGoldBrick'):
        c[sh[f]] = '1'
    new.append('\t'.join(c) + (CR if SL[last_i].endswith(CR) else ''))
    print('  +', c[sh['ID']], pk, '$%.2f' % u, c[sh['ScorePerUnit']])
SL[last_i + 1:last_i + 1] = new
save(sp, SL)
