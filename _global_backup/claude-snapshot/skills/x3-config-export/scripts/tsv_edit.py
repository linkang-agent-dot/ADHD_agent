# -*- coding: utf-8 -*-
"""X3 配置 tsv 安全编辑器（导表已迁 tsv，直接改 tsv 不碰 xlsx）。

用法:
  # 改单元格(可多行同改)，改前断言旧值，命中数必须等于id数
  python tsv_edit.py set  --file tsv/Pack__ChainPack.tsv --id 647 --col 2 --old 1 --new 0
  python tsv_edit.py set  --file tsv/Pack__Pack.tsv --id 210917,210918,210919 --col 12 --old 1 --new 0

  # 从管道列表(a|b|c)里移除若干 ID，可一次处理多列
  python tsv_edit.py remove --file tsv/ActvOnline__ActvOnline.tsv --id 100595 --cols 49,50 --ids 210917,210918,210919

  # 克隆整行改几列后插在锚点后（新增活动/礼包/奖励组，替代每次现写脚本）
  python tsv_edit.py clonerow --file tsv/Pack__Pack.tsv --from 800015 --new-id 800025 \
      --after 800024 --set 2=周年每日礼包W2-第1日 --set 13=40523

  # 只看不写
  python tsv_edit.py set ... --dry-run
  # 打印某行全字段(带索引)，定位列号用
  python tsv_edit.py show --file tsv/Pack__Pack.tsv --id 210917 [--max 32]

约束:
  - 默认 repo = C:\\x3-project\\gdconfig\\tsv（老仓 C:\\x3\\gdconfig 已禁用），--file 相对该目录解析
  - 保 LF（Windows 下 newline='' 写，不被翻成 CRLF）
  - **绝不修改 xlsx**：tsv 是导表唯一数据源，改 xlsx 反而会被重生成覆盖
  - 任何断言失败立即退出、不写盘
"""
from __future__ import annotations
import argparse, sys, os
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DEFAULT_REPO = Path(r"C:\x3-project\gdconfig\tsv")  # 2026-09-22: 老仓 C:\x3\gdconfig 已禁用，真源=x3-project 子树 tsv/


def resolve(repo: Path, file: str) -> Path:
    p = Path(file)
    if not p.is_absolute():
        p = repo / file
    if not p.exists():
        sys.exit(f"[错误] 文件不存在: {p}")
    return p


