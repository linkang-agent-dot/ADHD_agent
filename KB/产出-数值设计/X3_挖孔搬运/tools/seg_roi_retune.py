# -*- coding: utf-8 -*-
"""段 ROI 抬档求解器 —— 「把某段 ROI 调到 X」的通用解法（挖孔 71-80 抽出，可复用到任何逐关/逐档投放）

为什么要工具：手挑档位会挑成「拿一个 1.9x 的关补一个 0.2x 的关」——段总数对了、段内更颠。
本脚本强制两条约束，参见 reference_x3_roi_valuation.md §十九：
  1) 只抬数量、不换道具（每关自带候选数量档，道具固定）
  2) 段内各关抬后 ROI 必须收敛在同一窄档（--lo/--hi），否则该解直接淘汰

配置写在 CASES 里（一个 case = 一次抬档任务），跑：
  python seg_roi_retune.py dig71_80              # 求解并打印
  python seg_roi_retune.py dig71_80 --target 1.5 # 换目标
新 case 照抄一份改 items/keep/steps 即可，别再现写脚本。
"""
import sys, itertools, importlib

sys.stdout.reconfigure(encoding='utf-8')

# ── case 定义 ────────────────────────────────────────────────────────────
# levels : {关号: (道具ID, 道具名, 单价钻, [候选数量档...])}  ← 要抬的洼地关
# keep   : {关号: 钻值}                                       ← 不动的关（含无锚关记 0）
# cost   : 取每关铲子成本的函数名（从 dig_budget_1000 拿 NEED），或直接 {关号: 铲数}
CASES = {
    'dig71_80': dict(
        target=1.40, lo=1.15, hi=1.45,
        levels={
            71: ('1008', '冒险阅历', 0.03, [500000, 600000, 700000, 750000, 800000, 900000, 1000000]),
            72: ('1008', '冒险阅历', 0.03, [800000, 900000, 1000000, 1100000, 1200000, 1300000, 1500000]),
            74: ('55101', '神秘金属', 600, [24, 28, 30, 32, 36, 40]),
            77: ('1142', '驯养经验', 0.03, [600000, 700000, 800000, 900000, 1000000, 1200000]),
            78: ('8501003', '深海自选箱', 6400, [4, 5, 6, 7]),
        },
        keep={73: 19200, 75: 30000, 76: 38820, 79: 0, 80: 70000},
        span=(71, 81),
        before=204130,     # 改前段总钻值（71-80 = $204.13）
        note='79 关是纯无锚缚饰匣（钻锚恒 0），列在 keep 里且必须不动',
    ),
}


def unit_cost():
    """单铲有效价：从 $1000 最优买法模拟反解（口径见 21_ 文档）"""
    argv, sys.argv = sys.argv, [sys.argv[0]]
    D = importlib.import_module('dig_budget_1000')
    r = D.run(1000.0, verbose=False)
    sys.argv = argv
    return D.NEED, r['spent'] / r['paid']


def solve(name, target=None):
    C = CASES[name]
    tgt = target if target else C['target']
    NEED, EFF = unit_cost()
    Ls = sorted(C['levels'])
    span = range(*C['span'])
    te = sum(NEED[L] * EFF for L in span)          # 段成本 @有效价
    ta = sum(NEED[L] * 0.20 for L in span)         # 段成本 @直售锚
    K = sum(C['keep'].values())
    want = te * tgt * 1000

    best = None
    for combo in itertools.product(*[C['levels'][L][3] for L in Ls]):
        vals = [C['levels'][L][2] * n for L, n in zip(Ls, combo)]
        ros = [(v / 1000) / (NEED[L] * EFF) for L, v in zip(Ls, vals)]
        if min(ros) < C['lo'] or max(ros) > C['hi']:
            continue                                # ★窄档约束：段内不出新甜区也不留新洼地
        tot = K + sum(vals)
        d = abs(tot - want)
        if best is None or d < best[0]:
            best = (d, combo, tot, ros, vals)
    if not best:
        sys.exit('[无解] 放宽 --lo/--hi 或加候选档位')

    d, combo, tot, ros, vals = best
    print('case %s | 目标 %.2fx@有效价 | 段成本 $%.2f@有效 / $%.2f@锚（不变）' % (name, tgt, te, ta))
    print('-' * 96)
    print('%-5s %-8s %-14s %-14s %-11s %-9s %s' % ('关', '铲', '道具', '数量', '钻值', '@有效', '@锚'))
    for L, n, v, ro in zip(Ls, combo, vals, ros):
        it = C['levels'][L]
        print('%-5d %-8s %-14s %-14s %-11s %-9s %s'
              % (L, '{:,}'.format(NEED[L]), it[1], '{:,}'.format(n), '{:,.0f}'.format(v),
                 '%.2fx' % ro, '%.2fx' % ((v / 1000) / (NEED[L] * 0.20))))
    print('未动：' + '、'.join('%d关(%s钻)' % (L, '{:,}'.format(g)) for L, g in sorted(C['keep'].items())))
    print('-' * 96)
    base = C.get('before')          # 改前段总钻值（可选，填了才报增量）
    inc = ('（+%s 钻）' % '{:,.0f}'.format(tot - base)) if base else ''
    print('段价值 → $%.2f%s | 段 ROI **%.3fx@有效** / **%.3fx@锚**'
          % (tot / 1000, inc, tot / 1000 / te, tot / 1000 / ta))
    print('★ %s' % C['note'])
    print('★ 落地：tsv_edit.py set --file tsv/Reward__Reward.tsv --id <行ID> --col 5 --old <旧> --new <新>（逐行断言）')
    return dict(zip(Ls, combo))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit('用法: python seg_roi_retune.py <case名> [--target 1.4]\ncase: ' + ', '.join(CASES))
    t = None
    if '--target' in sys.argv:
        t = float(sys.argv[sys.argv.index('--target') + 1])
    solve(args[0], t)
