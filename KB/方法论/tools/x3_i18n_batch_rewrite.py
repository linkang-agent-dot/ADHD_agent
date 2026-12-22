# -*- coding: utf-8 -*-
r"""X3 i18n：按 key 批量重写 16 语（Text__Text.tsv），物理行编辑、零增删行。

## 为什么要这个（2026-09-22 两次同类需求后固化）
「把某批 key 的 16 语整体换掉」是高频动作（换皮改主题词 / 改文案 / 补空缺语言），
两次都现写脚本 = 浪费且易错。共性要求有三条，都已固化进本工具：

1. **绝不能用 csv.writer 回写**——writer 会把 tsv 里的裸引号重新转义，污染无关行
   （Text__Text.tsv 土耳其语 cell 实测踩过）。本工具按物理行 split/join，其余字节零改动。
2. **列位固定**：`[0]`key `[1]`状态 `[2]`中文修改备份 ·
   `[3]`cn `[4]`en `[5]`sp `[6]`fr `[7]`id `[8]`de `[9]`kr `[10]`zh
   `[11]`ru `[12]`ua `[13]`jp `[14]`it `[15]`pl `[16]`po `[17]`tr `[18]`th
   —— 16 语必须填满，漏填 i18n_leak_audit 直接报 EMPTY block。
3. **写前全断言**：每个 key 恰好命中 1 行；该物理行列数 ≥19（<19 说明 cell 里有真换行，
   物理行被截断，拒绝改）；写完 `git diff --numstat` 必须是 `N N`（纯改、无增删行）。

## 用法
    # plan.json: {"TXT_Xxx": ["中文","English","Español",... 共16个], "TXT_Yyy": [...]}
    python x3_i18n_batch_rewrite.py --tsv <worktree>\gdconfig\tsv\i18n\Text__Text.tsv --plan plan.json
    python x3_i18n_batch_rewrite.py --tsv ... --plan plan.json --apply

    # 只补部分语言（保留其余列）：用 dict 形式，键是语言码
    # {"TXT_Xxx": {"cn": "新中文", "en": "New English"}}

## 配套
- 改完必跑：`skills\x3-translation-automatic\scripts\i18n_leak_audit.py --tsv <同一文件> --prefix <本次key前缀>`
  ⚠️ worktree 里**不能用 `--changed`**（它跑在主仓上，会审到别人的在途改动）。
- 判「要不要连配置 CN 源一起改」：把 key 拿去 grep 三处——
  `tsv/i18n/LocalLanguage__配置.tsv` / `tsv/i18n/CoderTID__CoderTID.tsv` / 对应配置表的文本列。
  三处都没有 = 该 key 只活在 Text 表（直改即可，扫描不会刷回）；
  命中任一处 = 那里才是 CN 源，必须一起改，否则下次 CompositeI18n 扫描把旧词刷回来。
"""
import argparse
import io
import json
import sys

LANG_COLS = {
    "cn": 3, "en": 4, "sp": 5, "fr": 6, "id": 7, "de": 8, "kr": 9, "zh": 10,
    "ru": 11, "ua": 12, "jp": 13, "it": 14, "pl": 15, "po": 16, "tr": 17, "th": 18,
}
ORDER = ["cn", "en", "sp", "fr", "id", "de", "kr", "zh", "ru", "ua", "jp", "it", "pl", "po", "tr", "th"]
MIN_COLS = 19


def normalize(vals):
    """list(16) -> {列号: 值}；dict(语言码) -> {列号: 值}"""
    if isinstance(vals, dict):
        out = {}
        for k, v in vals.items():
            if k not in LANG_COLS:
                raise ValueError("未知语言码 %r（合法：%s）" % (k, ",".join(ORDER)))
            out[LANG_COLS[k]] = v
        return out
    if len(vals) != len(ORDER):
        raise ValueError("list 形式必须给满 %d 个语言（按 %s 顺序），收到 %d 个"
                         % (len(ORDER), "/".join(ORDER), len(vals)))
    return {LANG_COLS[ORDER[i]]: vals[i] for i in range(len(ORDER))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", required=True, help="Text__Text.tsv 的完整路径（建议指 worktree，别指主仓）")
    ap.add_argument("--plan", required=True, help="JSON：{key: [16语] 或 {语言码: 值}}")
    ap.add_argument("--apply", action="store_true", help="不加就是 dry-run")
    args = ap.parse_args()

    plan_raw = json.load(io.open(args.plan, encoding="utf-8"))
    plan = {}
    for key, vals in plan_raw.items():
        try:
            plan[key] = normalize(vals)
        except ValueError as e:
            print("[FAIL] %s: %s" % (key, e))
            return 1

    raw = io.open(args.tsv, encoding="utf-8", newline="").read()
    lines = raw.split("\n")

    hits = {}
    for i, line in enumerate(lines):
        if not line:
            continue
        k = line.split("\t", 1)[0].strip()
        if k in plan:
            hits.setdefault(k, []).append(i)

    bad = []
    for key in plan:
        n = len(hits.get(key, []))
        if n != 1:
            bad.append("%s 命中 %d 行（应为 1）" % (key, n))
    if bad:
        print("[FAIL] " + " / ".join(bad))
        return 1

    changed = 0
    for key, colmap in plan.items():
        i = hits[key][0]
        cols = lines[i].split("\t")
        if len(cols) < MIN_COLS:
            print("[FAIL] %s 物理行只有 %d 列（<%d，疑 cell 内含真换行被截断），拒绝改"
                  % (key, len(cols), MIN_COLS))
            return 1
        old_cn = cols[LANG_COLS["cn"]]
        for col, val in colmap.items():
            cols[col] = val
        lines[i] = "\t".join(cols)
        changed += 1
        print("  %-38s %s -> %s" % (key, old_cn[:22], cols[LANG_COLS["cn"]][:32]))

    print("共改 %d 行（应为 %d）" % (changed, len(plan)))
    if args.apply:
        io.open(args.tsv, "w", encoding="utf-8", newline="").write("\n".join(lines))
        print("[OK] 已写盘 —— 接着必跑 i18n_leak_audit（--prefix 限定本次 key），"
              "并确认 git diff --numstat 是 `%d %d`" % (changed, changed))
    else:
        print("[dry-run] 未写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
