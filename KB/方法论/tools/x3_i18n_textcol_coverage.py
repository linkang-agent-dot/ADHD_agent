# -*- coding: utf-8 -*-
"""x3_i18n_textcol_coverage.py -- 查「配置表文本列」的 i18n 覆盖率：填了单元格但玩家看不到的有多少

背景（2026-09-09 周年表情 ObtainTips 实证）：
X3 的文本列（row4 标 TXT_ 的列，如 Item.ObtainTips / Pack.Name / ActvOnline.ActvName）
**单元格内容不进客户端** —— 运行时写死拼 `TXT_{表}_{字段}_{行ID}` 去 i18n 取值
（见 client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs）。
⇒ i18n 里没有那个 key，玩家看到的就是**空白**，tsv 里写什么都不显示。

这不是个例：实测 Item.ObtainTips 有 812 个道具填了单元格，其中 194 个(24%)缺 key。
所以「某条文案对不对」必须查两层，别只看 tsv（详见 memory reference_x3_i18n_workflow）。

用法：
  # 查 Item 表的 ObtainTips 列
  python x3_i18n_textcol_coverage.py --table Item --col ObtainTips
  # 查别的表/列；--repo 指 worktree；--branch 指分支(默认读工作区文件)
  python x3_i18n_textcol_coverage.py --table Pack --col Name --branch origin/qa
  # 只列缺 key 的 ID（便于开单/批量补）
  python x3_i18n_textcol_coverage.py --table Item --col ObtainTips --list-missing

  # ★按 ChainPack 限定范围（改/新增链式礼包某一档时必跑，见下「按链逐档查漏」）
  python x3_i18n_textcol_coverage.py --table Pack --col Name --chain 463,711,855
  # 或直接给一批 ID
  python x3_i18n_textcol_coverage.py --table Pack --col Name --ids 207130,211120,231612

☠ 注意
  - i18n 首列可能是**合并 key**（`TXT_A|TXT_B|TXT_C`，扫描器合并同值 key 的机制），
    所以必须按 `|` 拆开 + 全文正则兜底，只做 `==` 比较会大面积漏判为"缺 key"。
  - Text 表存在**裸换行多行 cell**，按物理行解析会截断；本脚本对 i18n 侧用正则全文扫，不受影响。
  - 覆盖率低**不一定是 bug**：有些列可能本就不打算显示。判据是「这批道具该不该有获取途径提示」，
    要跟策划确认，别自动当漏配去补。
★ **按链逐档查漏（`--chain`，2026-09-10 周年 $99.99 档实证）**
  全表跑 `--table Pack --col Name` 会报出上百个历史缺口，噪音大到看不见本次的；
  而**只查用户点名的那几个 ID 会漏**：周年那批新增档，用户只点了 3 个付费档
  (`207130`/`211120`/`231612`)，按 ChainPack 的 `PackList` 逐档对照才发现
  **每条链新增的其实是两档** —— 付费档旁边各有一个配套免费档
  (`207131`/`211121`/`231613`)，一样缺 key、上线显示空白。
  X3 的链是「付费档 + 免费档」交替排布的（`活动礼包N` / `免费礼包` 相间），
  **新增一个付费档几乎必然连带一个免费档** ⇒ 改链就按 `--chain` 整条扫，别按 ID 点查。
  免费档补名零翻译风险：新 key 并进现有 `cn=免费礼包` 行，或逐字抄同链兄弟档的 16 语。

  - ⚠️ 补 key 前**先审 tsv 文案是否玩家向**：无 key 期间没人管文案质量，
    内部术语（期次/挂载关系/Lv）和错字会长期潜伏，一补 key 就直接顶到玩家脸上。
"""
import argparse
import csv
import io
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
DEFAULT_REPO = RR.DEFAULT_REPO   # 2026-09-23 从禁用老仓切到 x3-project


