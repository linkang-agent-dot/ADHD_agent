# -*- coding: utf-8 -*-
r"""X3 合并冲突：Reward 类「按业务组」整组裁决（替代按行删/按行选边）。

## 为什么要这个
`tsv_merge_pro.py` driver 是 **cell/行级** 的。遇到「一侧把整个 RewardID 组重写并重编号」
（内容换了 + col0 全组挪号），它会拆成「REMOTE 删了 N 行 + REMOTE 加了 M 行」上报 `bulk_row_delete`。
照字面按行删/按行留，会拼出**缝合怪组**：LOCAL 的头行 + REMOTE 的尾行。
2026-09-08 实证：周年赛米拉礼包组 15901343，行级处理后本地导表直接
`Exception: rewardID:15901343 ID不连续, minID:16104821 maxID:16104842`。
⇒ 正确姿势是 x3_skill_conflict §0：**按业务主键(RewardID)成组**整组裁决，不按 col0 行号。

## 规则
对每个 RewardID 组比较 BASE / OURS / THEIRS：
- OURS 改过、THEIRS 没改 → 取 OURS
- THEIRS 改过、OURS 没改 → **整组取 THEIRS**（含它的 col0 重编号）
- 双方都改过            → 保 OURS 并列进「需人工」，交给 agent 按 §0 判正交性
- 都没改               → 原样

## ☠ 两个必须守住的点
1. **csv-aware**：Reward/Text 这类表有**跨行 cell**（引号内含换行）。按 `\n` 裸切会把续行
   当独立行丢掉 ⇒ 引号数变奇数 ⇒ 导表 `_csv.Error: field larger than field limit`。
   本工具用 `csv.reader` 的 `line_num` 算逻辑行区间、**回写原始物理字节**，不经 csv.writer
   （writer 会把裸引号重新转义污染无关行）。
2. **连号自检**：`reward_def.py` 硬校验「同组 col0 必须连号」。写盘前自检，断号直接拒绝。

## 用法
    python x3_merge_reward_group_resolve.py --repo <worktree> \
        --base <sha> --ours <ref> --theirs <ref> [--file tsv/Reward__Reward.tsv] [--apply]
不带 --apply 只报告。收工仍必跑 `Tools/table_exporter/ExportTable.py` 验 exit0。
"""
import argparse, csv, collections, io, os, subprocess, sys

csv.field_size_limit(10 ** 7)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADER_ROWS = 6
KEYCOL = 1   # Reward 的业务主键是 col1 = RewardID（col0 只是 seq）


def show(repo, rev, path):
    r = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (rev, path)], capture_output=True)
    if r.returncode:
        sys.exit("读不到 %s:%s" % (rev, path))
    return r.stdout.decode("utf-8", "replace")


def logical_rows(text):
    """csv 逻辑行 + 每行的原始物理字节（跨行 cell 安全）。"""
    lines = text.split("\n")
    rdr = csv.reader(iter(lines), delimiter="\t")
    out, prev = [], 0
    for fields in rdr:
        cur = rdr.line_num
        out.append((fields, "\n".join(lines[prev:cur])))
        prev = cur
    return out


def groups(text):
    g, order = collections.defaultdict(list), []
    for fields, raw in logical_rows(text)[HEADER_ROWS:]:
        if len(fields) <= KEYCOL or not fields[KEYCOL].strip():
            continue
        k = fields[KEYCOL]
        if k not in g:
            order.append(k)
        g[k].append(raw)
    return g, order


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--file", default="tsv/Reward__Reward.tsv")
    ap.add_argument("--base", required=True)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--theirs", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    tb, to, tt = (show(a.repo, r, a.file) for r in (a.base, a.ours, a.theirs))
    B, _ = groups(tb)
    O, oord = groups(to)
    T, tord = groups(tt)
    head = [raw for _, raw in logical_rows(tt)[:HEADER_ROWS]]

    keys = list(dict.fromkeys(tord + oord))
    take, stat, manual = {}, collections.Counter(), []
    for k in keys:
        b, o, t = B.get(k), O.get(k), T.get(k)
        oc, tc = (o != b), (t != b)
        if oc and tc and o != t:
            if o is not None:
                take[k] = o
            stat["双方都改·需人工"] += 1
            manual.append(k)
        elif tc and not oc:
            if t is not None:
                take[k] = t
            stat["取THEIRS(整组)"] += 1
        elif oc and not tc:
            if o is not None:
                take[k] = o
            stat["取OURS"] += 1
        else:
            src = t if t is not None else o
            if src is not None:
                take[k] = src
            stat["无改动"] += 1

    print("=== 组级裁决 %s ===" % a.file)
    for k, v in stat.most_common():
        print("  %-18s %d 组" % (k, v))
    if manual:
        print("  ⚠ 需人工的组: %s" % ", ".join(manual[:20]))

    out = list(head)
    for k in keys:
        if k in take:
            out.extend(take[k])
    body = "\n".join(out)
    if not body.endswith("\n"):
        body += "\n"

    # 守恒自检
    src_q = tt.count('"')
    if body.count('"') % 2 != src_q % 2:
        sys.exit("❌ 引号奇偶变了（%d vs 源 %d）＝跨行 cell 被切坏，拒绝写盘" % (body.count('"'), src_q))
    bad = []
    for k, rows in groups(body)[0].items():
        ids = [int(r.split("\t")[0]) for r in rows if r.split("\t")[0].strip().isdigit()]
        if ids and (max(ids) - min(ids) + 1) != len(ids):
            bad.append("%s(min %d max %d 共 %d 行)" % (k, min(ids), max(ids), len(ids)))
    print("  引号奇偶: ✅ 一致（%d）" % body.count('"'))
    print("  连号自检: %s" % ("✅ 全组连号" if not bad else "❌ 断号组 %d 个: %s" % (len(bad), "; ".join(bad[:6]))))

    if a.apply:
        if bad:
            sys.exit("有断号组，拒绝写盘")
        io.open(os.path.join(a.repo, a.file), "w", encoding="utf-8", newline="").write(body)
        print("  [OK] 已写盘（LF 保持）")
    else:
        print("  [dry-run] 未写盘，加 --apply 落地")


if __name__ == "__main__":
    main()
