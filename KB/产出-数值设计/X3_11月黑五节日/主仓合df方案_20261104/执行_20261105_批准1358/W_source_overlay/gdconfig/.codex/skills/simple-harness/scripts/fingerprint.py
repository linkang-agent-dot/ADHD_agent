#!/usr/bin/env python3
"""
文件指纹 — 计算/比较任务声明产物（`output_files`）的内容指纹。

目的：审计阶段用 `git diff` 检测变更时，一旦产物文件不在 git 跟踪范围
（典型场景：配置表产出落到独立目录），会出现"diff 显示无变更 → 审计误判未完成"。
本模块在 worker 启动前后各采集一次指纹（sha256 + size + mtime + exists），
做显式 diff 生成 change_report，auditor 据此判断是否实际产生了变更，
彻底摆脱对 git 跟踪状态的依赖。

接口:
    compute_fingerprint(work_dir, rel_paths) -> dict    # 采集
    diff_fingerprints(before, after)          -> dict   # 变更报告
    serialize_fingerprint(fp)                 -> dict   # 落盘用
    deserialize_fingerprint(obj)              -> dict   # 读盘用

设计选择:
  - 只对 rel_paths 中显式声明的路径取指纹；不扫描整个工作区（避免误报噪音）。
  - 支持目录：目录下的文件递归纳入指纹，按相对路径排序。
  - 大文件用流式 sha256，避免把几百 MB 一次塞进内存。
  - 符号链接：不跟随，记录其指向（方便排查状态诡异的情况）。
  - 读取失败（权限 / 断链 / 临时锁）按 exists=True but error 记录，
    调用方能区分"未创建"与"存在但读不出来"。
"""

import hashlib
import os
from typing import Dict, Iterable, List, Optional

# 流式 hash 的块大小：64 KiB 是磁盘 IO 与 Python 循环开销的常见甜点
_HASH_CHUNK_SIZE = 64 * 1024

# 单文件大小软上限：超过此阈值仅记录 size/mtime，不算 sha256。
# 审计需要的是"文件内容变了吗"，超大文件的 size/mtime 变化已经足够有信号量；
# 避免审计前对几 GB 文件做全量 hash 拖慢任务流水线。
_HASH_SIZE_CAP_BYTES = 256 * 1024 * 1024  # 256 MiB


class FingerprintError(Exception):
    """指纹采集过程中的可恢复错误，调用方应继续处理其他路径。"""


def compute_fingerprint(
    work_dir: str,
    rel_paths: Iterable[str],
) -> Dict[str, dict]:
    """对 work_dir 下的 rel_paths 采集指纹。

    Args:
        work_dir: 指纹路径的 base，绝对路径
        rel_paths: 相对 work_dir 的路径列表，可以是文件也可以是目录

    Returns:
        dict[相对路径] -> entry；entry 字段：
          - exists: bool
          - size: int|None（字节）
          - sha256: str|None（十六进制；大文件或读失败为 None）
          - mtime: float|None（Unix 时间戳，秒）
          - is_dir: bool
          - is_symlink: bool
          - link_target: str|None（当 is_symlink=True 时）
          - error: str|None（读取失败原因）

    注意:
      - 键统一使用 POSIX 分隔符 `/`，保证跨平台可比（Windows 反斜杠会被规一化）。
      - 同一个 rel_path 指向的目录会被展开为多个条目（每个子文件一条），
        目录本身不单独登记 —— 因为"目录存在 & 没内容"与"目录不存在"
        在业务判断上价值极低，反而容易误报。
    """
    fingerprint: Dict[str, dict] = {}
    for rel_path in rel_paths:
        if not rel_path:
            continue
        normalized = rel_path.replace("\\", "/").strip("/")
        if not normalized:
            continue
        abs_path = os.path.join(work_dir, normalized)
        _collect(abs_path, normalized, fingerprint)
    return fingerprint


