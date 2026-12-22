# -*- coding: utf-8 -*-
"""挖孔页签「第二节 30 条体检」逐条回扫 —— 判每条在当前 snap/ 快照上是否**仍成立**。

用法：python dig_page_audit.py     （先 `dig_sheet_level_block.py --refresh-snap` 刷快照）
输出：# / 判定（仍成立·已修·已变·看实值） / 现场实值
"""
import io
import sys
import csv
import json

sys.stdout.reconfigure(encoding='utf-8')
sys.argv = [sys.argv[0]]
import dig_budget_1000 as D

REF = io.open('snap/_REF.txt', encoding='utf-8').read().strip()
R = []


def say(n, ok, txt):
    R.append((n, ok, txt))


def T(p):
    return list(csv.reader(io.open('snap/' + p, encoding='utf-8'), delimiter='\t'))


def g(row, h, k):
    return row[h[k]].strip() if row and k in h and len(row) > h[k] else ''


lv = T('ActvDigKeys__ActvDigKeysLevel.tsv')
hl, sl = D.hdr(lv, 'Level')
LV = {int(r[hl['Level']]): r for r in lv[sl:] if r and r[0].strip()}
ao = T('ActvOnline__ActvOnline.tsv')
ha, sa = D.hdr(ao, 'ID')
AO = {r[0].strip(): r for r in ao[sa:] if r and r[0].strip()}
pk = T('Pack__Pack.tsv')
hp, sp = D.hdr(pk, 'ID')
PK = {r[0].strip(): r for r in pk[sp:] if r and r[0].strip()}
it = T('Item__Item.tsv')
hi, si = D.hdr(it, 'ID')
IT = {r[0].strip(): r for r in it[si:] if r and r[0].strip()}
ap = T('Pack__AchievePack.tsv')
hap, sap = D.hdr(ap, 'ID')
AP = {r[0].strip(): r for r in ap[sap:] if r and r[0].strip()}
pp = T('Pack__PackPrice.tsv')
hpp, spp = D.hdr(pp, 'Dollar')
PRICE = {r[0].strip(): float(r[hpp['Dollar']]) / 100.0 for r in pp[spp:] if r and r[0].strip()}
io_ = T('ItemObtain__ItemObtain.tsv')
hio, sio = D.hdr(io_, 'ID')
IO = {r[0].strip(): r for r in io_[sio:] if r and r[0].strip()}


def shovels(rid):
    return sum(n for i, n in D.BY.get(str(rid).strip(), []) if i == '8501001')


# 1 奖励关棋盘放不下宝物
bad = []
for L in range(-15, -4):
    r = LV.get(L)
    if not r:
        continue
    rr, cc = int(g(r, hl, 'BoardRows') or 0), int(g(r, hl, 'BoardCols') or 0)
    ids = [str(e[0]) for e in json.loads(g(r, hl, 'TreasurePool') or '[]')]
    if min(rr, cc) < 4 and ({'850234', '850235'} & set(ids)):
        bad.append(L)
say(1, '仍成立' if bad else '已修', '3×3 且池含 850234/850235 的关：%s' % (bad or '无'))

# 2 循环关 9999 单格消耗
r = LV.get(9999)
say(2, '仍成立' if g(r, hl, 'CostNum') == '0' else '已修',
    '9999 CostNum=%s RewardID=%s' % (g(r, hl, 'CostNum'), g(r, hl, 'RewardID')))

# 3 成就礼包 121 档位顺序
a = AP.get('121')
pl, ul = g(a, hap, 'PackList'), g(a, hap, 'UnlockParameterList')
say(3, '仍成立' if pl.split('|')[0] == '208516' else '已修',
    'PackList=%s ｜ 门槛=%s' % (pl, ul))

# 4 打捞币获取跳转
oid = g(IT['8501002'], hi, 'ObtainID')
say(4, '仍成立' if oid == '100522' else '已改',
    '8501002.ObtainID=%s → Value=%s' % (oid, g(IO.get(oid), hio, 'Value') if oid in IO else '该行不存在'))

# 5 排行榜 2085 发奖
rk = T('Rank__RankCfg.tsv')
hrk, srk = D.hdr(rk, 'ID')
RK = {r[0].strip(): r for r in rk[srk:] if r and r[0].strip()}
r5 = RK.get('2085')
say(5, ('仍成立' if g(r5, hrk, 'NeedSendMailReward') in ('0', '') else '已修') if r5 else '查不到',
    ('2085 NeedSendMailReward=%r MailID=%r MailMaxRankNum=%r'
     % (g(r5, hrk, 'NeedSendMailReward'), g(r5, hrk, 'MailID'), g(r5, hrk, 'MailMaxRankNum'))) if r5 else 'RankCfg 无 2085')

