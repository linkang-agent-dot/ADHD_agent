#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
x3_recharge_whitelist_scan.py —— 圈某节日的付费包，出「累充白名单」串（ActvOnline.col49）

## 为什么需要它
节日累充用 `TaskType=902`（活动隔离），只认 `ActvOnline.col49` 白名单内的礼包。
**白名单空 + 任务用 902 = 玩家充多少钱累充档位都不动（P0）**，换皮时几乎必漏。
每个节日都要重新圈一遍包，手工必错——本工具把「逐模块走引用链」固化下来。
判据/链路详见 memory `reference_x3_recharge_isolation.md`。

## 用法
  # 列出某节日所有活动（拿 ContentID，喂给下一步）
  python x3_recharge_whitelist_scan.py --list-actv 周年        # 默认 --repo C:\x3-project
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
  # 圈包：给该节日的「大富翁期/抢购组/BP组/…」ContentID
  python x3_recharge_whitelist_scan.py --repo C:\x3-project \
      --voyage 2805,2806,2807,2809 --flashsale 82051,82061 \
      --bps 2257,2258,2259 --bpfund 820002,820003 --visit 5608 --wish 5015 \
      --dailypack 3004,3005 --chain 711 --weekly-tier 2026114-2026117 \
      --ticket-item 1228
  # 跟现有白名单比差异（查漏）
  python x3_recharge_whitelist_scan.py --repo ... <上面参数> --diff 100601

## ☠ 两个作废的错口径（别再走）
1. **按 Pack 备注筛**（`grep 周年`）—— 克隆时备注不改。实测周年成就礼包 44 个全叫
   「马戏大富翁成就礼包」、福箱连锁 211109-211119 全叫「26马戏节活动-礼包」，命中 0。
2. **全表通扫「同行出现该节日 ContentID 即命中」** —— 节日 ContentID 多是短号
   (601/602/722/1348/3004…)，在 Building/ItemObtain/MealSet/HeroEquip 等表里大量撞号。
   实测过匹配到 241 包（把钻石充值、新手礼包、船只装备都圈进来）。
⇒ 只能**逐表用各自的归属列**，就是本工具做的事。
3. **BP 不止一张表**：通行证/福箱BP 在 `BattlePassScore`（ID=活动内容ID），但
   **星光集结/BP集结在 `ActvBpFund`**（+ 全服解锁包在 `ActvBpFundServerReward`）。
   只查 BattlePassScore 会漏 6 个包（2026-08-26 周年实测）。

## 口径（memory 实证）
只收 **IAP 真金包**：`Pack.Price`(idx7) 非空 **且** `Pack.GemPrice`(idx8) 空。
钻石价包不进——花钻石不产生充值，计入会白送累充进度。另要求 `IsOn=1`。
⚠️ 同节日的多个累充行（如 100601 周年累充 / 100602 寻宝累充）**白名单必须完全相同**，
只写一行会造成「W1 算 W3 不算」。

出处：2026-08-26 周年庆修 P0（100601/100602 空白名单）时固化，圈出 96 包。

## ⚠️ 已知覆盖缺口（2026-09-22 挖孔实测）：只适合「从零圈新节日」，不适合「给已有白名单查漏」
`--group 167 --bps 2263` 扫挖孔线只出 **9 个**（ChainPack 859 的 7 个直售 + 通行证 2 个），
但挖孔实际有 **27 个** IAP 包，**漏掉 18 个**：
  · `208511`~`208525` 异星探索成就礼包 —— 走 `Pack__AchievePack`，本工具只在 `--voyage` 模式下查那张表
  · `208531`~`208533` / `13701`（直售锚点档）/ `2108501` —— **不挂任何 AO 的 ChainPackID / BattlePassScore**
⇒ 若某个累充行已经是全量（例如活动自己建的时候圈全了），**改用「差集法」**：
   拿那一行当基准，`基准集合 - 目标行集合` 就是要补的包，再 assert 改后所有行集合完全相等。
   比包数没用，必须比集合；另外要 assert 没有包被移除。详见 memory `reference_x3_recharge_isolation`。
