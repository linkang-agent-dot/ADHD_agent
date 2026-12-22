#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
x3_uncollected_image_scan.py — X3 客户端「代码按路径加载、但打包收集器收不到」的图片扫描（只读）

为什么需要它：
  真机 ResourceMgr.LoadSprite / LoadSpriteAsync 走 BundleManager.GetBundleName(assetPath)，
  资源不在任何 bundle 的清单里就报 `bundleName is Null <path>`，界面白图。
  Editor(LocalAsset) 有 File.Exists 兜底，本地完全看不出来。
  打包收集白名单 (Tools.CollectTypedValidAssets) = 用到的 DK(tableResInfo.txt ∪ DisplayKeyConfig 常量 ∪ prefab 上的 DisplayKeyRef)
  + UIDescribe prefab + PathLoadedAssetFolders/Files 显式登记 + 上述主资源的依赖。
  C# 里写死的 "Assets/Res/....png" 如果既没被 prefab 引用、也没注册成"被用到的 DK"、也没显式登记 → 不进包。

用法（全部只读：git ls-tree / git show / git grep / git diff）：
  python x3_uncollected_image_scan.py                      # 默认 C:\\x3-project @ origin/qa
  python x3_uncollected_image_scan.py --ref origin/dev
  python x3_uncollected_image_scan.py --show-collected     # 连 COLLECTED 一起列
  python x3_uncollected_image_scan.py --json out.json
  python x3_uncollected_image_scan.py --ondemand-base <ref>  # 额外列出 base..ref 新增的 DOWNLOAD 目录图片
       (DOWNLOAD=OnDemand 源, autoLoad=0: 包内 ondemand 清单不读, 只认启动时拉的远端 ondemand 清单;
        远端清单若来自不含这些图的构建 → 同样 bundleName is Null)
  先 `git -C C:\\x3-project fetch -q origin qa` 保证 ref 是最新的。

判定（COLLECTED 的理由，命中任一即算）：
  DK_USED            注册在 Res/Config/DisplayKey/Path_*.asset 且 key ∈ tableResInfo.txt ∪ DisplayKeyConfig 常量 ∪ prefab/asset 上的 displayKey 字段
  PATH_LOADED_FOLDER Tools.cs PathLoadedAssetFolders 整目录登记（递归）
  PATH_LOADED_FILE   Tools.cs PathLoadedAssetFiles 单文件登记
  EXPLICIT_FILTER    AssetBundleCollect*.cs 里的显式 filter（如 Quarantine *.png）或写死的资源路径
  ATLAS_FOLDER       同目录有 .spriteatlas（走图集）
  REF_BY_RES_ASSET   被 client/Assets/Res 下的 prefab/asset/mat 等通过 GUID 引用（假定引用方本身进包——推断）
NOT_COLLECTED 的理由：
  MISSING_FILE / DK_REGISTERED_NOT_USED / REF_ONLY_OUTSIDE_RES / NO_DK_NO_REF
