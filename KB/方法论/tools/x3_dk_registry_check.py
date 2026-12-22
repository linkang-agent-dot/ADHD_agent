# -*- coding: utf-8 -*-
r"""X3 DK 注册状态体检：查 Display / Path 两处是否登记，**并校验它们指的资源真实存在**。

★ 坑一：**两处 key 写法不一样**
     Display_*.asset  (client/Assets/Editor/Config/DisplayKey/)  key **不带** DK_ 前缀，配 guid
     Path_*.asset     (client/Assets/Res/Config/DisplayKey/)     key **带**   DK_ 前缀，配 objPath
   用同一个字符串去 grep 两边 → Display 恒 0 假阴性（2026-08-24 周年庆案实踩，
   一度误判"马戏的 DK 也没注册"）。

★ 坑二（2026-08-26 纪念卡案实踩，本工具因此加了实体校验）：
   **两处都登记了 ≠ 资源能加载**。只数 key 会全绿放过这两类死链：
     ① `Path.objPath` 指错目录 —— 纪念卡 T2 视频全写成
        `Assets/Resources/MemorialCardUpgrade/<角色>/xxx.mp4`，实际 mp4 在 `Assets/Res/Video/Memory/`
        ⇒ 运行时 `ToDisplayKeyAssetPath()` 返回空 ⇒ 动态卡面从上线起一次都没播出来过（跨 5 张卡、两个节日）
     ② `Display.guid` 是手编占位 —— 如 `a84f0510-0000-4f84-a1b2-c3d4e5f61001`，全仓反查不到任何 .meta
   ⇒ 默认校验：objPath 在仓内文件清单里 + guid 能在全仓 `.meta` 里反查到。
   图资源根目录有两套（`Assets/Res/UI/Spirits/**` 与 `Assets/Resources/**`），视频在 `Assets/Res/Video/**`
   —— **别假设同目录**。

★ 坑三：必须查**远端 ref**，别查工作树 —— x3-project 主工作区常年落后几百个提交。

★ 缓存按 **ref 的 commit hash** 分文件，所以 ref 前进后会自动失效 —— 不用记得加 `--refresh`。
   （早期按 ref 名缓存，push 完立刻复查会读到旧清单，把新推的资源误判成 path死/guid死。）

★ 性能：整目录一次性解析 + 文件清单/guid 索引各拉一次（都带缓存），几百个 DK 也是秒级。
   早期版本逐 DK 跑 git grep，462 个 DK 直接超时。

用法:
    python x3_dk_registry_check.py --ref origin/dev_festival DK_a DK_b ...
    python x3_dk_registry_check.py --ref origin/dev_festival --file dk_list.txt
    python x3_dk_registry_check.py --ref origin/dev_festival --ns Video Memory   # 扫整个命名空间
    python x3_dk_registry_check.py --ref origin/dev_festival --fast DK_a         # 只数 key
    python x3_dk_registry_check.py --ref origin/dev_festival --refresh --ns Video # 重建缓存
    python x3_dk_registry_check.py --ref origin/dev_festival --ns Video --only-bad
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")

REPO = os.environ.get("X3_CLIENT_REPO", r"C:\x3-project")
DISPLAY_DIR = "client/Assets/Editor/Config/DisplayKey"
PATH_DIR = "client/Assets/Res/Config/DisplayKey"


def git(*args, binary=False):
    r = subprocess.run(["git"] + list(args), cwd=REPO, capture_output=True,
                       text=not binary, encoding=None if binary else "utf-8",
                       errors=None if binary else "replace")
    return r.stdout


def rev_of(ref):
    """把 ref 解析成 commit hash —— 缓存键必须带它，否则 ref 前进后读旧缓存
    会把刚推上去的资源误判成 path死/guid死（2026-08-26 实踩，误报三条新资源全挂）。"""
    return (git("rev-parse", ref) or ref).strip()[:12]


def cache_path(ref, tag):
    safe = "".join(c if c.isalnum() else "_" for c in ref)
    return os.path.join(tempfile.gettempdir(), "x3dk_%s_%s_%s.txt" % (tag, safe, rev_of(ref)))


def cached(ref, tag, producer, refresh):
    p = cache_path(ref, tag)
    if refresh or not os.path.exists(p) or os.path.getsize(p) == 0:
        with open(p, "w", encoding="utf-8") as f:
            f.write(producer())
    with open(p, encoding="utf-8") as f:
        return f.read()


def list_asset_files(ref, subdir):
    out = git("ls-tree", "-r", "--name-only", ref, subdir)
    return [l.strip() for l in out.splitlines() if l.strip().endswith(".asset")]


def parse_display(ref, ns_filter=None):
    """Display_*.asset -> {key(无前缀): (ns, guid)}"""
    d = {}
    for f in list_asset_files(ref, DISPLAY_DIR):
        base = os.path.basename(f)
        if not base.startswith("Display_"):
            continue
        ns = base[len("Display_"):-len(".asset")]
        if ns_filter and ns not in ns_filter:
            continue
        cur = None
        for line in git("show", "%s:%s" % (ref, f)).splitlines():
            s = line.strip()
            if s.startswith("- key: "):
                cur = s[7:].strip()
                d[cur] = [ns, ""]
            elif cur and s.startswith("guid: "):
                d[cur][1] = s[6:].strip()
                cur = None
    return d


def parse_path(ref, ns_filter=None):
    """Path_*.asset -> {key(带DK_前缀): (ns, objPath)}"""
    d = {}
    for f in list_asset_files(ref, PATH_DIR):
        base = os.path.basename(f)
        if not base.startswith("Path_"):
            continue
        ns = base[len("Path_"):-len(".asset")]
        if ns_filter and ns not in ns_filter:
            continue
        cur = None
        for line in git("show", "%s:%s" % (ref, f)).splitlines():
            s = line.strip()
            if s.startswith("- key: "):
                cur = s[7:].strip()
                d[cur] = [ns, ""]
            elif cur and s.startswith("objPath: "):
                d[cur][1] = s[9:].strip()
                cur = None
    return d


def file_set(ref, refresh):
    txt = cached(ref, "files", lambda: git("ls-tree", "-r", "--name-only", ref, "client/Assets"), refresh)
    return set(l.strip() for l in txt.splitlines() if l.strip())


def guid_set(ref, refresh):
    txt = cached(ref, "guids",
                 lambda: git("grep", "-h", "-o", "-E", "guid: [0-9a-f]{32}", ref, "--", "*.meta"),
                 refresh)
    return set(l.strip()[6:] for l in txt.splitlines() if l.strip().startswith("guid: "))


def norm_objpath(objpath):
    p = objpath.lstrip("/")
    return p if p.startswith("client/") else "client/" + p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dks", nargs="*")
    ap.add_argument("--ref", default="origin/dev_festival")
    ap.add_argument("--file", help="每行一个 DK 名")
    ap.add_argument("--ns", nargs="*", help="扫整个命名空间（如 Video Memory Activity Item）")
    ap.add_argument("--fast", action="store_true", help="只数 key，跳过实体校验")
    ap.add_argument("--refresh", action="store_true", help="重建文件清单/guid 索引缓存")
    ap.add_argument("--only-bad", action="store_true")
    a = ap.parse_args()

    ns_filter = set(a.ns) if a.ns else None
    sys.stderr.write("解析 Display/Path 注册表...\n")
    disp = parse_display(a.ref, ns_filter)
    path = parse_path(a.ref, ns_filter)

    dks = list(a.dks)
    if a.file:
        dks += [l.strip() for l in open(a.file, encoding="utf-8")
                if l.strip() and not l.startswith("#")]
    if a.ns and not dks:
        dks = sorted(set(list(path.keys()) + ["DK_" + k for k in disp.keys()]))
    if not dks:
        ap.error("给 DK 名 / --file / --ns 三者之一")

    files, guids = set(), set()
    if not a.fast:
        sys.stderr.write("建立文件清单与 guid 索引（首次或 --refresh 时较慢）...\n")
        files = file_set(a.ref, a.refresh)
        guids = guid_set(a.ref, a.refresh)
        sys.stderr.write("文件 %d 条 / guid %d 条\n" % (len(files), len(guids)))

    print("ref = %s   repo = %s%s" % (a.ref, REPO, "   [fast]" if a.fast else ""))
    print("检查 %d 个 DK%s\n" % (len(dks), "（命名空间: %s）" % ",".join(sorted(ns_filter)) if ns_filter else ""))
    print("%-46s %-8s %-6s %-11s %s" % ("DK", "Display", "Path", "资源", "结论"))
    bad = 0
    for dk in dks:
        short = dk[3:] if dk.startswith("DK_") else dk
        d = disp.get(short)
        p = path.get(dk if dk.startswith("DK_") else "DK_" + dk)
        problems = []
        if not d and not p:
            problems.append("两处都没有（资源/图未出，或没注册）")
        elif p and not d:
            problems.append("只在 Path — 下次 Unity「生成dk」全量重导会被静默清掉")
        elif d and not p:
            problems.append("只在 Display — 跑一次生成dk 即可补 Path")

        res = "-"
        if not a.fast and (d or p):
            marks = []
            if d:
                if not d[1]:
                    marks.append("guid空"); problems.append("Display 有 key 但无 guid")
                elif d[1] not in guids:
                    marks.append("guid死")
                    problems.append("Display.guid=%s 全仓反查不到 .meta（手编占位/资源已删）" % d[1][:12])
                else:
                    marks.append("guid✓")
            if p:
                if not p[1]:
                    marks.append("path空"); problems.append("Path 有 key 但无 objPath")
                elif norm_objpath(p[1]) not in files:
                    marks.append("path死")
                    problems.append("Path.objPath 指的文件不存在: %s" % p[1])
                else:
                    marks.append("path✓")
            res = "/".join(marks)

        ok = not problems
        if not ok:
            bad += 1
        if a.only_bad and ok:
            continue
        print("%-46s %-8s %-6s %-11s %s" % (dk, 1 if d else 0, 1 if p else 0, res,
                                            "OK" if ok else problems[0]))
        for extra in problems[1:]:
            print("%-46s %-8s %-6s %-11s %s" % ("", "", "", "", extra))

    print("\n%d/%d 未就绪" % (bad, len(dks)))
    if not a.fast:
        print("（资源列：guid✓=Display 的 guid 能反查到 .meta；path✓=objPath 文件真实存在。"
              "任一为「死」= 注册全绿但运行时加载不到。）")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
