# -*- coding: utf-8 -*-
"""X3 扣道具热更表 DebtRecycle：从名单 CSV 生成新批次行，追加到 tsv（2026-09-28 周年勋章多补钻石追回固化）。

用法：
  python x3_debt_recycle_batch.py --tsv <DebtRecycle__DebtRecycle.tsv> --csv <名单.csv> \
      --uid-col 玩家UID --server-col 服务器 --val-col 扣回钻石(余额×75) --item 1002 [--arg1 0] [--version N] [--out <新tsv>]
规则（见表头注释 + server DebtRecycleMeta）：
  - VersionID 必须 > 表内现有最大值（玩家水印按版本号，<= 水印的行不会再入账）；不给就自动 max+1
  - 行 ID 接表内最大 ID 顺延；AssetList 用 tsv 的 CSV 引号格式 "[{""ID"":x,""Val"":n,""Arg1"":0}]"
  - 同一 uid 只能一行（多道具请在 CSV 里合并；本脚本只做单道具）；Val<=0 的行跳过
  - 保持原文件字节不动，只在末尾追加（LF）
☠ 用户 2026-10-26 定：Val 必须先按玩家当前余额封顶（min(应扣, 余额)），不许扣成欠账；封顶工具见 KB\产出-数据分析\X3_万圣_勋章回收多发_20261026\cap_by_balance.py。
生效：登录时入账 → 先扣现有库存 → 不足部分挂欠账从后续到账扣。热更后群里 @ 服务器执行。
"""
import argparse, csv, io, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--tsv", required=True); ap.add_argument("--csv", required=True)
ap.add_argument("--uid-col", required=True); ap.add_argument("--server-col", required=True)
ap.add_argument("--val-col", required=True); ap.add_argument("--item", type=int, required=True)
ap.add_argument("--arg1", type=int, default=0); ap.add_argument("--version", type=int)
ap.add_argument("--out"); a = ap.parse_args()

orig = io.open(a.tsv, "rb").read()
if b"\r\n" in orig: sys.exit("tsv 含 CRLF，拒绝写入")
if not orig.endswith(b"\n"): orig += b"\n"
data = [l.split(b"\t") for l in orig.split(b"\n") if re.match(rb"^\d{5,}\t", l)]
max_id = max(int(r[0]) for r in data); max_ver = max(int(r[4]) for r in data if r[4].strip().isdigit())
ver = a.version or max_ver + 1
if ver <= max_ver: sys.exit(f"VersionID {ver} 必须 > 现有最大 {max_ver}")
rows = list(csv.DictReader(io.open(a.csv, encoding="utf-8-sig")))
seen, out, total = set(), [], 0
for r in rows:
    uid, sid, val = r[a.uid_col].strip(), r[a.server_col].strip(), int(float(r[a.val_col]))
    if val <= 0: continue
    if uid in seen: sys.exit(f"uid 重复: {uid}")
    seen.add(uid); max_id += 1; total += val
    out.append(f'{max_id}\t{uid}\t{sid}\t"[{{""ID"":{a.item},""Val"":{val},""Arg1"":{a.arg1}}}]"\t{ver}')
io.open(a.out or a.tsv, "wb").write(orig + ("\n".join(out) + "\n").encode())
print(f"追加 {len(out)} 行  VersionID={ver}  ID {max_id-len(out)+1}~{max_id}  道具{a.item} 合计 {total}")
