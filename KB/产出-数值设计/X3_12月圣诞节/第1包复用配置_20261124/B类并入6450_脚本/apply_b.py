# -*- coding: utf-8 -*-
"""圣诞第1包 B 类并入 !6450：逐表改动，全部断言原值。"""
import sys

T = sys.argv[1]


def load(f):
    raw = open(f'{T}/{f}', 'rb').read().decode('utf-8')
    nl = '\r\n' if '\r\n' in raw else '\n'
    L = raw.split(nl)
    hi = next(i for i, l in enumerate(L) if l.split('\t')[0] in ('ID', 'Id'))
    return L, nl, L[hi].split('\t')


def save(f, L, nl):
    open(f'{T}/{f}', 'wb').write(nl.join(L).encode('utf-8'))


def idx(L, key):
    m = [i for i, l in enumerate(L) if l.split('\t')[0] == key]
    assert len(m) == 1, (key, m)
    return m[0]


def setc(L, key, h, col, old, new):
    i = idx(L, key)
    c = L[i].split('\t')
    j = h.index(col) if isinstance(col, str) else col
    assert c[j] == old, (key, col, c[j], old)
    c[j] = new
    L[i] = '\t'.join(c)


log = []
P1 = [str(i) for i in range(5826546, 5826555)]
P2 = [str(i) for i in range(5826584, 5826593)]
P3 = [str(i) for i in range(5826593, 5826602)]
KEYMAP = {'5826547': ('98222445', '航海罗盘礼包'), '5826550': ('98222446', '航海罗盘豪礼')}
IAP_NEW = [p for p in P2 + P3 if p not in (P2[0], P3[0])]  # 第一档是钻石档

# ---------- Reward ----------
L, nl, h = load('Reward__Reward.tsv')
src = L[idx(L, '98601375')].split('\t')
new = []
rid = 98601603
for g, rows in (('98222445', [('1057', '航海罗盘', '12'), ('1002', '钻石', '2500'), ('2022', 'VIP点数', '25')]),
                ('98222446', [('1057', '航海罗盘', '250'), ('1002', '钻石', '50000'), ('2022', 'VIP点数', '500')])):
    for it, nm, n in rows:
        c = list(src)
        c[0] = str(rid); c[1] = g; c[3] = it; c[4] = nm; c[5] = n
        c[11] = '26圣诞-限时抢购P2/P3 钥匙档换罗盘（照黑五二期101051口径：$4.99=12、$99.99=250）'
        new.append('\t'.join(c))
        rid += 1
last = max(i for i, l in enumerate(L) if l.split('\t')[0].isdigit())
assert L[last].split('\t')[0] == '98601602', L[last][:20]
L[last + 1:last + 1] = new
setc(L, '98601401', h, 3, '15495', '15415')
setc(L, '98601401', h, 4, '感恩（表情）', '送礼（表情）')
i = idx(L, '98601401'); c = L[i].split('\t'); c[11] = '26圣诞-倒数日历第18格（感恩表情15495换圣诞表情15415送礼）'; L[i] = '\t'.join(c)
setc(L, '98601400', h, 4, '星璃老虎机币', '圣诞币')
i = idx(L, '98601452'); assert L[i].split('\t')[3] == '15490'; del L[i]
save('Reward__Reward.tsv', L, nl)
log.append('Reward +6 行(98601603~608, 组98222445/446)；98601401 15495→15415；98601452 删(15490)')

# ---------- Pack ----------
L, nl, h = load('Pack__Pack.tsv')
ci, ni, gi, ri, pi = h.index('Content'), h.index('Name'), h.index('GuildGift'), h.index('列1'), h.index('Price')
last = idx(L, '5826583')
add = []
for per, ids in (('P2', P2), ('P3', P3)):
    for s, d in zip(P1, ids):
        c = L[idx(L, s)].split('\t'); c[0] = d
        c[ri] = f'26圣诞限时抢购{per}（10072160/161 独立货架，克隆{s}）'
        if s in KEYMAP:
            c[ci], c[ni] = KEYMAP[s]
            c[ri] += '；钥匙档换罗盘'
        add.append('\t'.join(c))
L[last + 1:last + 1] = add
GG = {'102': '201', '105': '202', '107': '203', '111': '204', '115': '205', '116': '205'}
for p in range(5826573, 5826579):
    i = idx(L, str(p)); c = L[i].split('\t'); assert c[gi] == ''; c[gi] = GG[c[pi]]; L[i] = '\t'.join(c)
save('Pack__Pack.tsv', L, nl)
log.append('Pack +18(5826584~601)；AchievePack155 六包 GuildGift 201~205')

# ---------- FlashSale ----------
L, nl, h = load('ActvFlashSale__ActvFlashSale.tsv')
i = idx(L, '8233'); base = L[i].split('\t')
rows = []
for cid, grp, per in (('8234', '82143', 'P2 12-24~25'), ('8235', '82144', 'P3 12-30~31')):
    c = list(base); c[0] = cid; c[10] = grp
    c[11] = f'26圣诞限时抢购{per}；在福箱12-15之后⇒照黑五二期101051独立货架，钥匙两档换罗盘；其余同8233'
    rows.append('\t'.join(c))
L[i + 1:i + 1] = rows
save('ActvFlashSale__ActvFlashSale.tsv', L, nl)

