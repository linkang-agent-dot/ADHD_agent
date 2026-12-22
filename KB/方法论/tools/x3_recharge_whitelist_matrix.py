#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
x3_recharge_whitelist_matrix.py —— 节日「全部按白名单计分的累充 / 每日充值任务」× 「节日在售付费礼包」矩阵（只读）

和 x3_recharge_whitelist_audit.py 的区别：
  - 覆盖 ActvType 5（ActvTask）和 39（ActvKvkTask）两类，只要任务里有 TaskType 902 或行上填了白名单就算；
  - 多分支取并集（默认 origin/dev + origin/dev_festival），每个分支各出一列结论；
  - 在售礼包来源 = 节日活动 ChainPackID 链 + BpFund + BattlePassScore + 限时抢购 PackGroup
    + 礼包备注含关键字 + 所有白名单的并集（并集里的包也逐个判「是否付费 / 是否节日」）；
  - 输出 CSV 矩阵（行=礼包，列=活动×分支）+ 问题清单。

判据：
  付费包 = Pack.Price 非空 且 GemPrice 空 且 IsOn=1
  漏 = 在售付费包不在该活动白名单
  多 = 白名单里有包但它不是付费包（钻石价/IsOn=0）或不在在售集合（可能是有意共用，需人工判）
  不存在 = 白名单里的 Pack.ID 在该分支 Pack 表找不到
  口径不一致 = 与 --ref-ao 基准行（默认 100652）的集合差

用法：
  python x3_recharge_whitelist_matrix.py --keyword 黑五 --groups 168,173 --out <dir> [--refs origin/dev,origin/dev_festival] [--ref-ao 100652]
