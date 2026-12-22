# -*- coding: utf-8 -*-
"""合并「ID 撞号被替代」检测——第三层审计（前两层是 x3_merge_lossaudit / x3_merge_valueaudit）。

被替代 = 合并双方各自在 base 之外**新建了同一个 ID、内容不同**
        -> 合并只能留一边，另一边的配置被静默顶掉。行数不少、值也"有人改过"，
           前两层审计都看不出来，只有拿 base 当参照做 (ours-base) ∩ (theirs-base) 才现形。

用法：
    python x3_merge_id_collide.py [since] [branch] [--repo C:/x3-project] [--family Pack]
    python x3_merge_id_collide.py 2026-08-21 origin/dev_festival
默认扫 origin/dev 自 2026-08-21 起的 first-parent merge，表名含 'Pack' 的表族。
换表族用 --family（Reward / ActvOnline / Item 同理，大小写不敏感子串匹配）。

★ 配套的另外两个口径（一起跑才算查全「有没有被替代」）
1. **ID 消失 / 被改成别的东西**：拿窗口起点 commit 和现在比，报 (起点有∩现在无) 和 col2 名字被换。
   `git rev-list -1 --before=<date> <branch>` 取起点。
2. **重复主键**：同一 ID 出现两行 -> 导表只取第一条，等于隐性替代。
   这两个口径 20 行脚本就能写，见 memory workflow_x3_config_merge_truth.md 里的成品。

☠ 2026-09-23 切到 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
  --repo 默认 C:/x3-project，表路径前缀 gdconfig/tsv/；C:/x3-project/gdconfig 本身是老仓嵌套 checkout，
  传它会被 x3_repo_root.resolve 自动回退到仓根。rev 解析失败 / 0 张表 → 非零退出，不再打「表数=0 ✅」假绿。
"""
import argparse, os, subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

_ap = argparse.ArgumentParser(description='合并「ID 撞号被替代」检测（x3-project 布局，表路径 gdconfig/tsv/）')
_ap.add_argument('since', nargs='?', default='2026-08-21', help='起始日期（默认 2026-08-21）')
_ap.add_argument('branch', nargs='?', default='origin/dev', help='要扫的分支（默认 origin/dev）')
_ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根或 worktree 根（默认 C:/x3-project；老仓一律拒绝）')
_ap.add_argument('--family', default='Pack', help="表名子串（大小写不敏感），默认 Pack")
_a = _ap.parse_args()
REPO = RR.resolve(_a.repo)
SINCE, BRANCH, FAMILY = _a.since, _a.branch, _a.family.lower()

def sh(a, check=False):
    r = subprocess.run(a, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and r.returncode != 0:
        print(f'🔴 {" ".join(a)} 失败: {r.stderr.decode("utf-8", "replace").strip()[:200]}')
        sys.exit(4)
    return r.stdout.decode('utf-8', 'replace')

def load(ref, path):
    d = {}
    for i, l in enumerate(sh(['git','show',f'{ref}:{path}']).split('\n')):
        if i < 6 or not l.strip():
            continue
        f = l.rstrip('\r').split('\t')
        pk = f[0].strip()
        if pk and pk not in d:
            d[pk] = f
    return d

merges = [l for l in sh(['git','log','--first-parent','--merges','--format=%H|%ad|%an|%s','--date=short',
                         f'--since={SINCE}',BRANCH], check=True).strip().split('\n') if l]
print(f'仓根: {REPO}   表路径前缀: {RR.TSV}')
print(f'=== {BRANCH} since {SINCE}：{len(merges)} 个合并，查 {_a.family} 家族表 ID 撞号 ===\n')
found = 0
for l in merges:
    h, d, an, s = l.split('|', 3)
    base = sh(['git','merge-base',f'{h}^1',f'{h}^2']).strip()
    if not base:
        continue
    files = [x for x in sh(['git','diff','--name-only',base,h,'--',RR.TSV]).strip().split('\n')
             if x and FAMILY in os.path.basename(x).lower()]
    for path in files:
        B, O, T, M = (load(r, path) for r in (base, f'{h}^1', f'{h}^2', h))
        newo, newt = set(O)-set(B), set(T)-set(B)
        collide = [pk for pk in newo & newt if O[pk] != T[pk]]
        if collide:
            found += 1
            print(f'🔴 {h[:8]} {d} {s[:50]}\n   {path}  撞号 {len(collide)} 个: {sorted(collide)[:10]}')
            for pk in sorted(collide)[:6]:
                o, t, m = O[pk], T[pk], M.get(pk)
                nm = lambda f: (f[2][:26] if len(f) > 2 else '')
                who = 'dev' if m == o else ('festival' if m == t else '第三值')
                print(f'      id={pk}: dev={nm(o)!r} vs fes={nm(t)!r} => 结果取={who} {nm(m) if m else "行不见了"!r}')
if not found:
    print(f'✅ 没有任何一次合并出现 {_a.family} 家族表的 ID 撞号（双方各自新建同 ID 不同内容）')
sys.exit(1 if found else 0)
