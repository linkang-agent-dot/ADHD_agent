# -*- coding: utf-8 -*-
"""量一个现网参照 prefab，给「资产类型卡」取数：组件构成、材质与 shader、贴图尺寸、模型文件、动画片段、DK 与引用它的配置表。
纯读文件，不需要 Unity。

用法: python probe_ref.py <参照 prefab（相对仓库根或绝对路径）> [--repo <仓库根>] [--scan <额外目录> ...] [--no-dk]
  guid → 路径：扫 prefab 所在分类目录（prefab 上两级）、client/Assets/Res/Shader、client/Assets/Res/Unit/Animation 下的 .meta，
  再加 --scan 给的目录；扫不到的 guid 列在末尾（m_Script 引用的 C# 脚本不列）。
  沿引用往下读两层：prefab → 材质 / 控制器 / 嵌套 prefab / .asset → shader / 贴图 / 动画片段 / 模型文件。
  面数不在这里量（要 Blender）：对列出的模型文件跑
    NORENDER=1 blender -b -P scripts/model3d/remesh_check.py -- <模型文件> <临时目录>   → 看 CHECK game_tris
"""
import argparse
import glob
import os
import re
import sys
from collections import Counter
from pathlib import Path

GUID_RE = re.compile(r"(?:(\w+):\s*|-\s*)\{[^}]*guid: ([0-9a-f]{32})")   # 「字段: {…}」与列表项「- {…}」（m_Materials 是后者）
BUILTIN = {"0000000000000000e000000000000000", "0000000000000000f000000000000000", "0000000000000000d000000000000000"}
CLASS = {1: "GameObject", 4: "Transform", 23: "MeshRenderer", 33: "MeshFilter", 95: "Animator", 111: "Animation",
         114: "MonoBehaviour", 136: "CapsuleCollider", 65: "BoxCollider", 135: "SphereCollider", 64: "MeshCollider",
         137: "SkinnedMeshRenderer", 198: "ParticleSystem", 199: "ParticleSystemRenderer", 96: "TrailRenderer",
         120: "LineRenderer", 212: "SpriteRenderer", 1001: "PrefabInstance", 224: "RectTransform"}


def read(p):
    try:
        return open(p, encoding="utf-8-sig", errors="replace").read()   # shader 文件常带 BOM
    except OSError:
        return ""


def build_index(dirs):
    idx = {}
    for d in dirs:
        for m in glob.glob(os.path.join(d, "**", "*.meta"), recursive=True):
            with open(m, encoding="utf-8", errors="replace") as fh:
                for _ in range(4):
                    ln = fh.readline()
                    if ln.startswith("guid: "):
                        idx[ln[6:].strip()] = m[:-5]
                        break
    return idx


def img_size(p):
    try:
        from PIL import Image
        with Image.open(p) as im:
            return "%dx%d" % im.size
    except Exception:
        return "读不出（LFS 指针未拉取？）"


