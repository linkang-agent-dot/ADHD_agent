# -*- coding: utf-8 -*-
"""
X3 tsv 表头/字段名速查（只读）
==============================
查任意 X3 配置表的「第几列是什么字段」，以及看几行真实数据。
2026-09-22 建：一个 session 里手写了 6 次同样的代码，固化掉。

☠ 为什么不能裸 `split('\t')` 读：X3 tsv 的**表头块里有跨行 cell**（引号内含真换行），
   裸切会散架、列数算错。必须 csv-aware。
☠ 表头结构（实测）：
   L0=c/s 标记  L1=类型  L2=外键目标表  L3=说明(可能跨行)
   **L4=中文名   L5=英文字段名   数据从 L6 起**
   例外：`tsv/i18n/Text__Text.tsv` 数据从 **L4** 起（用 --header 4）
☠ 中文输出撞 GBK 控制台会崩 —— 脚本已内置 stdout UTF-8 重定向。

用法：
    # 本地工作区
    python x3_tsv_cols.py C:/x3-project/gdconfig/tsv/ActvOnline__ActvOnline.tsv

    # 读远端真源（推荐；主仓工作区常年是别人的在途状态）
    python x3_tsv_cols.py ActvOnline__ActvOnline --ref origin/dev_festival

    # 顺带看 3 行数据 / 只看含某关键词的列
    python x3_tsv_cols.py Pack__Pack --ref origin/dev_festival --rows 3 --grep Price

    # i18n 表（数据从 L4 起）
    python x3_tsv_cols.py i18n/Text__Text --ref origin/dev_festival --header 4
"""
import argparse, csv, io, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

csv.field_size_limit(10 ** 7)

# ⛔ 老仓 C:\x3\gdconfig 已整体禁用（含查询），真源只认这里
REPO = RR.DEFAULT_REPO
SUBDIR = 'gdconfig'


def _load(target, ref, repo):
    """target 可以是完整路径，也可以是表名（如 Pack__Pack 或 i18n/Text__Text）"""
    if os.path.isfile(target) and not ref:
        with io.open(target, encoding='utf-8', newline='') as f:
            return f.read()
    rel = target
    if os.path.isabs(target):
        rel = target.replace('\\', '/').split('/' + SUBDIR + '/', 1)[-1]
    if not rel.endswith('.tsv'):
        rel += '.tsv'
    if not rel.startswith('tsv/'):
        rel = 'tsv/' + rel
    # ⚠️ 必须在仓根上 git show，<repo>/gdconfig 本身是老仓的 nested checkout，
    #    `git -C <repo>/gdconfig` 读到的是老仓的内容
    path = '%s:%s/%s' % (ref or 'HEAD', SUBDIR, rel)
    out = subprocess.run(['git', '-C', repo, 'show', path], capture_output=True)
    if out.returncode != 0:
        raise SystemExit('git show %s 失败：%s' % (path, out.stderr.decode('utf-8', 'ignore')[:200]))
    return out.stdout.decode('utf-8', 'ignore')


def main():
    ap = argparse.ArgumentParser(description='X3 tsv 表头/字段名速查')
    ap.add_argument('table', help='表名（Pack__Pack / i18n/Text__Text）或完整 .tsv 路径')
    ap.add_argument('--ref', default='', help='git ref，如 origin/dev_festival；留空且给了完整路径=读本地文件')
    ap.add_argument('--repo', default=REPO, help='x3-project 仓根，默认 %s' % REPO)
    ap.add_argument('--header', type=int, default=6, help='表头行数（默认 6；i18n/Text 用 4）')
    ap.add_argument('--rows', type=int, default=0, help='额外打印几行真实数据')
    ap.add_argument('--grep', default='', help='只看字段名/中文名含这个词的列')
    a = ap.parse_args()

    try:                                   # 中文输出撞 GBK 会崩，强制 UTF-8
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

    a.repo = RR.resolve(a.repo)   # 拒老仓；传 x3-project\gdconfig 自动回退仓根
    rows = list(csv.reader(io.StringIO(_load(a.table, a.ref, a.repo), newline=''), delimiter='\t'))
    if len(rows) < a.header:
        raise SystemExit('行数不足 %d，--header 给错了？' % a.header)

    if a.header >= 6:
        cn, en = rows[a.header - 2], rows[a.header - 1]
    else:                                   # i18n 这类没有中英两行表头
        cn, en = rows[0], rows[0]

    print('== %s @ %s  共 %d 列 / %d 行数据' % (a.table, a.ref or '工作区', len(en), len(rows) - a.header))
    for i in range(len(en)):
        name = en[i].strip()
        zh = cn[i].strip() if i < len(cn) else ''
        if a.grep and a.grep.lower() not in (name + zh).lower():
            continue
        fk = rows[2][i].strip() if len(rows) > 2 and i < len(rows[2]) else ''
        print('%4d  %-32s %-22s %s' % (i, name, zh, ('→' + fk) if fk else ''))

    for r in rows[a.header:a.header + a.rows]:
        print('  ' + ' | '.join(x.replace('\n', '/')[:24] for x in r[:14]))


if __name__ == '__main__':
    main()
