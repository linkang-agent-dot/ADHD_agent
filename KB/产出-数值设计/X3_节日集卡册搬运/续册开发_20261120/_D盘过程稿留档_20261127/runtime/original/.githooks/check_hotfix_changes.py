#!/usr/bin/env python3
# coding=utf-8
"""
pre-commit 检查：根据 HybridCLR 配置自动反推热更/非热更代码改动。

⚠️ 当前状态：本脚本【未被任何 hook 调用】，不生效（2026-07-31 核实）。
    引入于 e8a7fd2d43e(2026-05-27, liaoqiang)，该 commit 同时新建了本脚本与
    .githooks/pre-commit 并在其中调用本脚本；但两天前 38876af5c34(2026-05-25,
    guokang, 视频合规检测) 已在 dev 上新建了同名 pre-commit —— 两侧并行新建同一文件，
    合并时 liaoqiang 侧的 pre-commit 未胜出，只有无冲突的本脚本进了仓库。
    即：这是一次合并期静默丢失，不是有意停用。`git log -S check_hotfix_changes
    -- .githooks/pre-commit` 为 0 命中可复核。
    要恢复，把下面这段加回 .githooks/pre-commit（原文取自 e8a7fd2d43e）：
        HOOK_DIR=$(dirname "$0")
        result=$(python "$HOOK_DIR/check_hotfix_changes.py" 2>&1)
        rc=$?
        if [ $rc -ne 0 ]; then
            echo "$result"
            echo "pre-commit: check_hotfix_changes.py 执行失败 (exit $rc)"
            exit $rc
        fi
    恢复会给全团队 commit 增加一道提醒，属团队行为变更 —— 由原作者/负责人决定，勿擅自接线。

工作流程：
1. 解析 client/ProjectSettings/HybridCLRSettings.asset 得到所有 hotUpdate asmdef 的 GUID
2. 扫描 client/{Assets,Packages} 下所有 *.asmdef.meta，建立 GUID -> asmdef 目录的映射
3. 对每个 staged 文件，向上查找最近的 asmdef，判断它是否属于热更 assembly
4. 不在热更 assembly 内的 client/** 改动 = 非热更改动

输出：把所有非热更改动的相对路径打印到 stdout，每行一个。
没有非热更改动时不输出任何内容。

调用方在 pre-commit 中根据是否有输出来决定是否拦截提交。
"""

import os
import re
import sys
import subprocess


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HYBRIDCLR_SETTINGS = os.path.join(
    REPO_ROOT, "client", "ProjectSettings", "HybridCLRSettings.asset")
ASSETS_DIR = os.path.join(REPO_ROOT, "client", "Assets")
PACKAGES_DIR = os.path.join(REPO_ROOT, "client", "Packages")

# 仅这些扩展名的改动才会触发热更/非热更兼容性判定
# - .cs:     热更代码 <-> 非热更代码 互调兼容性
# - .asmdef: assembly 边界本身变化（增删 reference、改 includePlatforms 等）
CODE_EXTS = (".cs", ".asmdef")

# 这些特定文件的改动一律视为非热更（独立于扩展名判断）
ALWAYS_NON_HOTFIX_FILES = (
    "client/ProjectSettings/HybridCLRSettings.asset",
)