def diff_fingerprints(
    before: Dict[str, dict],
    after: Dict[str, dict],
) -> dict:
    """比较前后两次指纹，生成变更报告。

    Returns:
        {
            "added":     [rel_path, ...]       # before 不存在或 exists=False；after exists=True
            "removed":   [rel_path, ...]       # 反之
            "modified":  [rel_path, ...]       # 两次都存在，但 size/sha256/mtime 有差异
            "unchanged": [rel_path, ...]       # 两次指纹完全一致
            "errors":    [{"path": ..., "where": "before"|"after", "error": ...}, ...]
            "any_change": bool                 # added/removed/modified 任一非空
            "change_count": int
        }
    """
    added: List[str] = []
    removed: List[str] = []
    modified: List[str] = []
    unchanged: List[str] = []
    errors: List[dict] = []

    # 采集错误透出，让审计上下文能看到"两次采样都有问题"这种诡异状态
    for path, entry in before.items():
        if entry.get("error"):
            errors.append({"path": path, "where": "before", "error": entry["error"]})
    for path, entry in after.items():
        if entry.get("error"):
            errors.append({"path": path, "where": "after", "error": entry["error"]})

    all_paths = set(before.keys()) | set(after.keys())
    for path in sorted(all_paths):
        b = before.get(path)
        a = after.get(path)
        b_exists = bool(b and b.get("exists"))
        a_exists = bool(a and a.get("exists"))

        if not b_exists and a_exists:
            added.append(path)
        elif b_exists and not a_exists:
            removed.append(path)
        elif b_exists and a_exists:
            if _entries_differ(b, a):
                modified.append(path)
            else:
                unchanged.append(path)
        # 两次都不存在：跳过（可能只是声明了但任务本就不需要产出）

    change_count = len(added) + len(removed) + len(modified)
    return {
        "added": added,
        "removed": removed,
        "modified": modified,
        "unchanged": unchanged,
        "errors": errors,
        "any_change": change_count > 0,
        "change_count": change_count,
    }


def serialize_fingerprint(fingerprint: Dict[str, dict]) -> dict:
    """序列化为可 JSON 落盘的结构。目前 entries 本身已经 JSON 友好，
    这里统一在外层加 `version` 字段，方便未来 schema 升级。"""
    return {
        "version": 1,
        "entries": fingerprint,
    }


def deserialize_fingerprint(obj: dict) -> Dict[str, dict]:
    """反向：从 JSON 对象还原 dict。version 不匹配时返回空 dict，
    让调用方走"无 baseline"路径而不是炸掉整个审计流水线。"""
    if not isinstance(obj, dict):
        return {}
    if obj.get("version") != 1:
        return {}
    entries = obj.get("entries")
    if not isinstance(entries, dict):
        return {}
    return entries


# ---------------------------------------------------------------------------
# 内部工具
# ---------------------------------------------------------------------------