def load(repo, branch, rel):
    # repo 须是 RR.resolve 过的仓根；rel 统一成 gdconfig/tsv/...（嵌套老仓 checkout 坑：git 必须在仓根跑）
    rel = RR.to_rel(rel)
    if branch:
        r = subprocess.run(["git", "show", "%s:%s" % (branch, rel)], cwd=repo,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            sys.exit("读不到 %s:%s -> %s" % (branch, rel, r.stderr[:200]))
        return r.stdout
    p = os.path.join(repo, rel)
    if not os.path.exists(p):
        sys.exit("文件不存在: " + p)
    return io.open(p, encoding="utf-8", newline="").read()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", required=True, help="表名，如 Item / Pack / ActvOnline")
    ap.add_argument("--col", required=True, help="文本列的英文字段名，如 ObtainTips / Name")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--branch", default="", help="留空=读工作区文件；或 origin/dev_festival")
    ap.add_argument("--sheet", default="", help="子页签名，默认与表名同名")
    ap.add_argument("--list-missing", action="store_true", help="列出缺 key 的全部 ID")
    ap.add_argument("--header-row", type=int, default=6, help="英文字段名所在行(1-based)，默认6")
    ap.add_argument("--chain", default="",
                    help="限定 ChainPack ID（逗号分隔）：只查这些链 PackList 里的档。"
                         "仅 --table Pack 有意义，是「改链式礼包必跑」的正确范围")
    ap.add_argument("--ids", default="", help="限定行 ID（逗号分隔）")
    a = ap.parse_args()

    a.repo = RR.resolve(a.repo)
    sheet = a.sheet or a.table
    rel = "tsv/%s__%s.tsv" % (a.table, sheet)
    rows = list(csv.reader(io.StringIO(load(a.repo, a.branch, rel)), delimiter="\t"))
    hdr = rows[a.header_row - 1]
    if a.col not in hdr:
        sys.exit("列 %s 不在表头。可用列: %s" % (a.col, [c for c in hdr if c][:30]))
    ci, ii = hdr.index(a.col), 0

    filled = [(x[ii], x[ci]) for x in rows[a.header_row:]
              if len(x) > ci and x[ii] and x[ci].strip()]

    # 范围限定：--chain 展开成该链 PackList 的全部档（这才是改链时该看的范围）
    scope, scope_desc = None, "全表"
    if a.chain:
        chains = [c.strip() for c in a.chain.split(",") if c.strip()]
        crows = list(csv.reader(io.StringIO(
            load(a.repo, a.branch, "tsv/Pack__ChainPack.tsv")), delimiter="\t"))
        chdr = crows[a.header_row - 1]
        cl = chdr.index("PackList")
        scope, hit = set(), []
        for r in crows[a.header_row:]:
            if r and r[0] in chains and len(r) > cl:
                mem = [x for x in r[cl].split("|") if x]
                scope.update(mem)
                hit.append("%s(%d档)" % (r[0], len(mem)))
        missed = [c for c in chains if not any(h.startswith(c + "(") for h in hit)]
        if missed:
            sys.exit("ChainPack 不存在: %s" % missed)
        scope_desc = "ChainPack " + " ".join(hit)
    if a.ids:
        ids = {x.strip() for x in a.ids.split(",") if x.strip()}
        scope = ids if scope is None else (scope & ids)
        scope_desc = (scope_desc + " ∩ " if a.chain else "") + "指定 %d 个 ID" % len(ids)
    if scope is not None:
        # 落在范围内但连单元格都空的档，也要报出来（空单元格 = 连中文都没填，更严重）
        blank = [x[ii] for x in rows[a.header_row:]
                 if len(x) > ci and x[ii] in scope and not x[ci].strip()]
        filled = [(i, t_) for i, t_ in filled if i in scope]
        if blank:
            print("⚠️ 范围内有 %d 个档连单元格都是空的（比缺 key 更早一层）: %s\n"
                  % (len(blank), ",".join(blank[:20])))

    raw = load(a.repo, a.branch, "tsv/i18n/Text__Text.tsv")
    prefix = "TXT_%s_%s_" % (a.table, a.col)
    keys = set(re.findall(re.escape(prefix) + r"\d+", raw))

    missing = [(i, t) for i, t in filled if (prefix + i) not in keys]
    print("表.列          : %s.%s   (i18n key 前缀 %s)" % (a.table, a.col, prefix))
    print("分支           : %s" % (a.branch or "工作区"))
    print("范围           : %s" % scope_desc)
    print("填了单元格     : %d 个" % len(filled))
    print("i18n 有 key    : %d 个" % len(keys))
    print("❌ 缺 key(空白) : %d 个  (%.1f%%)"
          % (len(missing), 100.0 * len(missing) / len(filled) if filled else 0))

    show = missing if a.list_missing else missing[:15]
    if show:
        print("\n缺 key 明细%s:" % ("" if a.list_missing else "（前 15 个，--list-missing 看全部）"))
        for i, t in show:
            print("   %-10s %s" % (i, t[:56]))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