L, nl, h = load('ActvFlashSale__ActvFlashSalePack.tsv')
gl = h.index('GlobalLimit')
for k in range(821230, 821239):
    i = idx(L, str(k)); c = L[i].split('\t')
    c[gl] = '4' if c[2] == '5826546' else '2'
    c[7] = c[7] + '；限量按黑五一期实测收紧(钻石4/IAP2)'
    L[i] = '\t'.join(c)
last = idx(L, '821238'); add = []; nid = 821239
for grp, per, ids in (('82143', 'P2', P2), ('82144', 'P3', P3)):
    for k, d in zip(range(821230, 821239), ids):
        c = L[idx(L, str(k))].split('\t'); c[0] = str(nid); c[1] = grp; c[2] = d
        c[7] = f'26圣诞抢购{per} 照{k}'
        add.append('\t'.join(c)); nid += 1
L[last + 1:last + 1] = add
save('ActvFlashSale__ActvFlashSalePack.tsv', L, nl)
log.append('FlashSale +8234/8235；FlashSalePack 821230~238 限量改 4/2，+18 行 821239~256')

# ---------- ActvOnline ----------
L, nl, h = load('ActvOnline__ActvOnline.tsv')
for a in ('10072150', '10072160', '10072161'):
    setc(L, a, h, 'ActvImg', 'DK_img_Activity_bf_flashsale_bg', 'DK_img_Activity_Christmas_bg_4')
setc(L, '10072160', h, 'ContentID', '8233', '8234')
setc(L, '10072161', h, 'ContentID', '8233', '8235')
WS = [str(i) for i in list(range(4905004, 4905009)) + list(range(4905010, 4905024))] + ['4905047', '4905048']
assert len(WS) == 21, len(WS)
wl = h.index('RechargePointPackWhitelist'); cnt = {}
for a in ('10072147', '10072154', '10072158'):
    i = idx(L, a); c = L[i].split('\t'); old = [x for x in c[wl].split('|') if x]
    add = IAP_NEW + (WS if a == '10072147' else [])
    assert not set(add) & set(old)
    c[wl] = '|'.join(old + add) + '|'; L[i] = '\t'.join(c); cnt[a] = (len(old), len(old) + len(add))
setc(L, '10072152', h, 'ActvDesc', '掷出骰子踏上圣诞狂欢航程，月光照亮的岛屿藏着珍稀大奖！',
     '掷出骰子踏上圣诞狂欢航程，雪夜灯火点亮的岛屿藏着珍稀大奖！')
setc(L, '10072155', h, 'ActvDesc', '每日购买任意$4.99及以上价位的礼包可领取钥匙；次日刷新。',
     '每日购买任意$4.99及以上价位的礼包可领取钥匙；每日通过节日礼包累计获得500充值积分，可额外领取500枚圣诞纪念勋章；次日刷新。')
save('ActvOnline__ActvOnline.tsv', L, nl)
log.append(f'ActvOnline 抢购背景×3、P2/P3 ContentID、白名单 {cnt}、两条描述')

# ---------- GroupSchedule ----------
L, nl, h = load('ActvOnline__ActvGroupSchedule.tsv')
setc(L, '12285', h, 'DurationType', '2', '1')
setc(L, '12285', h, 'DurationTime', '', '6d')
for k in ('12285', '12286', '12287', '12288'):
    i = idx(L, k); c = L[i].split('\t')
    c[3] = c[3].replace('P1 艾琳娜', 'P1 赛米拉'); c[5] = c[5].replace('P1 艾琳娜', 'P1 赛米拉'); L[i] = '\t'.join(c)
save('ActvOnline__ActvGroupSchedule.tsv', L, nl)
log.append('GroupSchedule 12285 Duration 2→1/6d；备注 P1 赛米拉')

# ---------- Exchange ----------
L, nl, h = load('ActvExchange__ActvExchange.tsv')
setc(L, '9812667', h, 'ChangeItem', '5304701', '5301703')
setc(L, '9812667', h, 4, '夜行机车·艾琳娜', '海盗船长·赛米拉')
setc(L, '9812656', h, 4, '猎月之约（纪念卡）', '霜夜围炉（纪念卡）')
setc(L, '9812657', h, 4, '猎月之约（纪念卡）', '霜夜围炉（纪念卡）')
setc(L, '9812642', h, 4, '头像框自选礼包', '圣夜狂猎女王·主题头像框')
save('ActvExchange__ActvExchange.tsv', L, nl)
log.append('Exchange 9812667→5301703；备注三格')

# ---------- BP ----------
L, nl, h = load('ActvBattlePassScore__BattlePassScore.tsv')
for k in ('9224', '9225'):
    i = idx(L, k); c = L[i].split('\t'); assert 'P1 艾琳娜' in c[1]
    c[1] = c[1].replace('P1 艾琳娜', 'P1 赛米拉'); L[i] = '\t'.join(c)
save('ActvBattlePassScore__BattlePassScore.tsv', L, nl)
log.append('BP 9224/9225 备注')

# ---------- Item 源文 ----------
L, nl, h = load('Item__Item.tsv'); di = h.index('Desc')
for k in ('82058', '82059', '82060', '82144', '82145'):
    i = idx(L, k); c = L[i].split('\t'); assert c[di].startswith('使用后可获得头衔'), c[di]
    c[di] = c[di].replace('获得头衔', '获得铭牌', 1); L[i] = '\t'.join(c)
save('Item__Item.tsv', L, nl)
log.append('Item 82058~60/82144/145 Desc 头衔→铭牌')
print('\n'.join(log))