def _read(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def parse_hotfix_guids(settings_path):
    """从 HybridCLRSettings.asset 提取 hotUpdateAssemblyDefinitions 的 GUID 集合。"""
    if not os.path.isfile(settings_path):
        return set()
    text = _read(settings_path)
    # 只截取 hotUpdateAssemblyDefinitions 段（到下一个非缩进字段为止）
    m = re.search(
        r"hotUpdateAssemblyDefinitions:\s*\n(.*?)(?=^\s*\w+:)",
        text, flags=re.DOTALL | re.MULTILINE)
    if not m:
        return set()
    block = m.group(1)
    return set(re.findall(r"guid:\s*([0-9a-fA-F]{32})", block))


def parse_external_dirs(settings_path):
    """提取 externalHotUpdateAssembliyDirs（相对 client/ 的目录）。"""
    if not os.path.isfile(settings_path):
        return []
    text = _read(settings_path)
    m = re.search(
        r"externalHotUpdateAssembliyDirs:\s*\n(.*?)(?=^\s*\w+:)",
        text, flags=re.DOTALL | re.MULTILINE)
    if not m:
        return []
    return [
        line.strip().lstrip("- ").strip()
        for line in m.group(1).splitlines()
        if line.strip().startswith("-")
    ]


def scan_all_asmdefs():
    """通过 git ls-files 列出 client 下所有 *.asmdef.meta，返回 [(rel_dir_with_slash, guid)] 列表。"""
    out = subprocess.run(
        ["git", "ls-files", "client/Assets/*.asmdef.meta", "client/Packages/*.asmdef.meta"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    result = []
    for rel_meta in out.stdout.splitlines():
        rel_meta = rel_meta.strip()
        if not rel_meta:
            continue
        meta_abs = os.path.join(REPO_ROOT, rel_meta)
        try:
            head = _read(meta_abs)[:512]
        except OSError:
            continue
        gm = re.search(r"guid:\s*([0-9a-fA-F]{32})", head)
        if not gm:
            continue
        rel_dir = os.path.dirname(rel_meta).replace("\\", "/").rstrip("/") + "/"
        result.append((rel_dir, gm.group(1)))
    return result


def collect_asmdef_index():
    """
    返回：
      asmdef_by_dir: {rel_dir_with_slash: guid}，O(1) 查表
      hotfix_guids:  热更 asmdef 的 GUID 集合
      external_hotfix_roots: 外部热更目录（不带 asmdef 但被 HybridCLR 视为热更）
    """
    hotfix_guids = parse_hotfix_guids(HYBRIDCLR_SETTINGS)
    asmdef_by_dir = {d: g for d, g in scan_all_asmdefs()}

    external_dirs = parse_external_dirs(HYBRIDCLR_SETTINGS)
    external_hotfix_roots = tuple(
        "client/" + d.replace("\\", "/").strip("/") + "/"
        for d in external_dirs
    )
    return asmdef_by_dir, hotfix_guids, external_hotfix_roots


def _classify_dir(dir_with_slash, asmdef_by_dir, hotfix_guids):
    """从目录开始向上 walk-up 查找最近的 asmdef，O(depth)。"""
    d = dir_with_slash
    while d:
        if d in asmdef_by_dir:
            return "hotfix" if asmdef_by_dir[d] in hotfix_guids else "non-hotfix"
        # 去掉末尾 "/"，再去掉最后一段路径，重新加 "/"
        trimmed = d[:-1]
        slash = trimmed.rfind("/")
        if slash < 0:
            break
        d = trimmed[:slash + 1]
    return "non-hotfix"


def make_classifier(asmdef_by_dir, hotfix_guids, external_hotfix_roots):
    """
    返回闭包 classify(path) -> 'hotfix'/'non-hotfix'，内部按 dir 做 memoization。
    大量同目录 .cs 改动时复用同一次目录-walk 结果。
    """
    dir_cache = {}

    def classify(rel_path):
        p = rel_path.replace("\\", "/")
        for root in external_hotfix_roots:
            if p.startswith(root):
                return "hotfix"
        slash = p.rfind("/")
        d = p[:slash + 1] if slash >= 0 else ""
        cached = dir_cache.get(d)
        if cached is not None:
            return cached
        result = _classify_dir(d, asmdef_by_dir, hotfix_guids)
        dir_cache[d] = result
        return result

    return classify


def is_relevant(rel_path):
    """该改动是否需要做热更/非热更兼容性判定。"""
    p = rel_path.replace("\\", "/")
    if p in ALWAYS_NON_HOTFIX_FILES:
        return True
    if not p.lower().endswith(CODE_EXTS):
        return False
    return p.startswith("client/Assets/") or p.startswith("client/Packages/")


def staged_files():
    """git diff --cached --name-only --diff-filter=ACMR"""
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    return [line.strip() for line in out.stdout.splitlines() if line.strip()]


def main():
    # merge 提交跳过：避免对合并提交误报
    merge_head = subprocess.run(
        ["git", "rev-parse", "--verify", "-q", "MERGE_HEAD"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    if merge_head.stdout.strip():
        return 0

    # 早退 1：没有 staged 改动
    files = staged_files()
    if not files:
        return 0

    # 早退 2：staged 里没有需要判定的 client 代码（提前过滤，避免无谓的 asmdef 扫描）
    relevant = [f for f in files if is_relevant(f)]
    if not relevant:
        return 0

    # 早退 3：特殊文件直接判非热更，无需扫 asmdef
    forced_non_hotfix = [f for f in relevant if f.replace("\\", "/") in ALWAYS_NON_HOTFIX_FILES]
    to_classify = [f for f in relevant if f.replace("\\", "/") not in ALWAYS_NON_HOTFIX_FILES]

    non_hotfix = list(forced_non_hotfix)

    if to_classify:
        asmdef_by_dir, hotfix_guids, external_hotfix_roots = collect_asmdef_index()
        if not hotfix_guids and not external_hotfix_roots:
            sys.stderr.write(
                "[check_hotfix_changes] 警告：未从 HybridCLRSettings.asset 解析到任何热更 asmdef，跳过检查。\n")
            return 0
        classify = make_classifier(asmdef_by_dir, hotfix_guids, external_hotfix_roots)
        for f in to_classify:
            if classify(f) == "non-hotfix":
                non_hotfix.append(f)

    for f in non_hotfix:
        print(f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