def rel(p, repo):
    return os.path.relpath(p, repo).replace("\\", "/")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefab")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[5]))
    ap.add_argument("--scan", action="append", default=[])
    ap.add_argument("--no-dk", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    pf = a.prefab if os.path.isabs(a.prefab) else os.path.join(repo, a.prefab)
    if not os.path.isfile(pf):
        raise SystemExit("找不到 prefab: " + pf)
    pf = os.path.abspath(pf)
    dirs = [os.path.dirname(os.path.dirname(pf)), os.path.join(repo, "client/Assets/Res/Shader"),
            os.path.join(repo, "client/Assets/Res/Unit/Animation")] + [os.path.join(repo, s) for s in a.scan]
    idx = build_index([d for d in dirs if os.path.isdir(d)])
    print("参照", rel(pf, repo))
    print("guid 索引 %d 条，来自：%s" % (len(idx), "、".join(rel(d, repo) for d in dirs if os.path.isdir(d))))

    txt = read(pf)
    comps = Counter(CLASS.get(int(c), "class%s" % c) for c in re.findall(r"^--- !u!(\d+) ", txt, re.M))
    print("\n## 组件\n" + "、".join("%s×%d" % kv for kv in comps.most_common()))

    seen, unresolved = set(), Counter()
    found = {"mat": [], "shader": {}, "tex": {}, "model": {}, "anim": {}, "ctrl": [], "prefab": [], "asset": []}

    def walk(path, depth):
        for key, g in GUID_RE.findall(read(path)):
            if g in BUILTIN or g in seen:
                continue
            seen.add(g)
            if key == "m_Script":
                continue
            p = idx.get(g)
            if not p:
                unresolved[key or "列表项"] += 1
                continue
            ext = os.path.splitext(p)[1].lower()
            r = rel(p, repo)
            if ext == ".mat":
                found["mat"].append(r)
                m = read(p)
                sg = re.search(r"m_Shader: \{[^}]*guid: ([0-9a-f]{32})", m)
                sp = idx.get(sg.group(1)) if sg else None
                sname = re.search(r'^\s*Shader\s+"([^"]+)"', read(sp), re.M) if sp else None
                found["shader"].setdefault(sname.group(1) if sname else (rel(sp, repo) if sp else "（未解析 " + (sg.group(1) if sg else "无") + "）"), []).append(os.path.basename(r))
                rq = re.search(r"m_CustomRenderQueue: (-?\d+)", m)
                if rq and rq.group(1) != "-1":
                    found["mat"][-1] += "（渲染队列 %s）" % rq.group(1)
                walk(p, depth + 1)
            elif ext in (".png", ".tga", ".psd", ".jpg", ".exr", ".tif"):
                found["tex"][r] = img_size(p)
            elif ext in (".fbx", ".obj", ".blend", ".glb"):
                found["model"][r] = "%.1f MB" % (os.path.getsize(p) / 1048576)
            elif ext == ".anim":
                an = read(p)
                sr = re.search(r"m_SampleRate: ([\d.]+)", an)
                st = re.search(r"m_StopTime: ([\d.]+)", an)
                lp = re.search(r"m_LoopTime: (\d)", an)
                fr = float(sr.group(1)) if sr else 0
                found["anim"][r] = "%s 秒 @ %g fps（约 %d 帧）%s" % (st.group(1) if st else "?", fr,
                                                                    round(float(st.group(1)) * fr) if st and fr else -1,
                                                                    "、循环" if lp and lp.group(1) == "1" else "")
            elif ext == ".controller":
                found["ctrl"].append(r)
                if depth < 3:
                    walk(p, depth + 1)
            elif ext == ".prefab":
                found["prefab"].append(r)
                if depth < 2:
                    walk(p, depth + 1)
            elif ext == ".asset":
                found["asset"].append(r)
                if depth < 3:
                    walk(p, depth + 1)

    walk(pf, 0)
    print("\n## 材质与 shader")
    for s, mats in found["shader"].items():
        print("- %s ← %s" % (s, "、".join(sorted(set(mats)))))
    for m in found["mat"]:
        print("  材质 " + m)
    print("\n## 贴图")
    for t, sz in sorted(found["tex"].items()):
        print("- %s  %s" % (t, sz))
    print("\n## 模型文件（面数用 remesh_check.py NORENDER=1 量）")
    for f, sz in sorted(found["model"].items()):
        print("- %s  %s" % (f, sz))
    print("\n## 动画")
    for c in found["ctrl"]:
        print("- 控制器 " + c)
    for an, info in sorted(found["anim"].items()):
        print("- %s  %s" % (an, info))
    if not found["anim"]:
        print("- 没有独立 .anim：片段可能嵌在模型文件里，或由 .asset 动画配置引用（看下面的 .asset）")
    for k, lab in (("prefab", "嵌套 prefab"), ("asset", ".asset")):
        for x in found[k]:
            print("- %s %s" % (lab, x))

    if not a.no_dk:
        print("\n## DK 与配置表")
        ap_rel = "Assets/" + rel(pf, os.path.join(repo, "client/Assets"))
        hit = False
        for pa in sorted(glob.glob(os.path.join(repo, "client/Assets/Res/Config/DisplayKey/Path_*.asset"))):
            lines = read(pa).splitlines()
            for i, ln in enumerate(lines):
                if ln.strip() == "objPath: " + ap_rel and i and "key:" in lines[i - 1]:
                    dk = lines[i - 1].split("key:", 1)[1].strip()
                    hit = True
                    bare = dk[3:] if dk.startswith("DK_") else dk
                    tabs = [os.path.basename(t) for t in glob.glob(os.path.join(repo, "gdconfig/tsv/*.tsv"))
                            if re.search(r"(?<![\w])(DK_)?" + re.escape(bare) + r"(?![\w])", read(t))]
                    print("- %s（%s）← 配置表：%s" % (dk, os.path.basename(pa), "、".join(tabs) or "无（可能由代码常量或别的 DK 间接引用）"))
        if not hit:
            print("- 没有 DK 直接指向这个 prefab（可能被别的 prefab 嵌套，或由代码路径加载）")

    if unresolved:
        print("\n## 未解析的 guid（按字段计数；需要时用 --scan 加目录）")
        print("、".join("%s×%d" % kv for kv in unresolved.most_common()))


if __name__ == "__main__":
    main()
