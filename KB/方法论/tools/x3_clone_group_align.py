# -*- coding: utf-8 -*-
"""同构克隆组「横向对齐」通用工具：把一份已调好的基准组，逐行对位刷到 N 份同构副本上。

## 为什么要有它（2026-08-27 周年庆航海之路实战）
一个玩法被克隆成多个主题后，**改数值只改了其中一个，其余同构副本静默留在旧值**，
而且**表级 git log 完全看不出来**（只显示那一次回调，不会提示还有几份副本没跟上）。
实战：马戏大富翁 08-25 回调（事件组 207-214），周年庆四个主题（凌霜223-230 /
赛米拉239-246 / 柳柳247-254 / 海盗255-262）是回调前克隆的，一格都没跟上，
钻石岛 500 vs 马戏 150、代币 1500 vs 400，高 3.3~3.75 倍，一直到实机才被发现。

## 判据（动任何玩法数值前先问）
「这套配置在全表有几份同构副本？」——按『组ID → 主题』反查一遍，别只改眼前那份。

## 用法
    python x3_clone_group_align.py --file gdconfig/tsv/ActvVoyage__ActvVoyageEvent.tsv \
        --group-col 1 --value-col 5 --src-base 207 --dst-base 223,239,247,255 \
        --span 8 --assert-cols 2,3,4,6 [--repo <x3-project 仓根或其 worktree>] [--apply]
  （--file 写表名 / tsv/X.tsv / gdconfig/tsv/X.tsv 均可，统一按 x3-project 的 gdconfig/tsv/ 解析；
   2026-09-23 默认仓已切 C:/x3-project，禁用的老仓 C:/x3/gdconfig 传进来会被拒 exit2）

- `--src-base`  基准组起始号（已调好的那份）
- `--dst-base`  待对齐组起始号，逗号分隔（可多份）
- `--span`      每份占连续几个组号
- `--value-col` 只改这一列（其余一律不动）
- `--assert-cols` 写前必须逐行相等的列（不等即停手，防错位）——这是安全底线，别省

默认 dry-run，加 `--apply` 才写盘。写盘保 LF。
改完必须跑 `Tools/table_exporter/ExportTable.py` 兜底（exit 0 + 三行成功标识）。

☠ 坑：两组行数不等 = 结构不同源，直接报错停手，别用本工具硬刷。
"""
import argparse, io, os, sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree 根（默认 %(default)s）')
    ap.add_argument('--file', required=True, help='tsv 表：表名 / tsv/X.tsv / gdconfig/tsv/X.tsv')
    ap.add_argument('--group-col', type=int, required=True)
    ap.add_argument('--value-col', type=int, required=True)
    ap.add_argument('--src-base', type=int, required=True)
    ap.add_argument('--dst-base', required=True, help='逗号分隔')
    ap.add_argument('--span', type=int, required=True)
    ap.add_argument('--assert-cols', default='', help='逗号分隔的列号，写前逐行必须相等')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()

    G, V = a.group_col, a.value_col
    acols = [int(x) for x in a.assert_cols.split(',') if x.strip()]
    dsts = [int(x) for x in a.dst_base.split(',') if x.strip()]

    base = os.path.dirname(RR.gdconfig_dir(a.repo))   # 仓根（磁盘读写，拒老仓）
    rel = RR.to_rel(a.file if a.file.endswith('.tsv') else a.file + '.tsv')
    path = os.path.join(base, rel.replace('/', os.sep))
    raw = io.open(path, encoding='utf-8', newline='').read()
    if '\r\n' in raw:
        print('❌ 文件含 CRLF，先处理'); return 2
    lines = raw.split('\n')

    idx = {}
    for i, l in enumerate(lines):
        f = l.split('\t')
        if len(f) > max(G, V) and f[G].isdigit():
            idx.setdefault(f[G], []).append(i)

    changed = 0
    for base in dsts:
        print('=== 目标基址 %d ===' % base)
        for k in range(a.span):
            s = idx.get(str(a.src_base + k), [])
            d = idx.get(str(base + k), [])
            if len(s) != len(d):
                print('❌ 组%d(%d行) vs 基准组%d(%d行) 行数不等，结构不同源，停手'
                      % (base + k, len(d), a.src_base + k, len(s)))
                return 2
            for si, di in zip(s, d):
                sf, df = lines[si].split('\t'), lines[di].split('\t')
                for c in acols:
                    if sf[c] != df[c]:
                        print('❌ 组%d 行%s 第%d列不一致（基准=%s 目标=%s），疑似错位，停手'
                              % (base + k, df[0], c, sf[c], df[c]))
                        return 2
                if df[V] != sf[V]:
                    print('   组%-5s 行%-9s %s → %s' % (base + k, df[0], df[V], sf[V]))
                    df[V] = sf[V]
                    lines[di] = '\t'.join(df)
                    changed += 1

    print('\n共需改 %d 行' % changed)
    if not a.apply:
        print('[dry-run] 未写盘。加 --apply 执行。')
        return 0
    tmp = path + '.tmp'
    io.open(tmp, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
    os.replace(tmp, path)
    print('已写盘（LF 保持，只改第 %d 列）。接着必须跑 ExportTable.py 兜底。' % V)
    return 0


if __name__ == '__main__':
    sys.exit(main())