"""
import argparse
import io
import os
import sys
import collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def load(T, name, need_digit_head=True):
    p = os.path.join(T, name)
    if not os.path.exists(p):
        return []
    out = []
    for l in io.open(p, encoding='utf-8'):
        c = l.rstrip('\n').rstrip('\r').split('\t')
        if c and (not need_digit_head or c[0].strip().isdigit()):
            out.append(c)
    return out


def csv_set(s):
    """支持 '1,2,5-8' 形式"""
    out = set()
    for part in (s or '').split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part and all(x.strip().isdigit() for x in part.split('-', 1)):
            a, b = part.split('-', 1)
            out |= {str(x) for x in range(int(a), int(b) + 1)}
        else:
            out.add(part)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
    ap.add_argument('--list-actv', default=None, help='按备注关键词列出活动及其 ContentID')
    ap.add_argument('--voyage', default='', help='大富翁各期 ContentID（成就礼包+存钱罐）')
    ap.add_argument('--flashsale', default='', help='限时抢购 FlashSalePack.Group')
    ap.add_argument('--bps', default='', help='BattlePassScore.ID（=活动内容ID，通行证/集结/福箱BP都在这）')
    ap.add_argument('--visit', default='', help='ActvVisitPack.ID')
    ap.add_argument('--wish', default='', help='ActvWishingPool.ID')
    ap.add_argument('--dailypack', default='', help='ActvPack.GroupID（每日礼包）')
    ap.add_argument('--chain', default='', help='Pack__ChainPack.ID（连锁礼包组）')
    ap.add_argument('--group', default='', help='ActvGroup ID（如周年 147,148）——自动把该 hub 下所有 AO 的 ChainPackID 并进 --chain，防「扫完之后又新建活动」的漏配')
    ap.add_argument('--bpfund', default='', help='ActvBpFund.ID（星光集结/BP集结：通行证包 + 全服解锁包）')
    ap.add_argument('--weekly-tier', default='', help='周卡包 ID（直接给，WeeklyCardTier 结构各版本不一）')
    ap.add_argument('--ticket-item', default='', help='节日券道具ID —— 反查「Content 的 Reward 组含它」的包（寻宝豪礼/阶梯）')
    ap.add_argument('--extra', default='', help='手工补的包 ID')
    ap.add_argument('--diff', default=None, help='跟某个 ActvOnline 行现有 col49 比差异')
    a = ap.parse_args()
    T = os.path.join(RR.gdconfig_dir(a.repo), 'tsv')   # 拒老仓

    PK = {}
    for i, l in enumerate(io.open(os.path.join(T, 'Pack__Pack.tsv'), encoding='utf-8')):
        c = l.rstrip('\n').split('\t')
        if i > 92 and c and c[0].strip().isdigit():
            PK[c[0]] = {'note': c[2], 'price': c[7].strip(), 'gem': c[8].strip(),
                        'ison': c[12].strip(), 'content': c[13].strip() if len(c) > 13 else ''}

    if a.list_actv:
        print('%-10s %-6s %s' % ('AO', 'Type', '备注'))
        for c in load(T, 'ActvOnline__ActvOnline.tsv'):
            if len(c) > 5 and a.list_actv in c[1]:
                print('%-10s %-6s cid=%-8s %s' % (c[0], c[5], c[4], c[1][:52]))
        return

    def plist(cell):
        return [x.strip() for x in cell.split('|') if x.strip() in PK]

    mods = collections.OrderedDict()
    VOY, FS = csv_set(a.voyage), csv_set(a.flashsale)
    BPS, VIS, WSH = csv_set(a.bps), csv_set(a.visit), csv_set(a.wish)
    DP, CH = csv_set(a.dailypack), csv_set(a.chain)
    # --group：从 ActvOnline.GroupId(0-based 38) 反查本 hub 全部 AO 的 ChainPackID(0-based 31)，自动并进 CH。
    # 存在意义 = 手工传 --chain 会漏「圈包之后新建的活动」（周年 2026-08-31 实证：D26 扫完 96 包后又新建
    # ChainPack 714/713/855 三条，11 个真金包全漏进不了白名单）。
    GRP = csv_set(a.group)
    if GRP:
        auto = {}
        for c in load(T, 'ActvOnline__ActvOnline.tsv'):
            if len(c) > 38 and c[38].strip() in GRP:
                cp = c[31].strip() if len(c) > 31 else ''
                if cp and cp != '0':
                    auto.setdefault(cp, []).append(c[0].strip())
        if auto:
            print('[--group %s] 自动并入 ChainPack: %s' % (a.group, ', '.join(
                '%s(AO %s)' % (k, ','.join(v)) for k, v in sorted(auto.items(), key=lambda kv: int(kv[0])))))
            newly = sorted(set(auto) - CH, key=int)
            if newly:
                print('    其中 --chain 没传到的: %s  <= 这些最容易漏' % ','.join(newly))
            CH |= set(auto)
        else:
            print('[--group %s] 该组下没有挂 ChainPackID 的活动' % a.group)

    if VOY:
        got = []
        for c in load(T, 'Pack__AchievePack.tsv'):
            if len(c) > 5 and c[5].strip() in VOY:
                got += plist(c[4])
        mods['大富翁成就礼包'] = (got, 'AchievePack.col5=ContentID')
        pb = []
        for c in load(T, 'ActvVoyage__ActvVoyage.tsv'):
            if c[0].strip() in VOY:
                for i in (10, 13, 14):
                    if len(c) > i:
                        pb += plist(c[i])
        mods['大富翁存钱罐'] = (pb, 'ActvVoyage.PiggyBankPackID/2/3')
    if FS:
        got = []
        for c in load(T, 'ActvFlashSale__ActvFlashSalePack.tsv'):
            if len(c) > 3 and c[1].strip() in FS:
                got += plist(c[2])
        mods['限时抢购'] = (got, 'FlashSalePack.Group（钻石档会被 IAP 闸门自动剔掉）')
    if BPS:
        got = []
        for c in load(T, 'ActvBattlePassScore__BattlePassScore.tsv'):
            if c[0].strip() in BPS and len(c) > 4:
                got += plist(c[4])
        mods['BP通行证/集结/福箱BP'] = (got, 'BattlePassScore.ID(=活动内容ID)')
    if VIS:
        got = []
        for c in load(T, 'ActvVisitPack__ActvVisitPack.tsv'):
            if c[0].strip() in VIS and len(c) > 2:
                got += plist(c[2])
        mods['拜访礼包'] = (got, 'ActvVisitPack.PackID')
    if WSH:
        got = []
        for c in load(T, 'ActvWishingPool__ActvWishingPool.tsv'):
            if c[0].strip() in WSH and len(c) > 5:
                got += plist(c[5])
        mods['许愿池礼包'] = (got, 'ActvWishingPool.PackID')
    if DP:
        got = []
        for c in load(T, 'ActvPack__ActvPack.tsv'):
            for i, f in enumerate(c):
                if f.strip() in DP:
                    got += [x for j, cc in enumerate(c) for x in plist(cc) if j != i]
                    break
        mods['每日礼包'] = (got, 'ActvPack 行内含该 GroupID')
    if CH:
        got = []
        for c in load(T, 'Pack__ChainPack.tsv'):
            if c[0].strip() in CH and len(c) > 4:
                got += plist(c[4])
        mods['连锁礼包'] = (got, 'ChainPack.col4')
    BF = csv_set(a.bpfund)
    if BF:
        got = []
        for c in load(T, 'ActvBpFund__ActvBpFund.tsv'):
            if c[0].strip() in BF and len(c) > 2:
                got += plist(c[2])
        # 全服解锁挡位包在另一张表：ActvBpFund.col5(=RewardGroup) → ServerReward.RewardGroup → UnlockPack
        rg = set()
        for c in load(T, 'ActvBpFund__ActvBpFund.tsv'):
            if c[0].strip() in BF and len(c) > 4:
                rg.add(c[4].strip())   # ⚠️0-based 4 才是 RewardGroup（col3 是 ScoreTask 组）
        for c in load(T, 'ActvBpFundServerReward__ActvBpFundServerReward.tsv'):
            if len(c) > 3 and c[1].strip() in rg:
                got += plist(c[3])
        mods['星光集结/BP集结'] = (got, 'ActvBpFund.col2 + ActvBpFundServerReward（⚠️不在 BattlePassScore 里）')

    if a.weekly_tier:
        mods['周卡'] = ([p for p in csv_set(a.weekly_tier) if p in PK], '手工指定')
    if a.ticket_item:
        rg = set()
        for i, l in enumerate(io.open(os.path.join(T, 'Reward__Reward.tsv'), encoding='utf-8')):
            c = l.rstrip('\n').split('\t')
            if i > 17 and len(c) > 5 and c[0].isdigit() and c[3] == a.ticket_item:
                rg.add(c[1])
        got = [k for k, v in PK.items() if v['content'] in rg]
        mods['券包(按券道具反查)'] = (got, 'Pack.Content 的 Reward 组含道具 %s' % a.ticket_item)
    if a.extra:
        mods['手工补'] = ([p for p in csv_set(a.extra) if p in PK], '--extra')

    def iap(p):
        v = PK.get(p)
        return bool(v and v['price'] and not v['gem'] and v['ison'] == '1')

    allp = []
    for mod, (packs, how) in mods.items():
        ok = sorted({p for p in packs if iap(p)}, key=int)
        bad = sorted({p for p in packs if not iap(p)}, key=int)
        allp += ok
        print('\n%s %-22s IAP %-3d 排除 %-3d  ← %s'
              % ('✅' if ok else '🔴', mod, len(ok), len(bad), how))
        for p in ok:
            print('     %-9s %s' % (p, PK[p]['note'][:46]))
        for p in bad:
            v = PK[p]
            print('     ⛔%-8s %-28s Price=[%s] Gem=[%s] IsOn=%s'
                  % (p, v['note'][:28], v['price'], v['gem'], v['ison']))

    allp = sorted(set(allp), key=int)
    print('\n' + '=' * 88)
    print('合计 IAP 包 %d 个' % len(allp))
    print('|'.join(allp))

    if a.diff:
        cur = []
        for c in load(T, 'ActvOnline__ActvOnline.tsv'):
            if c[0].strip() == a.diff and len(c) > 49:
                cur = [x for x in c[49].split('|') if x.strip()]
        miss = [p for p in allp if p not in cur]
        extra = [p for p in cur if p not in allp]
        print('\n--- 与 %s 现有白名单(%d 包)比 ---' % (a.diff, len(cur)))
        print('  扫到但白名单里没有（=漏配）: %s' % (miss if miss else '无 ✅'))
        print('  白名单有但没扫到（=可能是别节日残留/通用包）: %s' % (extra if extra else '无 ✅'))


if __name__ == '__main__':
    main()
