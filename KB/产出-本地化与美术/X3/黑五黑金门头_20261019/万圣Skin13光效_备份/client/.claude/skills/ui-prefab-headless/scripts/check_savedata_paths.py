#!/usr/bin/env python3
"""校验 UISaveData 的 (Path, LocalID) 与 prefab 实际层级是否一致。

判据一句话：**每条记录的 `LocalID` 指向的节点，其实际完整路径必须等于登记的 `Path`。**

为什么需要它 —— 移动节点的脚手架通常完全不碰 SaveData。实证 2026-08-27：
`_MOGen/MealGalleryEntryMovePatcher.cs:62` 一句 `btn.SetParent(craft, false)` 把
`BtnMealGallery` 从 `BG/OrderTitle/` 挪到 `CraftContent/`，而该文件引用 `UISaveData` **0 次**。
于是 SaveData 的 `Path` 停在旧位置，成为死路径。

**两种流程下发作方式相反**，所以只防一边必然漏：

    无头流程（不触发 CheckAndFixData）
      → codegen 按旧 Path 生成 FindByFullPath → 运行时 `AddListener child is null!`（有报错）
    人工打开 prefab（触发 CheckAndFixData 自愈）
      → Path 被修好，但若该节点没挂 Type 对应组件，整条组件记录被**静默删除**（无报错）

为什么不靠工程自带的 `CheckAndFixData` 兜底（三条，均 2026-08-27 读源码实证）：
  ① 它只挂在 `PrefabStage.prefabStageOpened` 链上，无头三条路（LoadAssetAtPath /
     LoadPrefabContents / UnityMCP）都不走 PrefabStage，`sWindowData` 始终为 null；
  ② 它的修正**不落盘** —— `UIGeneratorMain.cs` 全文无 `SetDirty` / `SaveAssets`，
     修正只活在内存里，而无头流程读磁盘；
  ③ 它返回 void，且现有三个调用方都丢弃结果 —— 修了什么外部无从得知。

用法:
    python check_savedata_paths.py                    # 全量扫描所有 SaveData
    python check_savedata_paths.py UIManufacture      # 只查一个界面
    python check_savedata_paths.py --list-unresolved  # 连"无法判定"的也列出来

退出码: 0 = 无不一致; 1 = 有不一致; 2 = 执行出错

能力边界（**必读，否则会误信阴性结论**）：
  嵌套 prefab 实例内部节点的名字存在于外层的 `m_Modifications` 里，不在本文件的
  `m_Name` 字段（skill §4-E 记载的坑）。这类节点本脚本**判不了**，会归入
  "无法判定"而**不是**"一致"。所以「0 不一致」只代表"可判定的部分都一致"。
"""

import argparse
import io
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SD_DIR = "client/Assets/Editor/UITools/SaveData"
RE_BLOCK = re.compile(r"^--- !u!(\d+) &(-?\d+)")
RE_NAME = re.compile(r"^\s*m_Name: (.*)$", re.M)
RE_GO = re.compile(r"^\s*m_GameObject: \{fileID: (-?\d+)\}", re.M)
RE_FATHER = re.compile(r"^\s*m_Father: \{fileID: (-?\d+)\}", re.M)
# SaveData 里成对出现的 Path / LocalID
RE_REC = re.compile(r"^\s*- Path: (.+?)\s*\n\s*LocalID: (-?\d+)", re.M)


def read(path):
    # newline=None 统一换行：CRLF 会把 \r 带进值里（skill §4-E 记载的 Windows 坑）
    return io.open(path, encoding="utf-8", errors="replace", newline=None).read()


def unquote(s):
    """去掉 YAML 的引号包裹。

    ⚠ 不做这一步会大批假阳性：节点名**末尾带空格**时（工程里真实存在，如
    `'BottomCompositeState '`），YAML 会给值加单引号 —— 而 SaveData 的 Path 是
    给**整条路径**加引号、prefab 的 m_Name 是给**单个名字**加引号，直接比就永远不等。
    """
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    return s


def parse_blocks(text):
    """把 prefab 切成 fileID -> 块文本。"""
    blocks, cur, buf = {}, None, []
    for line in text.splitlines():
        m = RE_BLOCK.match(line)
        if m:
            if cur:
                blocks[cur] = "\n".join(buf)
            cur, buf = m.group(2), []
        else:
            buf.append(line)
    if cur:
        blocks[cur] = "\n".join(buf)
    return blocks


def full_path(blocks, rt_id):
    """从 Transform fileID 沿 m_Father 链拼出完整路径；拼不出返回 None。"""
    parts, cur, guard = [], rt_id, 0
    while cur and guard < 64:          # guard 防 m_Father 成环
        guard += 1
        blk = blocks.get(cur)
        if blk is None:
            return None
        go = RE_GO.search(blk)
        if not go:
            return None
        go_blk = blocks.get(go.group(1))
        if go_blk is None:
            return None
        n = RE_NAME.search(go_blk)
        if not n or not n.group(1).strip():
            return None                # 嵌套实例内部节点：名字在 m_Modifications 里，判不了
        parts.append(unquote(n.group(1)))
        f = RE_FATHER.search(blk)
        cur = f.group(1) if f and f.group(1) != "0" else None
    return "/".join(reversed(parts))