# 6 锚点礼包 13701 ContentID
say(6, '仍成立' if g(PK['13701'], hp, 'ContentID') == '8501' else '已修',
    '13701 PackType=%s ContentID=%s' % (g(PK['13701'], hp, 'PackType'), g(PK['13701'], hp, 'ContentID')))

# 7 外显文案语种 / 12 宝物文案
tx = T('i18n_Text__Text.tsv')
htx, stx = D.hdr(tx, 'Key')
TXR = {r[0].strip(): r for r in tx[stx:] if r and r[0].strip()}
KEYS = ['TXT_ActvOnline_ActvName_108501', 'TXT_ActvOnline_ActvDesc_108501',
        'TXT_Item_Name_8501001', 'TXT_Item_Name_8501002',
        'TXT_RuleTips_Title_40006', 'TXT_RuleTips_Content_40006']
say(7, '看实值', '非空语种列数：' + '; '.join(
    '%s=%s' % (k.replace('TXT_', ''), (sum(1 for c in TXR[k][1:] if c.strip()) if k in TXR else '缺行'))
    for k in KEYS))
say(12, '看实值', '宝物名：' + '、'.join(
    '%d=%s' % (n, (TXR['TXT_ActvDigKeys_Treasure_%d' % n][1][:16]
                   if 'TXT_ActvDigKeys_Treasure_%d' % n in TXR else '缺行'))
    for n in (101, 102, 125, 140)))

# 8 免费铲供给
free = shovels(g(LV[1], hl, 'RewardID'))
for L, r in LV.items():
    free += shovels(g(r, hl, 'FreeRewardID'))
say(8, '看实值', '关卡侧免费铲合计 %g（另 + 补给站上限 400）' % free)

# 9 直售链性价比 / 10 每日刷新天花板
CH = ['208501', '208502', '208503', '208504', '208505', '208506', '208507']
seg, tot_sh, tot_usd = [], 0.0, 0.0
for p in CH:
    r = PK[p]
    usd = PRICE.get(g(r, hp, 'Price'), 0)
    sh = shovels(g(r, hp, 'Content'))
    bc = int(g(r, hp, 'BuyCount') or 1)
    seg.append('$%.2f→%g铲(%.2f/$ 限%d)' % (usd, sh, sh / usd if usd else 0, bc))
    tot_sh += sh * bc
    tot_usd += usd * bc
say(9, '看实值', ' | '.join(seg))
say(10, '看实值', 'PackDailyRefresh=%s；单日全买 %g 铲 / $%.2f'
    % (g(AO['108501'], ha, 'PackDailyRefresh'), tot_sh, tot_usd))

# 13 活动图标/背景
say(13, '看实值', '108501 ActvIcon=%s ｜ ActvImg=%s'
    % (g(AO['108501'], ha, 'ActvIcon'), g(AO['108501'], ha, 'ActvImg')))

# 14 曲线跳变
mm = {L: n for L in range(1, 101) for i, n in D.BY.get(g(LV[L], hl, 'RewardID'), []) if i == '55101'}
say(14, '看实值', '神秘金属轨 ' + '→'.join('L%d=%g' % kv for kv in sorted(mm.items())))
say('14b', '看实值', 'L80/85/90/95 = ' + '；'.join(
    'L%d:%s' % (L, '、'.join('%s×%g' % (g(IT.get(i), hi, 'Name') or i, n)
                             for i, n in D.BY.get(g(LV[L], hl, 'RewardID'), [])))
    for L in (80, 85, 90, 95)))

# 15 / 30 L61 / L100 奖励与道具名
for L in (61, 100):
    say('15/30·L%d' % L, '已变', '、'.join(
        '%s×%g Name=%r' % (i, n, g(IT.get(i), hi, 'Name') if i in IT else '该道具不在 Item 表')
        for i, n in D.BY.get(g(LV[L], hl, 'RewardID'), [])))

# 16 打捞币回收
say(16, '仍成立' if not g(AO['108501'], ha, 'ItemRecycle') else '已修',
    'ItemRecycle=%r' % g(AO['108501'], ha, 'ItemRecycle'))

