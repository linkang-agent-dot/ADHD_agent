#!/usr/bin/env python3
r"""errata 唯一写入入口：写之前机械判重，重复经验记再犯不建新文件。

背景（2026-08-11）：errata 触发器是"被纠错=当场记一条"，查重只是 README 里的
提示词要求，Codex 从不执行 —— 8 天攒 529 条 open，同一个坑最多记 23 次，
同一天同一个 cv2 中文路径坑记了 3 个文件。判重必须由脚本做，不靠模型自觉。

用法：
  新增（自动判重）:
    python errata_add.py --title "标题" --现象 "..." --根因 "..." --处理 "..." [--任务 "..."] [--状态 open|已修正]
      命中已知条目 -> 在该文件追加"再犯"行 + 记 REPEAT_LOG.jsonl，不建新文件，exit 0
      命中 LESSONS 规则 -> 记 REPEAT_LOG.jsonl（周五蒸馏任务合并计数），不建新文件，exit 0
      无命中 -> 创建结构化新文件
    --force-new "理由"  跳过判重强制新建（须给理由）
  存量清理:
    python errata_add.py --scan            # 聚类 open 目录，打印重复簇报告
    python errata_add.py --scan --apply    # 合并簇：保留最早一条+追加再犯行，其余移入 resolved/merged_<日期>/（带 manifest，可回滚）
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(r"C:\ADHD_agent\CodexMemory\errata")
OPEN = ROOT / "open"
RESOLVED = ROOT / "resolved"
LESSONS = ROOT / "LESSONS.md"
REPEAT_LOG = ROOT / "REPEAT_LOG.jsonl"

PEER_THRESHOLD = 0.34    # 新增时与既有 errata 判重
LESSON_THRESHOLD = 0.45  # 新增时被 LESSONS 规则行覆盖判重
MERGE_THRESHOLD = 0.40   # --scan 聚类（单链接）

STOPWORDS = {"2026", "the", "and", "for", "not", "with", "error", "failed", "file"}


def ascii_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9_]{3,}", text.lower()) if t not in STOPWORDS and not t.isdigit()}


def cjk_tokens(text: str) -> set[str]:
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    return {"".join(p) for p in zip(cjk, cjk[1:])}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def containment(small: set[str], big: set[str]) -> float:
    if not small:
        return 0.0
    return len(small & big) / len(small)


def pair_score(a_text: str, b_text: str) -> float:
    """中英分通道比相似度取最高：同一个坑中文报/英文记也要认得出。"""
    aa, ab = ascii_tokens(a_text), ascii_tokens(b_text)
    ca, cb = cjk_tokens(a_text), cjk_tokens(b_text)
    scores = [jaccard(aa | ca, ab | cb)]
    if len(aa) >= 3 and len(ab) >= 3:
        scores.append(jaccard(aa, ab))
        scores.append(containment(aa, ab) * 0.9)  # 候选 ascii 词被既有条目覆盖也算，稍降权
    if len(ca) >= 4 and len(cb) >= 4:
        scores.append(jaccard(ca, cb))
        scores.append(containment(ca, cb) * 0.85)
    return max(scores)


def doc_text(path: Path) -> str:
    """文件名 + 标题行 + 任务/现象/根因行，作为该条目的判重文本。"""
    parts = [path.stem.replace("_", " ")]
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:12]:
            if line.startswith("#") or re.match(r"^- *(现象|根因|任务)", line):
                parts.append(line)
    except OSError:
        pass
    return " ".join(parts)


def lessons_rules() -> list[tuple[str, set[str], set[str]]]:
    rules = []
    if LESSONS.is_file():
        for line in LESSONS.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("- "):
                rules.append((line.strip()[:120], ascii_tokens(line), cjk_tokens(line)))
    return rules


def now_date() -> str:
    return datetime.date.today().isoformat()


def log_repeat(kind: str, key: str, note: str) -> None:
    entry = {"date": now_date(), "kind": kind, "key": key, "note": note[:200]}
    with REPEAT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def cmd_add(args: argparse.Namespace) -> int:
    candidate_text = " ".join(filter(None, [args.title, args.现象 or "", args.根因 or ""]))

    if not args.force_new:
        cand_a, cand_c = ascii_tokens(candidate_text), cjk_tokens(candidate_text)
        best_rule, best_rc = None, 0.0
        for rule_text, ra, rc_ in lessons_rules():
            c = max(containment(cand_a, ra) if cand_a else 0.0,
                    containment(cand_c, rc_) if cand_c else 0.0)
            if c > best_rc:
                best_rule, best_rc = rule_text, c
        if best_rule and best_rc >= LESSON_THRESHOLD:
            log_repeat("lesson", best_rule, args.title)
            print(f"[REPEAT-LESSON] 已知规则的再犯（覆盖度 {best_rc:.2f}），已记 REPEAT_LOG，不新建文件。\n规则: {best_rule}\n-> 本轮后续操作立即改用规则写法。")
            return 0
        best_peer, best_pj = None, 0.0
        for folder in (OPEN, RESOLVED):
            if not folder.exists():
                continue
            for p in folder.rglob("*.md"):
                j = pair_score(candidate_text, doc_text(p))
                if j > best_pj:
                    best_peer, best_pj = p, j
        if best_peer and best_pj >= PEER_THRESHOLD:
            with best_peer.open("a", encoding="utf-8") as f:
                f.write(f"\n- 再犯 {now_date()}：{(args.现象 or args.title)[:150]}\n")
            log_repeat("errata", best_peer.name, args.title)
            print(f"[REPEAT-ERRATA] 与既有条目重复（相似度 {best_pj:.2f}），已在原文件追加再犯行，不新建文件。\n原文件: {best_peer}")
            return 0

    slug = re.sub(r"[^0-9a-zA-Z\u4e00-\u9fff]+", "_", args.title).strip("_")[:60] or "untitled"
    path = OPEN / f"{now_date()}_{slug}.md"
    n = 1
    while path.exists():
        n += 1
        path = OPEN / f"{now_date()}_{slug}_{n}.md"
    lines = [f"# {args.title}", "", f"- 日期：{now_date()}"]
    for key, val in (("任务", args.任务), ("现象", args.现象), ("根因", args.根因), ("处理", args.处理)):
        if val:
            lines.append(f"- {key}：{val}")
    lines.append(f"- 状态：{args.状态}")
    if args.force_new:
        lines.append(f"- 强制新建理由：{args.force_new}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"[NEW] {path}")
    return 0


def cmd_scan(apply: bool) -> int:
    files = sorted(OPEN.glob("*.md"))
    texts = {p: doc_text(p) for p in files}
    used: set[Path] = set()
    clusters: list[list[Path]] = []
    for i, p in enumerate(files):
        if p in used:
            continue
        cluster = [p]
        used.add(p)
        # 只与簇首比（seed-linkage）：防止记了两个坑的桥文件把不同类串成大簇
        for q in files[i + 1:]:
            if q in used:
                continue
            if pair_score(texts[p], texts[q]) >= MERGE_THRESHOLD:
                cluster.append(q)
                used.add(q)
        if len(cluster) > 1:
            clusters.append(cluster)
    dup_count = sum(len(c) - 1 for c in clusters)
    print(f"open 共 {len(files)} 条；重复簇 {len(clusters)} 个，可合并冗余 {dup_count} 条。\n")
    for c in clusters:
        print(f"[簇] 保留 {c[0].name}")
        for q in c[1:]:
            print(f"     合并 {q.name}")
    if not apply:
        print("\n（预览模式。--apply 执行合并：保留簇首，其余追加为再犯行后移入 resolved/merged_<日期>/，带 manifest 可回滚）")
        return 0
    dest = RESOLVED / f"merged_{now_date()}"
    dest.mkdir(parents=True, exist_ok=True)
    manifest = []
    for c in clusters:
        keeper = c[0]
        for q in c[1:]:
            with keeper.open("a", encoding="utf-8") as f:
                f.write(f"\n- 再犯（由 {q.name} 合并，{now_date()}）\n")
            shutil.move(str(q), str(dest / q.name))
            manifest.append({"merged_into": keeper.name, "moved": q.name})
    (dest / "_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n已合并 {len(manifest)} 条 -> {dest}（manifest 可回滚）")
    return 0


def cmd_sweep_lessons(apply: bool) -> int:
    """把内容已被 LESSONS 规则覆盖的 open 条目归档（已蒸馏 = 不该继续躺 open）。"""
    rules = lessons_rules()
    files = sorted(OPEN.glob("*.md"))
    hits: list[tuple[Path, str, float]] = []
    for p in files:
        text = doc_text(p)
        ta, tc = ascii_tokens(text), cjk_tokens(text)
        best_rule, best = None, 0.0
        for rule_text, ra, rc_ in rules:
            c = max(containment(ta, ra) if ta else 0.0,
                    containment(tc, rc_) if tc else 0.0)
            if c > best:
                best_rule, best = rule_text, c
        if best_rule and best >= LESSON_THRESHOLD:
            hits.append((p, best_rule, best))
    print(f"open 共 {len(files)} 条；已被 LESSONS 规则覆盖 {len(hits)} 条。\n")
    for p, rule, score in hits[:40]:
        print(f"  {p.name}  ({score:.2f})  <- {rule[:60]}")
    if len(hits) > 40:
        print(f"  ...另 {len(hits)-40} 条")
    if not apply:
        print("\n（预览模式。--apply 移入 resolved/distilled_<日期>/，带 manifest）")
        return 0
    dest = RESOLVED / f"distilled_{now_date()}"
    dest.mkdir(parents=True, exist_ok=True)
    manifest = [{"moved": p.name, "rule": rule, "score": round(s, 2)} for p, rule, s in hits]
    for p, _, _ in hits:
        shutil.move(str(p), str(dest / p.name))
    (dest / "_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n已归档 {len(hits)} 条 -> {dest}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--title")
    ap.add_argument("--任务")
    ap.add_argument("--现象")
    ap.add_argument("--根因")
    ap.add_argument("--处理")
    ap.add_argument("--状态", default="open")
    ap.add_argument("--force-new", dest="force_new")
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--sweep-lessons", dest="sweep", action="store_true")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    if args.sweep:
        return cmd_sweep_lessons(args.apply)
    if args.scan:
        return cmd_scan(args.apply)
    if not args.title:
        ap.error("--title 必填（或用 --scan / --sweep-lessons）")
    return cmd_add(args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
