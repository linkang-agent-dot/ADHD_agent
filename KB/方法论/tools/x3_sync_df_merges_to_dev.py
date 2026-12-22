"""把 dev_festival 上若干个已合 MR 的 tsv 改动，按行搬到另一条分支（通常是 dev）的 worktree。

适用：两支整体分叉很大（不能整支合），只想把自己几笔改动搬过去；tsv 禁 cherry-pick 时的替代。
做法：
  1. 对每个 merge commit M，比较 M^1 与 M，按首列 key 收集被改动的行（记录首次改动前的 base 行）。
  2. 前置校验：目标分支上这些行必须等于 base（=目标还是改前原值）；源分支在最后一笔之后没人再改过这些行。
     不满足的行列出来，不搬（exit 1，除非 --force-rows）。
  3. 落盘：源分支有 → 整行覆盖或插入（插在源分支顺序里前一个已存在 key 之后）；源分支没有 → 删除。
  4. i18n Text__Text.tsv 首列是 `|` 合并键，两支分组常不同 → 本工具不搬，只列出来，须手工按 key 处理
     （追加到中文相同的现有行 / 从合并行拆出 / 新增单 key 行）。

用法：
  python x3_sync_df_merges_to_dev.py --merges b245414828b 04eb82a1ab5 --dst-wt C:/x3-wt-hwfix \
      [--src-ref origin/dev_festival] [--dst-ref origin/dev] [--dry-run]
之后：本地 ExportTable → 提交 → x3_new_id_collision_check.py → gitlab_mr.py create。
首用：2026-10-14 万圣修复 5 个 MR 搬 dev（MR !3645）。
"""
import argparse
import collections
import subprocess
import sys

REPO = 'C:/x3-project'


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True).stdout


def rows(ref, f):
    d = {}
    for ln in git('show', f'{ref}:{f}').split(b'\n'):
        k = ln.split(b'\t', 1)[0]
        if k:
            d.setdefault(k, ln)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--merges', nargs='+', required=True, help='源分支上的 merge commit，按时间顺序')
    ap.add_argument('--dst-wt', required=True, help='目标分支的 worktree 根（会被改写）')
    ap.add_argument('--src-ref', default='origin/dev_festival')
    ap.add_argument('--dst-ref', default='origin/dev')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--force-rows', action='store_true', help='基线不一致的行也照搬（慎用）')
    ap.add_argument('--skip-keys', default='', help='不搬的行（首列 key，逗号分隔），如只留在源分支的活动行')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    git('fetch', '-q', 'origin')
    for m in a.merges:
        if git('cat-file', '-t', m).strip() != b'commit':
            print(f'❌ 本地找不到提交 {m}（fetch 后仍没有）——别往下跑，否则会静默「已落盘」却什么都没搬')
            sys.exit(2)
    skipkeys = set(k.encode() for k in a.skip_keys.split(',') if k)
    touched = {}
    for m in a.merges:
        for f in git('diff', '--name-only', f'{m}^1', m, '--', 'gdconfig/tsv').decode().split():
            x, y = rows(f'{m}^1', f), rows(m, f)
            t = touched.setdefault(f, {})
            for k in set(x) | set(y):
                if x.get(k) != y.get(k) and k not in t and k not in skipkeys:
                    t[k] = x.get(k)

    last = a.merges[-1]
    bad, i18n = [], []
    for f, t in touched.items():
        if f.endswith('Text__Text.tsv'):
            i18n += [k.decode('utf-8', 'replace') for k in t]
            continue
        dst, srcl, srcnow = rows(a.dst_ref, f), rows(last, f), rows(a.src_ref, f)
        for k, base in t.items():
            if dst.get(k) != base:
                bad.append((f, k.decode('utf-8', 'replace'), '目标分支不是改前原值'))
            elif srcl.get(k) != srcnow.get(k):
                bad.append((f, k.decode('utf-8', 'replace'), '源分支在最后一笔之后被别人改过'))
    for b in bad:
        print('⚠️', *b)
    if i18n:
        print(f'i18n 需手工按 key 处理 {len(i18n)} 行：')
        for k in i18n:
            print('   ', k[:160])
    if bad and not a.force_rows:
        print('基线不一致，未落盘（核完可加 --force-rows）')
        sys.exit(1)

    skip = {(f, k) for f, k, _ in bad} if not a.force_rows else set()
    for f, t in touched.items():
        if f.endswith('Text__Text.tsv'):
            continue
        keys = {k for k in t if (f, k.decode('utf-8', 'replace')) not in skip}
        path = f'{a.dst_wt}/{f}'
        lines = open(path, 'rb').read().split(b'\n')
        src = git('show', f'{a.src_ref}:{f}').split(b'\n')
        srow, order = {}, []
        for ln in src:
            k = ln.split(b'\t', 1)[0]
            if k and k not in srow:
                srow[k] = ln
                order.append(k)
        cnt = collections.Counter()
        out = []
        for ln in lines:
            k = ln.split(b'\t', 1)[0]
            if k in keys:
                if k in srow:
                    out.append(srow[k]); cnt['改'] += 1
                else:
                    cnt['删'] += 1
                continue
            out.append(ln)
        lines = out
        present = {ln.split(b'\t', 1)[0] for ln in lines if ln}
        for i, k in enumerate(order):
            if k in keys and k not in present:
                cur = {ln.split(b'\t', 1)[0]: j for j, ln in enumerate(lines) if ln}
                at = next((cur[order[j]] + 1 for j in range(i - 1, -1, -1) if order[j] in cur),
                          len(lines) - (1 if lines and lines[-1] == b'' else 0))
                lines.insert(at, srow[k]); present.add(k); cnt['增'] += 1
        print(f.split('/')[-1], dict(cnt))
        if not a.dry_run:
            open(path, 'wb').write(b'\n'.join(lines))
    print('dry-run，未写盘' if a.dry_run else '已落盘；接着本地 ExportTable')


if __name__ == '__main__':
    main()