_PREFAB_INDEX = None


def prefab_index():
    """prefab 名 → 路径 的索引，进程内只建一次。

    原来 find_prefab() 每个名字起一次 `git ls-files '*/<name>.prefab'` ——
    单次调用 20-40ms 全是进程启动；本闸按 SaveData 资产逐个调，全量扫描会起上千次进程
    （pre-commit 侧更是每提交一个 prefab 就整跑一遍，实测 60 个 prefab ≈ 18.5s）。
    """
    global _PREFAB_INDEX
    if _PREFAB_INDEX is None:
        out = subprocess.run(["git", "ls-files", "*.prefab"],
                             capture_output=True, text=True).stdout.splitlines()
        idx = {}
        for p in out:
            p = p.strip()
            if "/" in p and p.endswith(".prefab"):
                idx.setdefault(os.path.basename(p)[:-len(".prefab")], p)
        _PREFAB_INDEX = idx
    return _PREFAB_INDEX


def find_prefab(name):
    # 语义等价：原写法 `git ls-files '*/<name>.prefab'` 取首个命中，且路径必含目录分隔符
    return prefab_index().get(name)

def check_one(asset_path, list_unresolved):
    name = os.path.basename(asset_path)[:-len(".asset")]
    prefab = find_prefab(name)
    if not prefab or not os.path.exists(prefab):
        return None                    # 没有同名 prefab，跳过（Widget 等可能如此）

    blocks = parse_blocks(read(prefab))
    bad, unresolved, ok = [], [], 0
    for path, lid in RE_REC.findall(read(asset_path)):
        actual = full_path(blocks, lid)
        if actual is None:
            unresolved.append((path, lid))
        elif actual != unquote(path):
            bad.append((unquote(path), actual, lid))
        else:
            ok += 1

    if bad or (list_unresolved and unresolved):
        print(f"\n[{name}]  {prefab}")
        for want, actual, lid in bad:
            print(f"  ✗ LocalID {lid}")
            print(f"      登记 Path: {want}")
            print(f"      实际路径 : {actual}")
        if list_unresolved:
            for want, lid in unresolved:
                print(f"  ? LocalID {lid} 无法判定（嵌套实例内部节点）: {want}")
    return len(bad), len(unresolved), ok


def main():
    ap = argparse.ArgumentParser(description="校验 UISaveData 的 Path 与 prefab 实际层级是否一致")
    ap.add_argument("name", nargs="*",
                    help="只查这些界面（如 UIManufacture；可给多个，同一进程内跑完）；缺省查全部")
    ap.add_argument("--list-unresolved", action="store_true",
                    help="连「无法判定」的条目也列出（嵌套实例内部节点）")
    args = ap.parse_args()

    if not os.path.isdir(SD_DIR):
        print(f"[错误] 找不到 {SD_DIR} —— 请在仓库根运行")
        return 2

    # 支持一次给多个界面：hooks 侧原本每个界面起一次进程（60 个 ≈ 12s，进程启动占大头），
    # 批量后同一进程内跑完（同一批 ≈ 0.3s）。单个名字时的输出与返回码与原来完全一致。
    names = list(args.name)
    if not names:
        assets = [os.path.join(SD_DIR, f) for f in sorted(os.listdir(SD_DIR)) if f.endswith(".asset")]
    else:
        assets = [os.path.join(SD_DIR, nm + ".asset") for nm in names]

    tb = tu = to = files = 0
    for a in assets:
        if not os.path.exists(a):
            print(f"[错误] 没有 {a}")
            return 2
        r = check_one(a, args.list_unresolved)
        if r is None:
            continue
        files += 1
        tb, tu, to = tb + r[0], tu + r[1], to + r[2]

    print(f"\n扫描 {files} 组 (SaveData, prefab)：一致 {to} / **不一致 {tb}** / 无法判定 {tu}")
    if tb:
        print("\n修法（别指望 CheckAndFixData 兜底，理由见本文件头部）：")
        print("  把该条记录的 Path 改成「实际路径」，再重跑 codegen —— **Auto 产物的 diff 应只出现路径字符串那一行**。")
        print("  根治：移动已导出节点的脚手架，必须在同一次操作里同步 SaveData 的 Path。")
    if tu:
        print(f"\n注意：{tu} 条无法判定（嵌套实例内部节点，名字在外层 m_Modifications 里）。")
        print("  「不一致 0」只代表可判定的部分都一致，不等于全都没问题。")
    return 1 if tb else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
