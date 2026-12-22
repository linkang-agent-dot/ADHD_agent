#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
x3_merge_audit.py —— 审一个「已经 commit 但还没 push」的 merge commit 有没有丢改动 / 叠加改动。

场景：gdconfig 的 master->qa->dev 回流 / dev->qa->master 推版，尤其是**双镜像**
（同一个功能在两侧各自独立重放，如「累充白名单补齐12包(qa)」+「…(df)」）。
这类合并最容易出两种事故：
  ① 一侧的改动被整文件选边覆盖 → 静默丢失
  ② 同一改动被两侧各加一次 → 数值/列表叠加两份

⚠️ 本工具存在的根本原因：tsv3way driver 写的 `scripts/.merge_conflicts_pending.json`
   **误报率很高**。它的 content_loss_detected / reward_segment_clone_detected 会把
   「后合的一侧已经主动避号重编」当成丢失+克隆（实测 2026-09-10 qa->dev_festival：
   报 14 行 Reward 内容丢失 + 6 组段克隆，逐条核完**一条都不成立**）。
   所以：**永远不要拿那个 json 当结论，拿它当「要重点核哪几张表」的线索**，结论用本工具。

核心判据（strict vs relaxed 双跑，这是本工具唯一的关键设计）：
  - strict   = 拿整行所有列做内容指纹
  - relaxed  = 去掉纯序号列（col0 + DisplayOrder 那类）再做指纹
  某行 strict 报丢、relaxed 不报 ⇒ **只是重编号，无实质丢失**（合并取了避号那侧，正确）。
  只有 relaxed 也报丢，才是真的丢改动。
  （Reward__Reward.tsv 的 col0 行 ID 与 DisplayOrder 都没有任何外部引用，见
    memory x3-config-static-check-gotchas；不做这层区分会把纯位移全部报成丢失。）

用法：
  python x3_merge_audit.py --repo <x3-project worktree>   # 审 HEAD（须是 merge commit；默认 C:/x3-project）
  python x3_merge_audit.py --merge 113dbae2
  python x3_merge_audit.py --merge 113dbae2 --only Reward__Reward.tsv   # 只审某几张表（自动补 gdconfig/tsv/）
