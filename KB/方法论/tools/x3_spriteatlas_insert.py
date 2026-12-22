# -*- coding: utf-8 -*-
"""往 Unity .spriteatlas 的三个列表块里各插一行（按唯一锚点行定位），不需要 Unity、不需要工作区。

背景（2026-09-08 实证）：sprite 要在界面上出图，除了 ① 图片入库 ② tableResInfo/Display_*.asset 注册 DK，
还有**第三处**必须做：③ 注册进 .spriteatlas。漏 ③ 的症状是「DK 校验绿、路径也对，界面就是不出图」，零报错。
一张 sprite 在 spriteatlas 里要出现在 3 个块：
  - `    - <guid>: 21300000`                              （guid→fileID 映射）
  - `  - {fileID: 21300000, guid: <guid>, type: 3}`        （packedSprites）
  - `  - <spriteName>`                                    （名字列表）

用法:
  python x3_spriteatlas_insert.py <infile> <outfile> <spec.json>
  spec: [{"anchor": "<锚点行完整内容>", "insert": "<要插入的行完整内容>"}, ...]

安全约束（任一不满足立即退出、不写盘）：
  - 每个 anchor 必须在文件中**恰好出现 1 次**
  - insert 行必须**原本不存在**（防重复注册）
  - 保留原文件换行风格（CRLF/LF 原样）

配合「零接触 plumbing 提交法」（见 memory workflow_x3_protected_branch_mr）可在**磁盘满、建不了 worktree**时
直接把改动提到任意分支：git show <ref>:<path> 取基线 → 本脚本改 → git hash-object -w → update-index → commit-tree → push。

☠ 验真姿势：生成的 blob 用 `git hash-object` 比对「已实机验证过的那份」的 blob 哈希，一致即逐字节正确。
"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
inf, outf, specf = sys.argv[1:4]
spec = json.load(open(specf, encoding="utf-8"))
with open(inf, "r", encoding="utf-8", newline="") as f:
    raw = f.read()
nl = "\r\n" if "\r\n" in raw else "\n"
lines = raw.split(nl)
for s in spec:
    a, ins = s["anchor"], s["insert"]
    hits = [i for i, l in enumerate(lines) if l == a]
    if len(hits) != 1:
        sys.exit(f"[FAIL] 锚点命中 {len(hits)} 次(必须1): {a!r}")
    if any(l == ins for l in lines):
        sys.exit(f"[FAIL] 插入行已存在: {ins!r}")
    lines.insert(hits[0] + 1, ins)
    print(f"  [OK] 行{hits[0]+1} 后插入: {ins.strip()}")
with open(outf, "w", encoding="utf-8", newline="") as f:
    f.write(nl.join(lines))
print(f"[DONE] {outf}  ({len(lines)} 行, 换行={'CRLF' if nl=='\r\n' else 'LF'})")
