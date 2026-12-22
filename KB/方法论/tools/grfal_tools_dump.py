# -*- coding: utf-8 -*-
"""grfal_tools_dump.py — 查 GRFal 线上工具清单/参数真值（唯一可信源）

为什么要这个脚本：
  - `call_grfal.py --list-tools` 是脚本里**硬编码的 36 个死列表**，不查线上。
  - `grfal-api/references/tool_catalog.md` 只记 53 个，线上实有 154 个（2026-08-26 实测），
    且已记条目的参数也过期（例：video_remove_background 文档只写 video_path，实际还有
    model / export_platform / export_quality / key_color / keep_soft）。
  => 任何「GRFal 有没有 X 工具 / X 工具收哪些参数」的问题，先跑这个，别信本地 md。

用法：
  python grfal_tools_dump.py                                     # 列全部工具名
  python grfal_tools_dump.py video_remove_background chroma_key   # 打指定工具完整 schema
  python grfal_tools_dump.py --grep 色键                          # 按名字/描述搜
  python grfal_tools_dump.py --missing
  python grfal_tools_dump.py --audit-docs   # 扫技能文档的 --tool/--file 用法跟线上对账                           # 列「线上有、tool_catalog.md 没记」的

拿不到 enum 时的补招：schema 里 model/mode 这类字段常**不带 enum**。
  用非法值调一次，服务端错误消息会把可选值全列出来，例：
    call_grfal.py --tool video_remove_background \
      --params '{"video_path":"https://example.com/x.mp4","model":"__probe__"}'
    -> "抠像模型不支持 '__probe__'。可选值: veed / veed_fast / bria / pixelcut / birefnet / ben / chroma"
"""
import importlib.util
import io
import json
import os
import re
import ssl
import sys
import urllib.request

HOME = os.path.expanduser("~")
CALL_GRFAL = os.path.join(HOME, ".claude", "skills", "grfal-api", "scripts", "call_grfal.py")
CATALOG = os.path.join(HOME, ".claude", "skills", "grfal-api", "references", "tool_catalog.md")


def fetch_tools():
    spec = importlib.util.spec_from_file_location("cg", CALL_GRFAL)
    cg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cg)
    base = cg.get_base_url(None)
    tok = cg.get_bearer_token(None, base_url=base, insecure=True, auth_interactive=False)
    req = urllib.request.Request(
        base.rstrip("/") + "/api/tools",
        headers={"Authorization": "Bearer " + tok},
    )
    raw = urllib.request.urlopen(
        req, timeout=60, context=ssl._create_unverified_context()
    ).read()
    return json.loads(raw.decode("utf-8", "replace"))["tools"]


SKILL_ROOTS = [
    os.path.join(HOME, ".claude", "skills"),
    r"C:/ADHD_agent/.cursor/skills",
]
_TOOL_RE = re.compile(r"--tool\s+([A-Za-z_][A-Za-z0-9_]*)")
_FILE_RE = re.compile(r"--file\s+\"?([A-Za-z_][A-Za-z0-9_]*)=")


def audit_docs(tools):
    """扫 skill 文档里的 --tool / --file 用法，跟线上 schema 对账。

    抓两类真实会挂的错：
      ① --tool <名字> 线上不存在（例：写了 upscale，真名 upscale_image）
      ② --file <参数>= 不在该工具的参数表里（例：remove_background 传 reference_images，
         2026-08-26 实测直接报「缺少必填参数: image_paths」）
    """
    bad_tool, bad_param = [], []
    for root in SKILL_ROOTS:
        if not os.path.isdir(root):
            continue
        for dp, _, fns in os.walk(root):
            for fn in fns:
                if not fn.endswith((".md", ".py")):
                    continue
                if ".bak" in dp or "node_modules" in dp:
                    continue
                p = os.path.join(dp, fn)
                try:
                    txt = io.open(p, encoding="utf-8").read()
                except Exception:
                    continue
                for i, line in enumerate(txt.split("\n"), 1):
                    names = _TOOL_RE.findall(line)
                    if not names:
                        continue
                    for name in names:
                        if name.startswith("<") or name in (
                                "name", "is", "required", "the", "a", "your"):
                            continue
                        if name not in tools:
                            bad_tool.append((p, i, name, line.strip()[:110]))
                            continue
                        valid = {q.get("name") for q in tools[name].get("params", [])}
                        for key in _FILE_RE.findall(line):
                            if key not in valid:
                                bad_param.append((p, i, name, key,
                                                  ",".join(sorted(valid))[:70]))
    print("=" * 70)
    print("① --tool 名字线上不存在：%d 处" % len(bad_tool))
    for p, i, n, ln in bad_tool:
        print("   %s:%d  tool=%s" % (p.replace(HOME, "~"), i, n))
        print("      %s" % ln)
    print("② --file 参数名不在该工具 schema 里：%d 处" % len(bad_param))
    for p, i, n, k, valid in bad_param:
        print("   %s:%d  %s 收的是 [%s]，文档写了 %s" % (p.replace(HOME, "~"), i, n, valid, k))
    if not bad_tool and not bad_param:
        print("   ✅ 全部对得上")
    return 0 if (not bad_tool and not bad_param) else 1


def main():
    args = sys.argv[1:]
    tools = fetch_tools()

    if "--audit-docs" in args:
        return audit_docs(tools)

    if "--missing" in args:
        doc = set()
        if os.path.exists(CATALOG):
            with io.open(CATALOG, encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("### "):
                        doc.add(line[4:].strip())
        missing = sorted(set(tools) - doc)
        print("线上 %d / 已记 %d / 缺 %d" % (len(tools), len(doc), len(missing)))
        for name in missing:
            print("  " + name)
        return

    if "--grep" in args:
        kw = args[args.index("--grep") + 1].lower()
        for name, spec in sorted(tools.items()):
            desc = str(spec.get("description", ""))
            if kw in (name + " " + desc).lower():
                print("== %s\n   %s" % (name, desc[:200]))
        return

    names = [a for a in args if not a.startswith("-")]
    if not names:
        ns = sorted(tools)
        print("线上共 %d 个工具：" % len(ns))
        for i in range(0, len(ns), 6):
            print("  " + ", ".join(ns[i:i + 6]))
        return

    for name in names:
        print("=" * 70)
        print(name)
        print(json.dumps(tools.get(name, "MISSING"), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    # Windows 控制台默认 GBK，中文描述会炸
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main() or 0)