def _collect(abs_path: str, rel_path: str, out: Dict[str, dict]) -> None:
    """对单个路径采集指纹，追加到 out。
    目录会展开，文件直接登记，断链/错误用 error 字段记录。"""
    try:
        st = os.lstat(abs_path)
    except FileNotFoundError:
        out[rel_path] = {
            "exists": False,
            "size": None,
            "sha256": None,
            "mtime": None,
            "is_dir": False,
            "is_symlink": False,
            "link_target": None,
            "error": None,
        }
        return
    except OSError as e:
        out[rel_path] = _error_entry(str(e))
        return

    is_symlink = os.path.islink(abs_path)
    if is_symlink:
        link_target: Optional[str]
        try:
            link_target = os.readlink(abs_path)
        except OSError as e:
            link_target = None
            out[rel_path] = _error_entry("readlink failed: {}".format(e))
            return
        # 符号链接本身登记，不跟随
        out[rel_path] = {
            "exists": True,
            "size": None,
            "sha256": None,
            "mtime": st.st_mtime,
            "is_dir": False,
            "is_symlink": True,
            "link_target": link_target,
            "error": None,
        }
        return

    if os.path.isdir(abs_path):
        # 递归展开目录到文件条目。
        # followlinks=True 跟随符号链接；用 seen_inodes 手动检测循环
        # （Python 的 os.walk 不做循环检测，需自行跟踪已访问目录的 (dev, inode) 对）。
        seen_inodes: set = set()
        for root, _dirs, files in os.walk(abs_path, followlinks=True):
            try:
                root_stat = os.stat(root)
                inode_key = (root_stat.st_dev, root_stat.st_ino)
            except OSError:
                inode_key = None
            if inode_key is not None:
                if inode_key in seen_inodes:
                    _dirs[:] = []  # 剪枝：跳过已访问目录，防止无限循环
                    continue
                seen_inodes.add(inode_key)
            for fname in sorted(files):
                child_abs = os.path.join(root, fname)
                child_rel_fs = os.path.relpath(child_abs, abs_path)
                child_rel = "{}/{}".format(rel_path, child_rel_fs.replace("\\", "/"))
                _collect_file(child_abs, child_rel, out)
        return

    # 普通文件
    _collect_file(abs_path, rel_path, out)


def _collect_file(abs_path: str, rel_path: str, out: Dict[str, dict]) -> None:
    try:
        st = os.stat(abs_path)
    except OSError as e:
        out[rel_path] = _error_entry(str(e))
        return

    size = st.st_size
    mtime = st.st_mtime
    sha: Optional[str] = None
    error: Optional[str] = None

    if size > _HASH_SIZE_CAP_BYTES:
        # 超大文件：用 size/mtime 作为变更信号，跳过 hash
        error = "size {} exceeds hash cap {}".format(size, _HASH_SIZE_CAP_BYTES)
    else:
        try:
            sha = _sha256_stream(abs_path)
        except OSError as e:
            error = "hash failed: {}".format(e)

    out[rel_path] = {
        "exists": True,
        "size": size,
        "sha256": sha,
        "mtime": mtime,
        "is_dir": False,
        "is_symlink": False,
        "link_target": None,
        "error": error,
    }


def _sha256_stream(abs_path: str) -> str:
    h = hashlib.sha256()
    with open(abs_path, "rb") as f:
        while True:
            chunk = f.read(_HASH_CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _error_entry(msg: str) -> dict:
    """exists=True 表示"有 stat 信息但某步失败"，调用方可看到 error 字段。"""
    return {
        "exists": True,
        "size": None,
        "sha256": None,
        "mtime": None,
        "is_dir": False,
        "is_symlink": False,
        "link_target": None,
        "error": msg,
    }


def _entries_differ(a: dict, b: dict) -> bool:
    """决定两个 entry 是否算"实质变更"。

    判定顺序:
      1. 如果两边都有 sha256 且不相等 → 变更
      2. 两边都无 sha256（大文件/error）时，回退到 size + mtime 比较
      3. 只有一边有 sha256（例如前后某次大文件超限）→ 视为变更（保守）
      4. is_symlink / link_target 差异也算变更
    """
    if a.get("is_symlink") != b.get("is_symlink"):
        return True
    if a.get("is_symlink") and b.get("is_symlink"):
        return a.get("link_target") != b.get("link_target")

    sa = a.get("sha256")
    sb = b.get("sha256")
    if sa is not None and sb is not None:
        return sa != sb
    if sa is None and sb is None:
        # 两次都无 hash：降级比较 size + mtime
        if a.get("size") != b.get("size"):
            return True
        # mtime 浮点等比较：允许 1us 误差
        ma = a.get("mtime") or 0
        mb = b.get("mtime") or 0
        return abs(ma - mb) > 1e-6
    # 一边有 hash 一边没有（罕见，通常是环境差异）
    return True