# 17 挂机工具池
hu = T('ActvDigKeys__ActvDigKeysHangUp.tsv')
hh, shu = D.hdr(hu, 'CoinPerMin')
empty = all(not g(r, hh, 'ToolItemIDs') for r in hu[shu:] if r and r[0].strip())
say(17, '仍成立' if empty else '已修', 'ToolItemIDs 五档%s' % ('全空' if empty else '已配'))

# 18 奖励关净亏
need = ret = 0
for L in range(-15, 0):
    r = LV.get(L)
    if not r:
        continue
    rr, cc = int(g(r, hl, 'BoardRows') or 0), int(g(r, hl, 'BoardCols') or 0)
    blk = g(r, hl, 'BlockedCells')
    dig = rr * cc - (len(json.loads(blk)) if blk else 0)
    pool = json.loads(g(r, hl, 'TreasurePool') or '[]')
    wt = [int(e[4]) for e in pool] if any(len(e) > 4 and int(e[4] or 0) > 0 for e in pool) else None
    if wt:
        K = sum(D.SIZE.get(str(e[0]), 0) * w for e, w in zip(pool, wt)) / (sum(wt) or 1)
    else:
        K = sum(D.SIZE.get(str(e[0]), 0) * int(e[1] or 1) for e in pool)
    need += round((K * (dig + 1) / (K + 1) if K else 0) * int(g(r, hl, 'CostNum') or 0))
    ret += shovels(g(r, hl, 'FreeRewardID'))
say(18, '看实值', '奖励关期望消耗 %d 铲 / 免费返 %d 铲 ⇒ 净 %+d' % (need, ret, ret - need))

# 19 活动组绑定
gs_ = T('ActvOnline__ActvGroupSchedule.tsv')
bind = [r for r in gs_ if any(c.strip() == '108501' for c in r)]
say(19, '仍成立' if not bind else '已修',
    'GroupId=%r ShopID=%r ｜ ActvGroupSchedule 命中 %d 行'
    % (g(AO['108501'], ha, 'GroupId'), g(AO['108501'], ha, 'ShopID'), len(bind)))

# 20 / 21 $4.99 重复投放 + 裸占位
for p in ('13701', '208503', '2108501', '208511'):
    r = PK.get(p)
    if r:
        say('20·%s' % p, '看实值', 'type%s $%s 铲×%g TimeCycleID=%r Icon=%r'
            % (g(r, hp, 'PackType'), PRICE.get(g(r, hp, 'Price'), '?'),
               shovels(g(r, hp, 'Content')), g(r, hp, 'TimeCycleID'), g(r, hp, 'Icon')))

# 23 Priority 撞号
pr = {p: g(PK[p], hp, 'Priority') for p in ['2085%02d' % i for i in range(11, 26)] if p in PK}
dup = [k for k, v in pr.items() if list(pr.values()).count(v) > 1]
say(23, '仍成立' if dup else '已修', 'Priority %s' % pr)

# 24 成就 15 档阶梯
ACH = ['2085%02d' % i for i in range(11, 26)]
say(24, '看实值', '；'.join('%s=%g铲@$%s' % (p, shovels(g(PK[p], hp, 'Content')),
                                            PRICE.get(g(PK[p], hp, 'Price'), '?'))
                            for p in ACH if p in PK))

# 25 AchievePack 112 残留
a112 = AP.get('112')
say(25, '仍成立' if a112 else '已删',
    ('112 IsOn=%s Target=%s' % (g(a112, hap, 'IsOn'), g(a112, hap, 'Target'))) if a112 else '已从表删除')

# 26 奖励预览开关
say(26, '看实值', 'RewardShow=1 的关：%s' % [L for L in range(1, 101) if g(LV[L], hl, 'RewardShow') == '1'])

# 27 ItemObtain 100572 图标
r27 = IO.get('100572')
say(27, '仍成立' if r27 and not g(r27, hio, 'ObtainIcon') else '已修',
    '100572 ObtainIcon=%r' % (g(r27, hio, 'ObtainIcon') if r27 else '无此行'))

# 28 ContentID 共用
same = [i for i, r in AO.items() if g(r, ha, 'ContentID') == '8501']
say(28, '仍成立' if len(same) > 1 else '已修', 'ContentID=8501 的在线活动：%s' % same)

print('=' * 104)
print('挖孔页签 第二节 30 条体检 —— 对 snap @%s 回扫' % REF)
print('=' * 104)
for n, ok, t in R:
    print('#%-12s %-6s %s' % (n, ok, t[:240]))
