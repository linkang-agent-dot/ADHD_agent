#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
X3 道具「实际获取价值」反推工具 —— 从礼包配置找某道具的官方定价锚。

用途：道具在 Shop 里没有钻石直购价时（活动券/罗盘/养成材料常见），
      去找游戏里**只装这一种道具的纯售卖包**，用「售价USD×500 ÷ 数量」得单价。
      多个价位档给出同一个数 = 可信锚；数字乱跳 = 那批包不是定价包（多半是成就/阶梯礼包）。

口径依据：reference_x3_roi_valuation.md §一（1 USD = 500 钻）/ §四·五（纯售卖包查法）

用法：
    python item_price_from_packs.py 1057                    # 查航海罗盘
    python item_price_from_packs.py 1057 --repo C:\\x3\\gdconfig
    python item_price_from_packs.py 1207 1214 --out d:\\tmp\\r.txt

输出三段：
    [纯包]   组内只有该道具 → 直接给出 钻/个，这是你要的锚
    [准纯包] 组内除该道具外只剩已知估值道具 → 扣掉已知项后的残值/数量（次可信）
    [混合包] 仅列出 个/$ 速率，供交叉参考

⚠️ 两个已知坑（都在 reference_x3_reward_table_rules.md 里）：
    1. Reward 表 col0 是 seq、col1 才是 RewardID，本脚本按 col1 分组（别按 col0 找）
    2. Reward 的 Note(col4) 列是垃圾，本脚本只认 ItemID，Note 仅原样打印供参考