（2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
退出码：0=无实质问题；1=检出真丢失/真叠加/未裁决的双改冲突。
"""

import argparse
import collections
import csv
import io
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

NL = chr(10)
TAB = chr(9)

# X3 的 tsv 里有一批格子内含**真换行**（cn 列用真 LF）与首尾半角引号，
# 必须用 csv 模块按引号规则解析；naive split(NL) 会把一行拆成好几行，
# 于是 col0 落到中文散文上，逐格/主键分析全部假报「丢行」。
# （2026-09-10 实测：naive 解析让 Text__Text.tsv 假报上百条 [丢行]。）

# col0 不是真主键、或结构特殊 → 不做逐格/主键分析，交给专用工具
NO_CELL_ANALYSIS = {
    "Text__Text": "col0 是 | 拼接的 key 列表而非主键；用 x3_text_rewrite_audit.py 审",
}

# 表头行数：绝大多数表 6 行（域标记/字段类型/跨表引用/中文描述/中文名/英文名），
# Text__Text.tsv 只有 4 行——按 6 读会静默吃掉两条数据行并假报丢 key。
HDR_DEFAULT = 6
HDR_OVERRIDE = {"Text__Text": 4}

# 纯序号列（relaxed 指纹里剔除）。col0 单独处理。
SERIAL_NAME_HINTS = ("displayorder", "排序", "显示顺序", "showorder")


def hdr_rows(path):
    stem = os.path.basename(path).rsplit(".", 1)[0]
    for k, v in HDR_OVERRIDE.items():
        if stem.startswith(k):
            return v
    return HDR_DEFAULT


class Git(object):
    def __init__(self, repo):
        self.repo = os.path.abspath(repo)
        # 绝不依赖 cwd：worktree 会话里 GIT_DIR 可能被导出，cd 会让 git 静默指向别的仓
        self.env = dict(os.environ)
        self.env.pop("GIT_DIR", None)
        self.env.pop("GIT_WORK_TREE", None)

    def run(self, args, binary=False):
        p = subprocess.run(["git", "-C", self.repo] + args,
                           capture_output=True, env=self.env)
        if p.returncode:
            return None
        return p.stdout if binary else p.stdout.decode("utf-8", "replace")

    def show(self, ref, path):
        """按 csv 引号规则解析成逻辑行（含真换行的格不会被拆开）。"""
        out = self.run(["show", "%s:%s" % (ref, path)], binary=True)
        if out is None:
            return None
        txt = out.decode("utf-8", "replace").replace(chr(13) + NL, NL)
        return [r for r in csv.reader(io.StringIO(txt, newline=""), delimiter=TAB)]

    def rev(self, ref):
        r = self.run(["rev-parse", ref])
        return r.strip() if r else None

    def blob(self, ref, path):
        r = self.run(["rev-parse", "%s:%s" % (ref, path)])
        return r.strip() if r else None

    def names(self, a, b):
        r = self.run(["diff", "--name-only", a, b])
        return [x for x in (r or "").split(NL) if x.strip()]


def parse(recs, hdr):
    """recs 已是 csv 解析好的逻辑行（list of list）。返回 (数据行, 字段名行)。"""
    if recs is None:
        return None, []
    fname = recs[hdr - 2] if len(recs) >= hdr - 1 else []
    rows = [f for f in recs[hdr:] if any(v.strip() for v in f)]
    return rows, fname


def no_cell_reason(path):
    stem = os.path.basename(path).rsplit(".", 1)[0]
    for k, v in NO_CELL_ANALYSIS.items():
        if stem.startswith(k):
            return v
    return None


def serial_cols(fname, nfields):
    """relaxed 指纹要剔除的列下标集合：col0 + 名字像 DisplayOrder 的列。"""
    drop = {0}
    for i, n in enumerate(fname):
        if n and n.strip().lower().replace(" ", "") in SERIAL_NAME_HINTS:
            drop.add(i)
        elif n and any(h in n.strip().lower() for h in ("displayorder",)):
            drop.add(i)
    return drop


def fingerprints(rows, drop):
    c = collections.Counter()
    for f in rows:
        key = tuple(v.strip() for i, v in enumerate(f) if i not in drop)
        if any(key):
            c[key] += 1
    return c


def brief(key, n=9, width=150):
    s = " | ".join(x for x in key[:n] if x)
    return s[:width]


def audit_file(g, path, base, p1, p2, out, label1, label2, verbose):
    hdr = hdr_rows(path)
    L = {}
    for tag, ref in (("base", base), ("A", p1), ("B", p2), ("out", out)):
        L[tag] = parse(g.show(ref, path), hdr)
    if L["out"][0] is None:
        return ["  [!] 文件在合并结果里不存在（被删）"], True

    fname = L["out"][1]
    nf = max(len(f) for f in L["out"][0]) if L["out"][0] else 0
    drop_relaxed = serial_cols(fname, nf)

    findings = []
    hard = False

    # ---- 0) 选边地图：HEAD 的 blob 跟哪个 parent 一样 ----
    hb, b1, b2 = g.blob(out, path), g.blob(p1, path), g.blob(p2, path)
    side = []
    if hb and hb == b1:
        side.append(label1)
    if hb and hb == b2:
        side.append(label2)
    sidetxt = ("=" + "/".join(side)) if side else "=真正cell合并"
    touched1 = b1 != g.blob(base, path)
    touched2 = b2 != g.blob(base, path)
    wholesale = bool(side) and len(side) == 1 and touched1 and touched2

    # ---- 结构特殊的表整张交给专用工具：行级/格级分析在它们身上全是噪声 ----
    skip = no_cell_reason(path)
    if skip:
        head = "%-46s %s" % (os.path.basename(path), sidetxt)
        return [head, "  [整表跳过] %s" % skip], False

    # 关键分工（混用会双重误报，2026-09-10 踩过）：
    #   - 行级指纹守恒 → 只管「PK 从合并结果里消失」的行（新增行被吞 / 被重编号）
    #   - 逐格三方     → 只管「PK 还在」的行（改动格有没有被丢弃）
    # 若对「PK 还在」的行也做行级指纹守恒，则任何被 cell 级合并过的行（df 改 A 列、
    # qa 改 B 列，合并结果两列都取）整行指纹与两侧都不等，会被假报成「丢改动」。
    out_pk = set(f[0] for f in L["out"][0] if f and f[0].strip())
    fo_relaxed = fingerprints(L["out"][0], drop_relaxed)

    # ---- 1) 行级守恒：只看 PK 已不在合并结果里的行 ----
    for tag, lab in (("A", label1), ("B", label2)):
        if L[tag][0] is None:
            continue
        base_pk = set(f[0] for f in (L["base"][0] or []) if f and f[0].strip())
        gone = [f for f in L[tag][0]
                if f and f[0].strip() and f[0] not in out_pk and f[0] not in base_pk]
        if not gone:
            continue
        renum, reallost = [], []
        for f in gone:
            k = tuple(v.strip() for i, v in enumerate(f) if i not in drop_relaxed)
            (renum if fo_relaxed[k] > 0 else reallost).append((f[0], k))
        if renum:
            findings.append("  [OK/仅重编号] %s 侧 %d 条新增行的 PK 变了，但业务内容在合并结果里都能找到"
                            " → ID/DisplayOrder 位移，无实质丢失（%s…）"
                            % (lab, len(renum), ",".join(p for p, _ in renum[:4])))
        if reallost:
            hard = True
            findings.append("  [丢改动] %s 侧 %d 条新增行既不在合并结果、内容也找不到" % (lab, len(reallost)))
            for pk, k in reallost[:10]:
                findings.append("      PK=%-12s %s" % (pk, brief(k)))

    # ---- 2) 叠加：同一内容在合并结果里的份数 >1 且超过任一侧 ----
    fa = fingerprints(L["A"][0] or [], drop_relaxed)
    fb = fingerprints(L["B"][0] or [], drop_relaxed)
    fbase = fingerprints(L["base"][0] or [], drop_relaxed)
    dup = {k: c for k, c in fo_relaxed.items()
           if c > 1 and c > max(fa[k], fb[k], fbase[k])}
    if dup:
        hard = True
        findings.append("  [叠加] %d 种内容在合并结果里的份数超过任何一侧（疑似同一改动加了两次）" % len(dup))
        for k, c in list(dup.items())[:10]:
            findings.append("      out=%d (%s=%d %s=%d base=%d)  %s"
                            % (c, label1, fa[k], label2, fb[k], fbase[k], brief(k)))

    # ---- 3) 逐格三方：单侧改动被丢弃 / 双侧同格改冲突 ----
    def by_pk(rows):
        d = {}
        duppk = 0
        for f in rows or []:
            if not f or not f[0].strip():
                continue
            if f[0] in d:
                duppk += 1
            d[f[0]] = f
        return d, duppk

    Bm, _ = by_pk(L["base"][0])
    Am, dupA = by_pk(L["A"][0])
    Bm2, dupB = by_pk(L["B"][0])
    Om, dupO = by_pk(L["out"][0])

    if dupO:
        hard = True
        findings.append("  [重复主键] 合并结果 col0 有 %d 个重复主键" % dupO)

    dropped = {label1: [], label2: []}
    conflicts = []
    for pk in sorted(set(Am) | set(Bm2)):
        b = Bm.get(pk)
        a = Am.get(pk)
        bb = Bm2.get(pk)
        o = Om.get(pk)
        if o is None:
            continue  # PK 消失的行已由第 1 节（行级守恒 + 重编号判别）覆盖，此处不重复报
        w = max(len(x) for x in (a or [], bb or [], o))
        for i in range(w):
            gv = lambda r: (r[i] if r and i < len(r) else "")
            bv, av, bbv, ov = gv(b), gv(a), gv(bb), gv(o)
            chA = a is not None and av != bv
            chB = bb is not None and bbv != bv
            cn = (fname[i] if i < len(fname) else "?") or "col%d" % i
            if chA and chB and av != bbv:
                pick = ("=" + label1) if ov == av else (("=" + label2) if ov == bbv
                        else ("=base" if ov == bv else "两侧都不是!"))
                conflicts.append((pk, i, cn, bv, av, bbv, ov, pick))
            elif chA and not chB and ov != av:
                dropped[label1].append((pk, i, cn, bv, av, ov))
            elif chB and not chA and ov != bbv:
                dropped[label2].append((pk, i, cn, bv, bbv, ov))

    for lab, lst in dropped.items():
        if not lst:
            continue
        cols = collections.Counter(x[2] for x in lst)
        meta_only = all(any(h in (c or "") for h in ("模块", "负责人", "策划", "备注", "描述"))
                        for c in cols)
        tag = "[元数据格丢弃]" if meta_only else "[丢改动/格]"
        if not meta_only:
            hard = True
        findings.append("  %s %s 侧 %d 个格的改动没进合并结果；涉及列 %s"
                        % (tag, lab, len(lst), dict(cols)))
        for pk, i, cn, bv, sv, ov in lst[:8]:
            findings.append("      行 %-14s [%s] base=%r %s=%r OUT=%r"
                            % (pk, cn[:16], bv[:34], lab, sv[:34], ov[:34]))

    if conflicts:
        findings.append("  [双侧同格改] %d 个格两侧都改且值不同（driver 已选边，需人工确认选对）" % len(conflicts))
        for pk, i, cn, bv, av, bbv, ov, pick in conflicts[:8]:
            findings.append("      行 %-14s [%s] %s" % (pk, cn[:16], pick))
            findings.append("         base=%r  %s=%r  %s=%r  OUT=%r"
                            % (bv[:40], label1, av[:40], label2, bbv[:40], ov[:40]))

    head = "%-46s %s%s" % (os.path.basename(path), sidetxt,
                           "  ⚠整文件选边(另一侧改动全靠它自己已含)" if wholesale else "")
    if findings or verbose:
        return [head] + findings, hard
    return [], hard


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--merge", default="HEAD", help="要审的 merge commit（默认 HEAD）")
    ap.add_argument("--only", nargs="*", help="只审这些路径")
    ap.add_argument("--verbose", action="store_true", help="连没问题的表也打印一行")
    a = ap.parse_args()

    g = Git(RR.resolve(a.repo))   # 拒老仓；x3-project\gdconfig 自动回退仓根
    info = g.run(["log", "-1", "--format=%H %P %s", a.merge])
    if not info:
        print("解析 %s 失败" % a.merge)
        return 2
    parts = info.strip().split()
    sha = parts[0]
    parents = [p for p in parts[1:] if len(p) == 40]
    subject = info.strip().split(" ", len(parents) + 1)[-1]
    if len(parents) < 2:
        print("%s 不是 merge commit（parent 数=%d），本工具只审合并" % (a.merge, len(parents)))
        return 2
    p1, p2 = parents[0], parents[1]
    mb = g.run(["merge-base", p1, p2])
    mb = mb.strip() if mb else None

    def nameof(ref):
        r = g.run(["name-rev", "--name-only", "--refs=refs/remotes/*", ref])
        n = (r or "").strip()
        return n.replace("remotes/origin/", "").split("~")[0] if n and n != "undefined" else ref[:8]

    l1, l2 = nameof(p1), nameof(p2)
    print("=" * 92)
    print("审合并 %s  %s" % (sha[:10], subject))
    print("  parent1(%s) = %s" % (l1, p1[:10]))
    print("  parent2(%s) = %s" % (l2, p2[:10]))
    print("  merge-base  = %s" % (mb[:10] if mb else "?"))
    print("=" * 92)

    files = [RR.to_rel(x) for x in a.only] if a.only else sorted(set(g.names(mb, p1)) | set(g.names(mb, p2)))
    files = [f for f in files if f.endswith(".tsv") and f.startswith(RR.TSV)]   # 只审配置 tsv（仓里还有代码）
    print("两侧共触碰 %d 张 tsv" % len(files))
    print()

    nbad = 0
    for f in files:
        lines, hard = audit_file(g, f, mb, p1, p2, sha, l1, l2, a.verbose)
        if hard:
            nbad += 1
        if lines:
            print(NL.join(lines))
            print()

    print("=" * 92)
    if nbad:
        print("检出 %d 张表有实质问题（真丢改动 / 叠加 / 重复主键）——不要 push，先按上面逐条裁决" % nbad)
    else:
        print("未检出实质问题：无真丢改动、无叠加、无重复主键。")
        print("仍需另跑的两项（本工具不覆盖）：")
        print("  1) python scripts/pre_push_check.py --dry-run HEAD origin/<目标分支>   ← 必须显式给基线，否则假绿")
        print("  2) cd Tools/table_exporter && python ExportTable.py                    ← 导表是终审")
    print("提醒：审完删掉 scripts/.merge_conflicts_pending.json（gitignored 残留，会被下次合并当成实时冲突读）")
    return 1 if nbad else 0


if __name__ == "__main__":
    sys.exit(main())