NEEDS_MANUAL：字面量里有 {x} 插值或只是目录常量(以 / 结尾)，由脚本按通配展开同目录文件逐个判定，但真实文件名要人工核代码。
"""
import argparse
import collections
import fnmatch
import json
import os
import re
import subprocess
import sys

IMG_EXT = (".png", ".jpg", ".jpeg", ".tga", ".psd")
CODE_ROOTS_DEFAULT = ["client/Assets/Scripts", "client/Assets/GameBootLogic", "client/Assets/Runtime"]
COLLECT_DIR = "client/Assets/GameMainLogicEditor/Build/AssetBundleCollect"
TOOLS_CS = COLLECT_DIR + "/Tools/Tools.cs"
MARK_CFG = "client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset"
TABLE_RES_INFO = "client/Assets/Editor/Config/tableResInfo.txt"
DK_CONFIG_CS = "client/Assets/Scripts/Config/DisplayKeyConfig.cs"
DK_PATH_DIR = "client/Assets/Res/Config/DisplayKey"
PREFIX = "client/"  # 仓内路径 = "client/" + Unity 路径


def git(repo, *args, check=True, stdin=None):
    p = subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off", *args],
                       input=stdin, capture_output=True)
    if check and p.returncode not in (0, 1):  # git grep 无命中返回 1
        sys.stderr.write(p.stderr.decode("utf-8", "replace"))
        raise SystemExit(f"git {' '.join(args[:3])} failed")
    return p.stdout.decode("utf-8", "replace")


def show(repo, ref, path):
    return git(repo, "show", f"{ref}:{path}", check=False)


def u(path):  # 仓内路径 -> Unity 路径
    return path[len(PREFIX):] if path.startswith(PREFIX) else path


def r(path):  # Unity 路径 -> 仓内路径
    return PREFIX + path


class Repo:
    def __init__(self, repo, ref, code_roots):
        self.repo, self.ref, self.code_roots = repo, ref, code_roots
        print(f"[scan] {repo} @ {ref} ({git(repo, 'rev-parse', '--short', ref).strip()})", file=sys.stderr)
        self.files = set(u(p) for p in git(repo, "ls-tree", "-r", "--name-only", ref, "--", "client/Assets").splitlines())
        self._load_guids()
        self._load_marks()
        self._load_dk()
        self._load_collectors()
        self.atlas_dirs = {os.path.dirname(f) for f in self.files if f.endswith(".spriteatlas")}

    # ---------- 基础索引 ----------
    def _load_guids(self):
        self.guid2path, self.path2guid = {}, {}
        out = git(self.repo, "grep", "-I", "--no-color", "-e", "^guid: ", self.ref, "--", "client/Assets/*.meta")
        pre = self.ref + ":"
        for line in out.splitlines():
            if not line.startswith(pre) or ":guid: " not in line:
                continue
            left, guid = line[len(pre):].rsplit(":guid: ", 1)
            asset = u(left[:-5])  # 去掉 .meta
            guid = guid.strip()
            self.guid2path[guid] = asset
            self.path2guid[asset] = guid

    def _load_marks(self):
        txt = show(self.repo, self.ref, MARK_CFG)
        self.marks = {}
        for guid, mt in re.findall(r"guid: ([0-9a-f]{32})\s+markType: (\d+)", txt):
            p = self.guid2path.get(guid)
            if p:
                self.marks[p] = "DOWNLOAD" if mt == "1" else "INSTALL"

    def mark_of(self, path):
        d = os.path.dirname(path)
        while d and d != "Assets":
            if d in self.marks:
                return self.marks[d]
            d = os.path.dirname(d)
        return "INSTALL"

    def _load_dk(self):
        self.dk_by_path = collections.defaultdict(list)
        for p in git(self.repo, "ls-tree", "-r", "--name-only", self.ref, "--", DK_PATH_DIR).splitlines():
            if not re.search(r"/Path_[^/]+\.asset$", p):
                continue
            for key, obj in re.findall(r"- key: (\S+)\s*\n\s+objPath: (.+)", show(self.repo, self.ref, p)):
                self.dk_by_path[obj.strip()].append(key)
        self.table_res = set(l.strip() for l in show(self.repo, self.ref, TABLE_RES_INFO).splitlines() if l.strip())
        self.code_dk = set(re.findall(r'const string \w+ = "([^"]+)"', show(self.repo, self.ref, DK_CONFIG_CS)))

    def _load_collectors(self):
        tools = show(self.repo, self.ref, TOOLS_CS)
        self.pl_folders = [(k, f, t) for k, f, t in re.findall(r'\(\s*"(\w+)"\s*,\s*"(Assets/[^"]+)"\s*,\s*"(\w+)"\s*\)', tools)]
        self.pl_files = {f for _, f in re.findall(r'\(\s*"(\w+)"\s*,\s*"(Assets/[^"]+\.\w+)"\s*\)', tools)}
        # AssetBundleCollect*.cs 里的显式 filter: path = <const|literal>, filter = "*.png", subdirs = bool
        self.explicit_filters, self.explicit_files, self.whole_folders = [], set(), set()
        for p in git(self.repo, "ls-tree", "-r", "--name-only", self.ref, "--", COLLECT_DIR).splitlines():
            if not p.endswith(".cs"):
                continue
            src = show(self.repo, self.ref, p)
            consts = dict(re.findall(r'const string (\w+)\s*=\s*"(Assets/[^"]+)"', src))
            for m in re.finditer(r'path\s*=\s*("?)([\w/ .]+)\1\s*,\s*filter\s*=\s*"([^"]+)"(?:\s*,\s*subdirs\s*=\s*(true|false))?', src):
                quoted, name, flt, sub = m.groups()
                folder = name if quoted else consts.get(name)
                if folder and folder.startswith("Assets/"):
                    self.explicit_filters.append((folder.rstrip("/"), flt, sub == "true", os.path.basename(p)))
            for lit in re.findall(r'"(Assets/Res/[^"]+\.(?:png|jpg|jpeg|tga|psd))"', src, re.I):
                self.explicit_files.add(lit)
            if os.path.basename(p) == "AssetBundleCollect.cs":
                # CannotEditBuildMarkFolders 这些根目录由专门的 CollectXxx 整目录收（推断）
                for n in ("CAMERA_PATH", "CONFIG_PATH", "KING_OF_SEAS_PATH", "LOGO_PATH", "MAP_COMMON_PATH",
                          "SCENE_PATH", "SHADER_PATH", "TEXT_MESH_PRO_PATH", "UNIVERSAL_RENDER_PIPELINE_PATH", "WATER_SYSTEM_PATH"):
                    if n in consts:
                        self.whole_folders.add(consts[n])

    # ---------- 引用 ----------
    def guid_referrers(self, paths):
        """单次正则抽全部 guid 引用再内存过滤（多模式 -F -f 在 Windows git 上极慢）"""
        want = {self.path2guid[p]: p for p in paths if p in self.path2guid}
        refs = collections.defaultdict(set)
        if not want:
            return refs
        out = git(self.repo, "grep", "-I", "-o", "--no-color", "-E", "guid: [0-9a-f]{32}", self.ref, "--",
                  "client/Assets", ":(exclude)*.meta")
        pre = self.ref + ":"
        for line in out.splitlines():
            if not line.startswith(pre):
                continue
            f, g = line[len(pre):].rsplit(":guid: ", 1)
            if g in want:
                refs[want[g]].add(u(f))
        return refs

    def dk_ref_used(self, keys):
        if not keys:
            return set()
        out = git(self.repo, "grep", "-I", "-h", "-o", "--no-color", "-E", "displayKey: DK_[^ ]+", self.ref, "--",
                  "client/Assets/*.prefab", "client/Assets/*.asset", "client/Assets/*.unity")
        found = {l.split("displayKey: ", 1)[-1].strip() for l in out.splitlines()}
        return found & set(keys)

    # ---------- 判定 ----------
    def classify(self, paths):
        paths = sorted(set(paths))
        refs = self.guid_referrers([p for p in paths if p in self.files])
        all_keys = {k for p in paths for k in self.dk_by_path.get(p, [])}
        ref_used = self.dk_ref_used(all_keys)
        res = {}
        for p in paths:
            info = {"path": p, "exists": p in self.files, "mark": self.mark_of(p),
                    "dk": self.dk_by_path.get(p, []), "in_tableResInfo": False, "reasons": []}
            if not info["exists"]:
                info.update(status="NOT_COLLECTED", reasons=["MISSING_FILE"])
                res[p] = info
                continue
            keys = info["dk"]
            info["in_tableResInfo"] = any(k in self.table_res for k in keys)
            used = [k for k in keys if k in self.table_res or k in self.code_dk or k in ref_used]
            if used:
                info["reasons"].append("DK_USED(" + ",".join(used) + ")")
            for k, f, t in self.pl_folders:
                if (p + "/").startswith(f.rstrip("/") + "/") and t == "Texture2D":
                    info["reasons"].append(f"PATH_LOADED_FOLDER({k})")
            if p in self.pl_files:
                info["reasons"].append("PATH_LOADED_FILE")
            d = os.path.dirname(p)
            for folder, flt, sub, src in self.explicit_filters:
                inside = (d == folder) or (sub and d.startswith(folder + "/"))
                if inside and any(fnmatch.fnmatch(os.path.basename(p), x) for x in flt.split(";")):
                    info["reasons"].append(f"EXPLICIT_FILTER({src}:{folder}/{flt})")
            if p in self.explicit_files:
                info["reasons"].append("EXPLICIT_FILE")
            for wf in self.whole_folders:
                if p.startswith(wf.rstrip("/") + "/"):
                    info["reasons"].append(f"WHOLE_FOLDER_COLLECTOR({wf})")
            if d in self.atlas_dirs:
                info["reasons"].append("ATLAS_FOLDER")
            rr = sorted(refs.get(p, []))
            res_refs = [x for x in rr if x.startswith("Assets/Res/")]
            info["referrers"] = rr[:8]
            if res_refs:
                info["reasons"].append(f"REF_BY_RES_ASSET({len(res_refs)})")
            if info["reasons"]:
                info["status"] = "COLLECTED"
            else:
                info["status"] = "NOT_COLLECTED"
                if keys:
                    info["reasons"] = ["DK_REGISTERED_NOT_USED(" + ",".join(keys) + ")"]
                elif rr:
                    info["reasons"] = ["REF_ONLY_OUTSIDE_RES"]
                else:
                    info["reasons"] = ["NO_DK_NO_REF"]
            res[p] = info
        return res

    # ---------- 代码扫描 ----------
    def scan_code(self):
        args = ["grep", "-n", "-I", "--no-color", "-o", "-E", r'\$?@?"[^"]*Assets/Res/[^"]*"', self.ref, "--"]
        args += [f"{c}/*.cs" for c in self.code_roots]
        out = git(self.repo, *args)
        pre = self.ref + ":"
        hits = []
        for line in out.splitlines():
            if not line.startswith(pre):
                continue
            rest = line[len(pre):]
            m = re.match(r"(.+?\.cs):(\d+):(.*)$", rest)
            if not m:
                continue
            f, ln, lit = m.groups()
            if "/Editor/" in f:
                continue
            s = re.sub(r'^\$?@?"', "", lit).rstrip('"')
            s = s[s.index("Assets/Res/"):]
            hits.append((u(f), int(ln), s))
        return hits


def expand(repo, lit):
    """返回 (kind, [image paths])。kind: EXACT / PATTERN / FOLDER / SKIP"""
    low = lit.lower()
    if "{" in lit and low.endswith(IMG_EXT):
        glob = re.sub(r"\{[^}]*\}", "*", lit)
        return "PATTERN", sorted(f for f in repo.files if fnmatch.fnmatchcase(f, glob))
    if low.endswith(IMG_EXT):
        return "EXACT", [lit]
    if lit.endswith("/") and "{" not in lit:
        d = lit.rstrip("/")
        imgs = sorted(f for f in repo.files if os.path.dirname(f) == d and f.lower().endswith(IMG_EXT))
        return ("FOLDER", imgs) if imgs else ("SKIP", [])
    return "SKIP", []


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=r"C:\x3-project")
    ap.add_argument("--ref", default="origin/qa")
    ap.add_argument("--code-root", action="append", help="额外/替换代码根(仓内路径)，可多次")
    ap.add_argument("--show-collected", action="store_true")
    ap.add_argument("--expand-folders", action="store_true", help="逐个列出目录常量展开出的文件（默认只给计数）")
    ap.add_argument("--ondemand-base", help="列出 <base>..<ref> 新增、位于 DOWNLOAD 标记目录的图片")
    ap.add_argument("--json", help="结果写 JSON")
    a = ap.parse_args()

    repo = Repo(a.repo, a.ref, a.code_root or CODE_ROOTS_DEFAULT)
    hits = repo.scan_code()
    uses = collections.defaultdict(list)  # image -> [(file, line, kind, literal)]
    manual = []
    for f, ln, lit in hits:
        kind, imgs = expand(repo, lit)
        if kind == "SKIP":
            continue
        if kind in ("PATTERN", "FOLDER"):
            manual.append((f, ln, kind, lit, len(imgs)))
        for p in imgs:
            uses[p].append((f, ln, kind, lit))
    cls = repo.classify(uses.keys())

    by_file = collections.defaultdict(list)
    for p, info in cls.items():
        for f, ln, kind, lit in uses[p]:
            by_file[f].append((ln, kind, info))

    def fmt(info):
        extra = f" [{info['mark']}]" + (" tableResInfo" if info["in_tableResInfo"] else "")
        return f"{info['status']:<13} {info['path']}{extra}  <- {'; '.join(info['reasons'])}"

    nc_exact = sum(1 for p, i in cls.items() if i["status"] == "NOT_COLLECTED" and any(k == "EXACT" for *_, k, _ in uses[p]))
    print(f"\n==== 代码里按路径引用的图片: {len(cls)} 个；NOT_COLLECTED(写死完整路径) {nc_exact} 个 ====")
    for f in sorted(by_file):
        rows = sorted(by_file[f], key=lambda x: x[0])
        show_rows = [x for x in rows if a.show_collected or x[2]["status"] == "NOT_COLLECTED"]
        if not show_rows:
            continue
        exact = [x for x in show_rows if x[1] == "EXACT"]
        other = [x for x in show_rows if x[1] == "PATTERN" or (a.expand_folders and x[1] == "FOLDER")]
        if not exact and not other:
            continue
        print(f"\n## {f}")
        for ln, kind, info in exact:
            print(f"  L{ln:<5} {fmt(info)}")
        if other:
            seen = set()
            print(f"  -- NEEDS_MANUAL（插值/目录常量展开的同目录文件，未必真被加载）:")
            for ln, kind, info in other:
                if info["path"] in seen:
                    continue
                seen.add(info["path"])
                print(f"  L{ln:<5} {kind:<7} {fmt(info)}")

    print("\n==== NEEDS_MANUAL 字面量清单（插值 / 目录常量，需人工看拼接逻辑）====")
    for f, ln, kind, lit, n in sorted(manual):
        nc = sum(1 for p in (expand(repo, lit)[1]) if cls[p]["status"] == "NOT_COLLECTED")
        print(f"  {f}:{ln}  {kind:<7} \"{lit}\"  展开 {n} 个文件，其中 NOT_COLLECTED {nc}")

    od = []
    if a.ondemand_base:
        added = git(a.repo, "diff", "--name-only", "--diff-filter=A", f"{a.ondemand_base}", a.ref, "--", "client/Assets/Res")
        imgs = [u(p) for p in added.splitlines() if p.lower().endswith(IMG_EXT)]
        imgs = [p for p in imgs if repo.mark_of(p) == "DOWNLOAD"]
        oc = repo.classify(imgs)
        print(f"\n==== {a.ondemand_base}..{a.ref} 新增的 DOWNLOAD 目录图片: {len(imgs)} 个 ====")
        print("  （这些图即使 COLLECTED 进了本包的 ondemand bundle，运行时也要远端 ondemand 清单版本 >= 本包才找得到）")
        for p in sorted(oc):
            print("  " + fmt(oc[p]))
            od.append(oc[p])

    if a.json:
        with open(a.json, "w", encoding="utf-8") as fp:
            json.dump({"ref": a.ref, "images": cls, "uses": {k: v for k, v in uses.items()},
                       "manual": manual, "ondemand_new": od}, fp, ensure_ascii=False, indent=1)
        print(f"\n[json] {a.json}", file=sys.stderr)


if __name__ == "__main__":
    main()