"""
import argparse
import collections
import io
import os
import sys

NL = chr(10)
TAB = chr(9)
GEM_PER_USD = 500.0


def read_tsv(repo, name):
    path = os.path.join(repo, 'tsv', name)
    if not os.path.exists(path):
        sys.exit('缺文件: ' + path)
    with io.open(path, encoding='utf-8') as f:
        return [line.rstrip(NL).split(TAB) for line in f]


def load_price_points(repo):
    """PackPrice: id -> USD"""
    out = {}
    for r in read_tsv(repo, 'Pack__PackPrice.tsv'):
        if r and r[0].isdigit() and len(r) > 10:
            try:
                out[r[0]] = float(r[10])
            except ValueError:
                pass
    return out


def load_reward_groups(repo):
    """RewardID -> [(itemId, note, num)]  —— 按 col1 分组，不是 col0"""
    grp = collections.defaultdict(list)
    for r in read_tsv(repo, 'Reward__Reward.tsv'):
        if len(r) > 6 and r[1].isdigit() and r[3].isdigit():
            grp[r[1]].append((r[3], r[4], r[5]))
    return grp


def load_item_values(values_tsv):
    """可选：道具ID -> 钻石价值。用于「准纯包」扣除已知项。
    文件格式：每行 `itemId<TAB>名字<TAB>钻石价值`（道具表 GSheet 导出即可）。"""
    val = {'1002': 1.0, '1013': 2.0, '2021': 20.0, '2022': 200.0, '2023': 2000.0}
    if not values_tsv:
        return val
    if not os.path.exists(values_tsv):
        sys.stderr.write('警告: 估值表不存在，跳过准纯包分析: ' + values_tsv + NL)
        return val
    for line in io.open(values_tsv, encoding='utf-8'):
        p = line.rstrip(NL).split(TAB)
        if len(p) >= 3:
            try:
                val[p[0]] = float(p[2])
            except ValueError:
                pass
    return val


def analyze(repo, targets, values_tsv=None):
    usd = load_price_points(repo)
    grp = load_reward_groups(repo)
    val = load_item_values(values_tsv)
    pure, semi, mixed = [], [], []

    for r in read_tsv(repo, 'Pack__Pack.tsv'):
        if not r or not r[0].isdigit() or len(r) < 36:
            continue
        rows = grp.get(r[13], [])
        if not any(it in targets for it, _, _ in rows):
            continue

        pack_price_id, gem_price = r[7], r[8]
        if pack_price_id and pack_price_id in usd:
            price_gem = usd[pack_price_id] * GEM_PER_USD
            label = '$%.2f' % usd[pack_price_id]
        elif gem_price:
            try:
                price_gem = float(gem_price)
            except ValueError:
                continue
            label = gem_price + '钻'
        else:
            continue  # 免费包/未知价，无法反推
        if price_gem <= 0:
            continue  # Price=0 的占位包（如未接 IAP 的活动包），反推没意义

        qty = 0.0
        others_val = 0.0
        others_unknown = []
        parts = []
        for it, note, num in rows:
            try:
                q = float(num)
            except ValueError:
                q = 0.0
            parts.append('%s(%s)x%s' % (it, note, num))
            if it in targets:
                qty += q
            elif it in val:
                others_val += val[it] * q
            else:
                others_unknown.append(it)
        if qty <= 0:
            continue

        rec = {
            'pack': r[0], 'name': r[35][:30], 'label': label,
            'price_gem': price_gem, 'qty': qty, 'content': ' + '.join(parts),
            'unit_pure': price_gem / qty,
            'unit_semi': (price_gem - others_val) / qty,
            'per_usd': qty / (price_gem / GEM_PER_USD),
            'unknown': others_unknown,
        }
        if len(parts) == sum(1 for it, _, _ in rows if it in targets):
            pure.append(rec)
        elif not others_unknown:
            semi.append(rec)
        else:
            mixed.append(rec)
    return pure, semi, mixed


def report(targets, pure, semi, mixed):
    L = []
    L.append('道具 %s 的定价锚反推（口径 1 USD = %d 钻）' % ('/'.join(sorted(targets)), int(GEM_PER_USD)))
    L.append('=' * 72)

    L.append(NL + '[纯包] 组内只有该道具 —— ★这就是你要的锚（%d 个）' % len(pure))
    for p in sorted(pure, key=lambda x: x['price_gem']):
        L.append('  Pack %-8s %-30s %-10s 给 %-8.0f => %10.1f 钻/个   (%.4f 个/$)'
                 % (p['pack'], p['name'], p['label'], p['qty'], p['unit_pure'], p['per_usd']))
    if pure:
        us = [p['unit_pure'] for p in pure]
        spread = (max(us) - min(us)) / max(us) if max(us) else 0
        L.append('  --> 单价区间 %.1f ~ %.1f 钻，离散度 %.1f%%  %s'
                 % (min(us), max(us), spread * 100,
                    '★多档一致，可直接当锚' if spread < 0.05 else
                    '⚠️ 档间不一致 —— 这批多半不是定价包（成就/阶梯礼包），别当锚'))

    L.append(NL + '[准纯包] 其余道具都有已知估值，扣除后取残值（%d 个，次可信）' % len(semi))
    for p in sorted(semi, key=lambda x: x['price_gem'])[:25]:
        L.append('  Pack %-8s %-30s %-10s 给 %-8.0f => %10.1f 钻/个（按整包 ROI=1.0 反推）'
                 % (p['pack'], p['name'], p['label'], p['qty'], p['unit_semi']))
        L.append('        内容: ' + p['content'])

    L.append(NL + '[混合包] 含无估值道具，只列速率供交叉参考（%d 个，取前 25）' % len(mixed))
    for p in sorted(mixed, key=lambda x: x['per_usd'])[:25]:
        L.append('  Pack %-8s %-30s %-10s %.4f 个/$   未知项 %s'
                 % (p['pack'], p['name'], p['label'], p['per_usd'], ','.join(p['unknown'][:5])))

    L.append(NL + '提醒：Note 列不可信（只认 ItemID）；准纯包的"ROI=1.0 反推"只在该包确实是纯售卖包时成立，')
    L.append('      高 ROI 的活动礼包会把残值算虚高 —— 优先用 [纯包] 段。')
    return NL.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('items', nargs='+', help='道具 ID（可多个，视为同一族合并计数）')
    ap.add_argument('--repo', default=r'C:\x3\gdconfig', help='gdconfig 仓路径（或 worktree）')
    ap.add_argument('--values', default=None,
                    help='可选：道具估值表 tsv（itemId/名字/钻石价值），用于准纯包扣除')
    ap.add_argument('--out', default=None, help='输出文件（默认 stdout；中文控制台建议写文件）')
    a = ap.parse_args()

    targets = set(a.items)
    pure, semi, mixed = analyze(a.repo, targets, a.values)
    text = report(targets, pure, semi, mixed)
    if a.out:
        with io.open(a.out, 'w', encoding='utf-8') as f:
            f.write(text + NL)
        print('written ' + a.out)
    else:
        sys.stdout.buffer.write((text + NL).encode('utf-8'))


if __name__ == '__main__':
    main()
