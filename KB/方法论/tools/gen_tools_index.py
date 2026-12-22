# -*- coding: utf-8 -*-
"""tools 目录工具索引生成器：扫描 tools/*.py 的 docstring 首段，生成 _工具索引.md。

**为什么要有它（2026-09-08 教训）**：此前 tools 的说明是**手写在 `_索引_方法论.md` 里的**，
而那个文件开头就写着「自动生成，别手改」—— `gen_moc.py` 只索引 .md 且**全量覆盖**，
所以任何人下次跑 gen_moc.py 都会静默抹掉那段手写的工具说明（2026-09-08 已实际发生一次，
且因未提交而无法用 git 找回）。
正确姿势＝工具说明落成 tools 目录下的**真 .md 文件**（本文件产出的 `_工具索引.md`），
gen_moc.py 会把它当普通笔记索引进去，永不覆盖。

用法：  python C:\\ADHD_agent\\KB\\方法论\\tools\\gen_tools_index.py
       之后跑一次 python C:\\ADHD_agent\\skills\\kb-maintenance\\gen_moc.py 让索引挂上
重跑即全量重建（幂等）。给工具加/改说明＝改那个 .py 的 docstring，不要手改 _工具索引.md。
"""
import ast
import datetime
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

TOOLS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(TOOLS, "_工具索引.md")
TODAY = datetime.date.today().isoformat()


def first_para(doc):
    """取 docstring 的首段（到第一个空行为止），压成一行"""
    if not doc:
        return ""
    lines = []
    for ln in doc.strip().splitlines():
        if not ln.strip():
            break
        lines.append(ln.strip())
    return " ".join(lines)


def main():
    rows = []
    for fn in sorted(os.listdir(TOOLS)):
        if not fn.endswith(".py") or fn.startswith("gen_tools_index"):
            continue
        path = os.path.join(TOOLS, fn)
        try:
            with open(path, encoding="utf-8") as f:
                doc = ast.get_docstring(ast.parse(f.read()))
        except (SyntaxError, UnicodeDecodeError) as e:
            doc = "（解析失败：%s）" % type(e).__name__
        rows.append((fn, first_para(doc)))

    lines = [
        "---",
        "tags: [kind/方法论, domain/工具, proj/通用, year/%s]" % TODAY[:7],
        "updated: %s" % TODAY,
        "note: 自动生成，改说明请改对应 .py 的 docstring 首段，再跑 gen_tools_index.py",
        "---",
        "",
        "# 工具索引 · KB\\方法论\\tools",
        "",
        "> 共 %d 个工具 ｜ 返回 [[方法论/_索引_方法论|索引：方法论]]" % len(rows),
        ">",
        "> ⚠️ **别把工具说明手写进 `_索引_方法论.md`** —— 那个文件由 `gen_moc.py` **全量覆盖**，",
        "> 手写内容会被静默抹掉（2026-09-08 已实际丢过一次）。说明写在各 .py 的 docstring 里，",
        "> 跑 `python gen_tools_index.py` 落到本文件。",
        "",
    ]
    no_doc = []
    for fn, desc in rows:
        if desc:
            lines.append("- **`%s`** —— %s" % (fn, desc))
        else:
            no_doc.append(fn)
            lines.append("- `%s` —— ⚠️ 无 docstring，待补" % fn)
    lines.append("")
    if no_doc:
        lines.append("## 待补 docstring（%d 个）" % len(no_doc))
        lines.append("")
        lines.append("下次动到这些工具时，顺手在文件头加一段 docstring 首段说明「干什么用、什么时候用」：")
        lines.append("")
        for fn in no_doc:
            lines.append("- `%s`" % fn)
        lines.append("")

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("write %s（%d 个工具，其中 %d 个缺 docstring）" % (OUT, len(rows), len(no_doc)))


if __name__ == "__main__":
    main()