首用：2026-11-12 黑五 !5442 每日充值新档 + 全部累充白名单验收。
"""
import argparse, csv, io, os, subprocess, sys, json

REPO = 'C:/x3-project'


def T(ref, n):
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:gdconfig/tsv/{n}.tsv'], capture_output=True).stdout
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8', 'replace'), newline=''), delimiter='\t'))
    for k, r in enumerate(rows[:12]):
        if r and r[0] in ('ID', 'Id', 'id'):
            return r, [x for x in rows[k + 1:] if x and x[0].strip().lstrip('-').isdigit()]
    return [], []


def col(H, name):
    return H.index(name)


def load(ref, kw, groups):
    d = {}
    HA, A = T(ref, 'ActvOnline__ActvOnline')
    ix = {n: col(HA, n) for n in ('ID', '列1', 'ActvName', 'ContentID', 'ActvType', 'IsOn', 'ChainPackID', 'GroupId', 'RechargePointPackWhitelist')}
    g = lambda r, n: r[ix[n]] if len(r) > ix[n] else ''
    fest = [r for r in A if g(r, 'IsOn') == '1' and (g(r, 'GroupId') in groups or kw in g(r, '列1') or kw in g(r, 'ActvName'))]
    HP, P = T(ref, 'Pack__Pack')
    pi = {n: col(HP, n) for n in ('Price', 'GemPrice', 'IsOn')}
    P = {r[0]: r for r in P}
    note = lambda p: (P[p][2] if p in P else '')
    paid = lambda p: p in P and P[p][pi['Price']] not in ('', '0') and P[p][pi['GemPrice']] in ('', '0') and P[p][pi['IsOn']] == '1'
    _, CP = T(ref, 'Pack__ChainPack'); CP = {r[0]: r for r in CP}
    _, BF = T(ref, 'ActvBpFund__ActvBpFund'); BF = {r[0]: r for r in BF}
    _, BPS = T(ref, 'ActvBattlePassScore__BattlePassScore'); BPS = {r[0]: r for r in BPS}
    HFS, FS = T(ref, 'ActvFlashSale__ActvFlashSale'); FS = {r[0]: r for r in FS}
    HFP, FP = T(ref, 'ActvFlashSale__ActvFlashSalePack')
    selling = {}
    for r in fest:
        c = g(r, 'ChainPackID'); cid = g(r, 'ContentID'); t = g(r, 'ActvType')
        if c in CP:
            for p in CP[c][4].split('|'):
                if p: selling.setdefault(p, f'链{c}(AO{r[0]})')
        # ☠ ContentID 短号会跨表撞号（11-12 实测：抢购 101051 content=8212 撞上赛季 BP 的 BattlePassScore 8212），
        #   所以只对对应 ActvType 查：82=BpFund，22=积分BP
        if t == '82' and cid in BF:
            for p in BF[cid][2].split('|'):
                if p: selling.setdefault(p, f'BpFund{cid}')
        if t == '22' and cid in BPS:
            for p in BPS[cid][4].split('|'):
                if p: selling.setdefault(p, f'BPScore{cid}')
        # 活动绑定礼包（团购 150501 等 ActvType505 的礼包挂在这列，不走 ChainPack；11-12 漏过一次）
        ib = col(HA, 'ActivityBoundPacks')
        if len(r) > ib:
            for p in r[ib].split('|'):
                if p: selling.setdefault(p, f'绑定包(AO{r[0]})')
        if t == '84' and cid in FS:
            grp = FS[cid][col(HFS, 'PackGroup')]
            for f in FP:
                if f[1] == grp and f[2]:
                    selling.setdefault(f[2], f'抢购{cid}/组{grp}')
    for p in P:
        if kw in note(p):
            selling.setdefault(p, '备注含关键字')
    # 任务
    HT, AT = T(ref, 'ActvTask__ActvTask')
    HK, KT = T(ref, 'ActvKVKTask__ActvKvkTask')
    acts = []
    for r in fest:
        t = g(r, 'ActvType'); cid = g(r, 'ContentID')
        wl = [x for x in g(r, 'RechargePointPackWhitelist').split('|') if x]
        if t == '5':
            ts = [x for x in AT if x[2] == cid]
            tt = [(x[0], x[3], x[5]) for x in ts]
        elif t == '39':
            ts = [x for x in KT if x[1] == cid]
            tt = [(x[0], x[3], x[5]) for x in ts]
        else:
            tt = []
        has902 = any(x[1] == '902' for x in tt)
        if t in ('5', '39') and (has902 or wl):
            acts.append(dict(ao=r[0], name=(g(r, 'ActvName') + '｜' + g(r, '列1'))[:60], type=t, content=cid,
                             group=g(r, 'GroupId'), wl=wl, tasks=tt, has902=has902))
    # 同 ContentID 共享：导表把白名单按 ContentID 并集
    by_cid = {}
    for r in A:
        if g(r, 'IsOn') == '1' and g(r, 'RechargePointPackWhitelist'):
            by_cid.setdefault(g(r, 'ContentID'), []).append(r[0])
    d.update(P=P, paid=paid, note=note, selling=selling, acts=acts, by_cid=by_cid, fest=fest, ix=ix)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keyword', required=True)
    ap.add_argument('--groups', default='')
    ap.add_argument('--refs', default='origin/dev,origin/dev_festival')
    ap.add_argument('--ref-ao', default='100652')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    groups = set(x for x in a.groups.split(',') if x)
    refs = [x for x in a.refs.split(',') if x]
    os.makedirs(a.out, exist_ok=True)
    D = {ref: load(ref, a.keyword, groups) for ref in refs}
    # 在售集合 = 各分支并集，只留付费包（任一分支付费即算）
    selling = {}
    for ref in refs:
        for p, s in D[ref]['selling'].items():
            if D[ref]['paid'](p):
                selling.setdefault(p, s)
    allwl = set()
    for ref in refs:
        for x in D[ref]['acts']:
            allwl |= set(x['wl'])
    packs = sorted(set(selling) | allwl, key=int)
    aos = []
    for ref in refs:
        for x in D[ref]['acts']:
            if x['ao'] not in [y['ao'] for y in aos]:
                aos.append(x)
    issues = []
    with open(os.path.join(a.out, '白名单矩阵.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        head = ['PackID', '备注', '价格档(Price)', '在售来源']
        for x in aos:
            for ref in refs:
                head.append(f"{x['ao']}@{ref.split('/')[-1]}")
        w.writerow(head)
        for p in packs:
            P0 = next((D[r]['P'][p] for r in refs if p in D[r]['P']), None)
            row = [p, (P0[2] if P0 else '【Pack表无此ID】')[:40], (P0[7] if P0 else ''), selling.get(p, '')]
            for x in aos:
                for ref in refs:
                    act = next((y for y in D[ref]['acts'] if y['ao'] == x['ao']), None)
                    if act is None:
                        row.append('—'); continue
                    inwl = p in act['wl']
                    exists = p in D[ref]['P']
                    if inwl and not exists:
                        row.append('✔不存在')
                    elif inwl and not D[ref]['paid'](p):
                        row.append('✔非付费')
                    elif inwl and p not in selling:
                        row.append('✔非在售')
                    elif inwl:
                        row.append('✔')
                    elif p in selling:
                        row.append('✘漏')
                    else:
                        row.append('')
            w.writerow(row)
    # 活动级汇总
    lines = []
    for ref in refs:
        dd = D[ref]
        base = next((y for y in dd['acts'] if y['ao'] == a.ref_ao), None)
        bset = set(base['wl']) if base else set()
        lines.append(f'\n### {ref}\n')
        lines.append('| AO | 名称 | 类型 | ContentID | 任务(ID:TaskType:P1) | 白名单数 | 漏 | 非付费 | 不存在 | 非在售 | vs基准缺 | vs基准多 | 同ContentID共享行 |')
        lines.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        for x in dd['acts']:
            wl = set(x['wl'])
            miss = sorted(set(selling) - wl, key=int) if wl or x['has902'] else []
            nonpaid = sorted([p for p in wl if p in dd['P'] and not dd['paid'](p)], key=int)
            ghost = sorted([p for p in wl if p not in dd['P']], key=int)
            nonsell = sorted([p for p in wl if p in dd['P'] and dd['paid'](p) and p not in selling], key=int)
            lack = sorted(bset - wl, key=int); extra = sorted(wl - bset, key=int)
            bad902 = [t for t in x['tasks'] if t[1] == '902' and t[2] != x['content']]
            share = [s for s in dd['by_cid'].get(x['content'], []) if s != x['ao']]
            lines.append(f"| {x['ao']} | {x['name']} | {x['type']} | {x['content']} | {' '.join(':'.join(t) for t in x['tasks'])} | {len(wl)} | {len(miss)} | {len(nonpaid)} | {len(ghost)} | {len(nonsell)} | {len(lack)} | {len(extra)} | {','.join(share) or '无'} |")
            rec = dict(ref=ref, ao=x['ao'], name=x['name'], content=x['content'], wl=len(wl), miss=miss, nonpaid=nonpaid,
                       ghost=ghost, nonsell=nonsell, vs_base_lack=lack, vs_base_extra=extra, bad902=bad902,
                       has902=x['has902'], share=share, tasks=x['tasks'])
            issues.append(rec)
    with open(os.path.join(a.out, '活动汇总.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    with open(os.path.join(a.out, 'issues.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(selling={p: selling[p] for p in sorted(selling, key=int)}, issues=issues), f, ensure_ascii=False, indent=1)
    print('\n'.join(lines))
    print(f'\n在售付费包(并集) {len(selling)}；矩阵行 {len(packs)}；活动 {len(aos)}；输出 {a.out}')


if __name__ == '__main__':
    main()
