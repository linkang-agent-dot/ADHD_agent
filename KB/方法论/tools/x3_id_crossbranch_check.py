# -*- coding: utf-8 -*-
"""X3 配置 ID 跨分支撞号自查：把「我分配的 ID」拿去 **origin/dev** 和 **origin/dev_festival** 各查一遍。

★ 为什么必须查 dev（2026-08-24 周年庆案，用户点出）：
  节日配置在 dev_festival 上开发，但 **dev 会往回合并**。只在 dev_festival 上扫空闲，
  会漏掉「dev 上已占、dev_festival 还没有」的号 —— 合并那天才炸，而且是静默覆盖/重复行。
  ⇒ 判空闲的口径 = **两个分支都空才算空**。

用法:
    python x3_id_crossbranch_check.py --spec spec.tsv
    # spec.tsv 每行: <tsv相对路径>\t<列号(0基)>\t<逗号分隔的ID或 a-b 区间>\t<说明>
    # 例:  gdconfig/tsv/ActvOnline__ActvOnline.tsv	0	100601,100602	周年累充
    # 路径写 gdconfig/tsv/X.tsv、tsv/X.tsv 或裸表名都行（统一规整成 gdconfig/tsv/ 前缀）。
    # REPO 默认 C:/x3-project（2026-09-23 起；老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）），
    #   用 --repo 或 X3_GDCONFIG_REPO 指到自己的 x3-project worktree；传 x3-project/gdconfig 会自动回退到仓根
    #   （那个目录是老仓的嵌套 checkout，在它里面 git show 读到的是老仓）。
    # ⚠️ 读不到表 = 「无法判定」并 exit 1，不会伪装成通过。已知只在部分分支存在的表，
    #    在 note 里写 [ref-optional] 显式声明。

也可当库用: from x3_id_crossbranch_check import taken
"""
import argparse, subprocess, sys, os, csv, io, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

REPO = RR.resolve(os.environ.get("X3_GDCONFIG_REPO") or RR.DEFAULT_REPO)
# 2026-09-24 加 qa：09-07 在 df 建 130070/71 时只查 dev+df，漏了 qa 上 08-31 已建的船只战令 A 组 ⇒ 撞号（F:id_collision_yield_to_earlier）
BRANCHES = ("origin/dev", "origin/dev_festival", "origin/qa")


def show(ref, path):
    path = RR.to_rel(path)     # tsv/X / 裸表名 → gdconfig/tsv/X
    r = subprocess.run(["git", "show", "%s:%s" % (ref, path)],
                       cwd=REPO, capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout.decode("utf-8", "replace")


def col_values(ref, path, col, datastart=6):
    txt = show(ref, path)
    if txt is None:
        return None
    s = set()
    for i, row in enumerate(csv.reader(io.StringIO(txt), delimiter="\t")):
        if i < datastart or not row or len(row) <= col:
            continue
        v = row[col].strip()
        if v:
            s.add(v)
    return s


def expand(spec):
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m:
            out += [str(x) for x in range(int(m.group(1)), int(m.group(2)) + 1)]
        else:
            out.append(part)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--branches", default=",".join(BRANCHES))
    ap.add_argument("--repo", help="x3-project 仓根或 worktree 根（默认 X3_GDCONFIG_REPO 或 C:/x3-project；老仓一律拒绝）")
    a = ap.parse_args()
    global REPO
    if a.repo:
        REPO = RR.resolve(a.repo)
    refs = [b.strip() for b in a.branches.split(",")]
    bad = 0
    total = 0
    cache = {}
    print("repo=%s  refs=%s\n" % (REPO, refs))
    for ln in io.open(a.spec, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.strip() or ln.startswith("#"):
            continue
        path, col, ids, note = (ln.split("\t") + ["", "", "", ""])[:4]
        col = int(col)
        want = expand(ids)
        total += len(want)
        hits = {}
        unreadable = False
        readable_any = False
        for ref in refs:
            key = (ref, path, col)
            if key not in cache:
                cache[key] = col_values(ref, path, col)
            have = cache[key]
            if have is None:
                # ★ 读不到表 = 查不出结论，绝不能当"没撞号"放行。
                #   2026-08-24 块A 实证：spec 漏了 tsv/ 前缀 + REPO 指错仓 → 每行都"表不存在"
                #   却在末尾报「0 条撞号」，一张表都没查到还看着是绿的。假绿比没工具更危险。
                # 例外：note 里显式写 [ref-optional] = 已知该表只在部分分支存在
                #   （如 ActvFlashSale 只在 dev_festival 上，dev 还没合过去），
                #   此时"表不存在"等价于"该分支上不可能撞号"，放行但仍打印出来。
                if "[ref-optional]" in note:
                    hits[ref] = "该 ref 无此表（已声明 ref-optional，视为不可能撞号）"
                    readable_any = readable_any or False
                else:
                    hits[ref] = "★读不到（路径错？REPO 错？该 ref 上无此表？）"
                    unreadable = True
                continue
            readable_any = True
            clash = [w for w in want if w in have]
            if clash:
                hits[ref] = clash
        if unreadable or not readable_any:
            status = "无法判定"
        elif any(isinstance(v, list) for v in hits.values()):
            status = "撞号"
        else:
            status = "OK"
        if status != "OK":
            bad += 1
        print("[%s] %s  col%d  %s  (%s)" % (status, os.path.basename(path), col, ids, note))
        for ref, v in hits.items():
            print("        %-22s %s" % (ref, v if not isinstance(v, list) else "★已占: " + ",".join(v[:20])))
    nspec = len([1 for l in io.open(a.spec, encoding="utf-8")
                 if l.strip() and not l.startswith("#")])
    if bad:
        print("\n🔴 %d/%d 条规格未通过（撞号 或 无法判定），共查 %d 个 ID —— 逐条看上面" % (bad, nspec, total))
    else:
        print("\n✅ %d 条规格全通过，共查 %d 个 ID（每张表在每个 ref 上都真读到了）" % (nspec, total))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