def load(path: Path) -> list[str]:
    with open(path, encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def save(path: Path, lines: list[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def cmd_show(args, repo):
    path = resolve(repo, args.file)
    ids = set(args.id.split(",")) if args.id else None
    for ln in load(path):
        f = ln.split("\t")
        if f and (ids is None or f[0] in ids):
            print(" ".join(f"[{i}]{v!r}" for i, v in enumerate(f[: args.max])))


def cmd_set(args, repo):
    path = resolve(repo, args.file)
    ids = args.id.split(",")
    lines = load(path)
    changed, hit_ids = [], set()
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if f and f[0] in ids:
            if args.col >= len(f):
                sys.exit(f"[错误] 行{f[0]} 只有{len(f)}字段，无 col {args.col}")
            cur = f[args.col]
            if cur != args.old:
                sys.exit(f"[断言失败] 行{f[0]} field[{args.col}] 期望旧值{args.old!r} 实际{cur!r}（未写盘）")
            hit_ids.add(f[0])
            changed.append((f[0], args.col, cur, args.new))
            f[args.col] = args.new
            lines[i] = "\t".join(f)
    missing = set(ids) - hit_ids
    if missing:
        sys.exit(f"[断言失败] 这些ID没找到: {sorted(missing)}（未写盘）")
    for rid, col, old, new in changed:
        print(f"  行{rid} field[{col}] {old} -> {new}")
    if args.dry_run:
        print(f"[dry-run] 命中{len(changed)}处，未写盘")
        return
    save(path, lines)
    print(f"[OK] {path.name} 改了{len(changed)}处")


def cmd_remove(args, repo):
    path = resolve(repo, args.file)
    cols = [int(c) for c in args.cols.split(",")]
    rm = set(args.ids.split(","))
    rid = args.id
    lines = load(path)
    hit = 0
    summary = []
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if f and f[0] == rid:
            for col in cols:
                if col >= len(f):
                    sys.exit(f"[错误] 行{rid} 无 col {col}")
                parts = f[col].split("|")
                kept = [p for p in parts if p not in rm]
                removed = len(parts) - len(kept)
                if removed != len(rm):
                    sys.exit(f"[断言失败] 行{rid} field[{col}] 实删{removed} 期望{len(rm)}（部分ID不在列表里，未写盘）")
                f[col] = "|".join(kept)
                summary.append((col, removed))
            lines[i] = "\t".join(f)
            hit += 1
    if hit != 1:
        sys.exit(f"[断言失败] 行{rid} 命中{hit} 期望1（未写盘）")
    for col, removed in summary:
        print(f"  行{rid} field[{col}] 移除{removed}个ID")
    if args.dry_run:
        print("[dry-run] 未写盘")
        return
    save(path, lines)
    print(f"[OK] {path.name} 行{rid} 已移除")


def cmd_add(args, repo):
    path = resolve(repo, args.file)
    cols = [int(c) for c in args.cols.split(",")]
    ins = args.ids.split(",")
    rid, after = args.id, args.after
    lines = load(path)
    hit = 0
    summary = []
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if f and f[0] == rid:
            for col in cols:
                if col >= len(f):
                    sys.exit(f"[错误] 行{rid} 无 col {col}")
                parts = f[col].split("|")
                for x in ins:
                    if x in parts:
                        sys.exit(f"[断言失败] 行{rid} field[{col}] 已含 {x}，勿重复加（未写盘）")
                if after not in parts:
                    sys.exit(f"[断言失败] 行{rid} field[{col}] 找不到锚点 {after}（未写盘）")
                pos = parts.index(after) + 1
                parts[pos:pos] = ins
                f[col] = "|".join(parts)
                summary.append((col, after))
            lines[i] = "\t".join(f)
            hit += 1
    if hit != 1:
        sys.exit(f"[断言失败] 行{rid} 命中{hit} 期望1（未写盘）")
    for col, after in summary:
        print(f"  行{rid} field[{col}] 在 {after} 后插入 {ins}")
    if args.dry_run:
        print("[dry-run] 未写盘")
        return
    save(path, lines)
    print(f"[OK] {path.name} 行{rid} 已插入")


def cmd_delrow(args, repo):
    """整行删除（如下架兑换条目）。断言每个ID恰好命中1行，先 --dry-run 看清。"""
    path = resolve(repo, args.file)
    kill = args.id.split(",")
    lines = load(path)
    hits = {k: [] for k in kill}
    for i, ln in enumerate(lines):
        first = ln.split("\t", 1)[0]
        if first in hits:
            hits[first].append(i)
    bad = {k: len(v) for k, v in hits.items() if len(v) != 1}
    if bad:
        sys.exit(f"[断言失败] 这些ID命中数≠1: {bad}（未写盘）")
    drop = {v[0] for v in hits.values()}
    for i in sorted(drop):
        print(f"  删行: {lines[i][:120]}")
    if args.dry_run:
        print(f"[dry-run] 将删{len(drop)}行，未写盘")
        return
    save(path, [ln for i, ln in enumerate(lines) if i not in drop])
    print(f"[OK] {path.name} 删了{len(drop)}行")


def cmd_clonerow(args, repo):
    """克隆一整行 → 改指定列 → 插在锚点行之后（新增活动/礼包/奖励组用）。

    为什么要它：X3 新增整行到处都是（克隆一期活动 = AO + ActvPack + Pack + Reward + Text 五张表），
    以前每次现写脚本。手写最容易踩的三件事本命令都替你挡了：
      ① 列数必须跟模板行一模一样（pad 少了/多了导表报错或 gate mismatch）→ 克隆保证一致
      ② 不能用 csv.writer 回写（会把 tsv 里的裸引号重新转义，污染无关行，Text 表实测踩过）→ 纯物理行操作
      ③ 新 ID 必须先确认没被占 → 写前断言

    例（周年每日礼包 W2，2026-09-01）：
      tsv_edit.py clonerow --file tsv/Pack__Pack.tsv --from 800015 --new-id 800025 \
          --after 800024 --set 2=周年每日礼包W2-第1日 --set 13=40523
      # 首列不是 ID 的表（如 Reward 的 col1=RewardID）：--id-col 指定首列写哪个值即可，
      # 其余列照常用 --set 覆盖：--from 16104107 --new-id 16104370 --set 1=40523 --set 3=1214 --set 5=10 --set 14=16104370
    """
    path = resolve(repo, args.file)
    lines = load(path)

    src_hits = [i for i, ln in enumerate(lines) if ln.split("\t", 1)[0] == args.src]
    if len(src_hits) != 1:
        sys.exit(f"[断言失败] 模板行 {args.src} 命中 {len(src_hits)} 行，期望 1（未写盘）")
    anchor = args.after or args.src
    anc_hits = [i for i, ln in enumerate(lines) if ln.split("\t", 1)[0] == anchor]
    if len(anc_hits) != 1:
        sys.exit(f"[断言失败] 锚点行 {anchor} 命中 {len(anc_hits)} 行，期望 1（未写盘）")

    exist = {ln.split("\t", 1)[0] for ln in lines}
    if args.new_id in exist:
        sys.exit(f"[断言失败] 新ID {args.new_id} 已存在（未写盘）")

    fields = lines[src_hits[0]].split("\t")
    fields[0] = args.new_id
    for pair in (args.set or []):
        if "=" not in pair:
            sys.exit(f"[错误] --set 要写成 列号=值，收到: {pair}")
        col, val = pair.split("=", 1)
        col = int(col)
        if col >= len(fields):
            sys.exit(f"[断言失败] 列号 {col} 超出模板行宽度 {len(fields)}（未写盘）")
        fields[col] = val
    newline = "\t".join(fields)

    print(f"  模板 {args.src} ({len(fields)} 列) → 新行 {args.new_id}，插在 {anchor} 之后")
    print(f"  {newline[:160]}")
    if args.dry_run:
        print("[dry-run] 未写盘")
        return
    lines.insert(anc_hits[0] + 1, newline)
    save(path, lines)
    print(f"[OK] {path.name} 已插入 1 行（列数与模板一致={len(fields)}）")


def main():
    ap = argparse.ArgumentParser(description="X3 tsv 安全编辑器")
    ap.add_argument("--repo", default=str(DEFAULT_REPO))
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("show", help="打印行全字段带索引")
    s.add_argument("--file", required=True); s.add_argument("--id", default=None)
    s.add_argument("--max", type=int, default=32)

    s = sub.add_parser("set", help="改单元格(断言旧值)")
    s.add_argument("--file", required=True); s.add_argument("--id", required=True)
    s.add_argument("--col", type=int, required=True)
    s.add_argument("--old", required=True); s.add_argument("--new", required=True)
    s.add_argument("--dry-run", action="store_true")

    s = sub.add_parser("remove", help="从管道列表移除ID")
    s.add_argument("--file", required=True); s.add_argument("--id", required=True)
    s.add_argument("--cols", required=True); s.add_argument("--ids", required=True)
    s.add_argument("--dry-run", action="store_true")

    s = sub.add_parser("add", help="往管道列表锚点ID后插入ID（remove 的逆操作）")
    s.add_argument("--file", required=True); s.add_argument("--id", required=True)
    s.add_argument("--cols", required=True); s.add_argument("--ids", required=True)
    s.add_argument("--after", required=True, help="插在这个锚点ID之后")
    s.add_argument("--dry-run", action="store_true")

    s = sub.add_parser("delrow", help="整行删除(断言每ID恰好命中1行)")
    s.add_argument("--file", required=True); s.add_argument("--id", required=True)
    s.add_argument("--dry-run", action="store_true")

    s = sub.add_parser("clonerow", help="克隆整行改指定列后插在锚点后(新增活动/礼包/奖励组)")
    s.add_argument("--file", required=True)
    s.add_argument("--from", dest="src", required=True, help="模板行的首列值")
    s.add_argument("--new-id", required=True, help="新行首列值(写前断言未被占用)")
    s.add_argument("--after", default=None, help="插在这个锚点行之后，默认=模板行")
    s.add_argument("--set", action="append", metavar="COL=VAL", help="覆盖某列，可重复")
    s.add_argument("--dry-run", action="store_true")

    args = ap.parse_args()
    repo = Path(args.repo)
    {"show": cmd_show, "set": cmd_set, "remove": cmd_remove, "add": cmd_add,
     "delrow": cmd_delrow, "clonerow": cmd_clonerow}[args.cmd](args, repo)


if __name__ == "__main__":
    main()
