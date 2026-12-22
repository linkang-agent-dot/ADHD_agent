#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unity 资产 GUID 完整性检查 —— 三道闸，按成本分档挂在不同 hook 上。

日常 --range：只查 .mat / .prefab 新增或变化的引用，以及新增 .meta 撞号。
GUID 撞号只告警，不阻断提交；新增悬空引用仍按阻断处理。
共享索引不自动修改；补齐结果自动保存到 Git 私有目录的 x3-guid-cache-v1.sqlite3，
不纳入提交。Git 内容按 blob ID 复用，本机文件按修改时间/大小/文件身份验证后复用。
不扫描 .meta GUID 变更后所有未修改的引用；这类检查与其余引用资源类型走 --full。
--staged 只检查暂存的 mat/prefab 引用变化和新增 .meta；合并时剔除父提交已有引用。
日常提交按 Git blob 的引用次数比较，不生成整份材质/Prefab 文本差异。
共享引用索引用 --write-ref-cache 从 HEAD 更新；检测只补齐本机缓存，不改共享文件。
命令行暂存/范围检测由独立父进程限制总耗时 15 秒，超时终止检测进程树并返回 3；
pre-commit 对超时告警并放行，检测仍未完成。手工生成共享索引不受此总时限约束。

## 它拦什么

Unity 的资产引用全靠 `.meta` 里的 GUID。从 X2/P2 把资源**连 .meta 原样拷贝**进来时，
两份不同的资产会持有同一个 GUID；Unity 检测到重复后会**自动重分配**其中一份的 GUID 并
写回 .meta，而**引用侧（.prefab/.mat/.asset）不会跟着改** —— 于是引用被静默"劫持"到
另一份资产上，或者变成悬空。这类故障不报错、不崩溃，只是渲染成洋红或不显示。

实证（2026-09-18 排查，四个时点）：
  08-21 b5e5deec26d  从 P2 连 .meta 拷 Res/UI/ActvAC/**，与弹弹乐 4 个资产 GUID 撞号；
                     同批 14 个材质的 m_Shader 指向工程内不存在的 1bdf97af   <- 闸 A / 闸 B
  09-11 99b330bd909  Unity 自动重分配那 4 个 .meta 的 GUID，被顺手 git add 进一个标题为
                     「卫星战场玩法迁移 - 服务器」的提交，说明里五条变更无一提及    <- 闸 C
  09-16 9d9c967f911  MR 合入 dev，弹弹乐 7 个奖励槽的落球特效全部变洋红        <- 本地 hook 拦不住，见下
  ——   引用侧始终没跟随重分配                                              <- 闸 C

## 三道闸与成本

  闸 C（--full --staged）  .meta 的 guid 行被改了，而旧 GUID 仍有引用 → 引用没跟随。
                    成本**只与本次被改的 GUID 数成正比**，零变更时零开销（连索引都不建）。
                    完整体检时显式开启，日常暂存检测不扫描全局旧引用。

  闸 A（--range）   新增的 .meta 与工程内既有资产 GUID 撞号。
  闸 B（--range）   新增/修改的资源文件引用了解析不到的 GUID。
                    日常 pre-commit 运行 A+B，只查暂存快照；引用计数与声明按 blob ID 缓存。
                    两者复用工程内的共享索引；未命中的 blob 批量读取实际内容，
                    Library/PackageCache 按引用 GUID 验证提示路径，失效时再全扫本机包。
                    pre-push 不重复运行 GUID 检测；合并后体检由 GUID_CHECK_INCOMING=1 显式开启。

## 为什么闸 B 必须限定范围而不是全量扫

全仓存量悬空引用有几百处（AcTemp/ 等 X2 留档目录尤其多），全量报会恒红、进而被无视。
`--range` 只看给定 commit 范围内**新增或修改**的资源文件，天然绕开存量，不需要维护
baseline 文件（baseline 会漂移，且没人记得更新）。

## 拦不住的路径（诚实声明）

**MR 在 GitLab 服务端合并，不过任何本地 hook** —— 上面 09-16 那次正是这条路径。
本地 hook 只能拦住"引入方"（拷资源进来时、Unity 改了 .meta 被顺手 add 时），
要堵 MR 这一层必须在 CI 里跑 `--range`。

## 用法

  # 日常闸 A+B —— 检查暂存区（pre-commit）
  python .githooks/check_guid_integrity.py --staged

  # 闸 A+B —— 检查一个 commit 范围（CI / 手动体检）
  python .githooks/check_guid_integrity.py --range origin/dev..HEAD

  # 三道闸全跑
  python .githooks/check_guid_integrity.py --staged --range origin/dev..HEAD

  # 完整体检（包含所有引用资源类型和 .meta 变更遗留引用，成本较高）
  python .githooks/check_guid_integrity.py --full --range origin/dev..HEAD

  # 更新随工程共享的索引（Git 资源来自 HEAD；包路径仅作提示，检测时验证内容）
  python .githooks/check_guid_integrity.py --write-meta-cache
  # .githooks/guid_meta_cache.json 可随代码提交；旧索引依然安全，仅命中率会下降。
  python .githooks/check_guid_integrity.py --write-ref-cache
  # .githooks/guid_ref_cache.json 只记录 HEAD 的 mat/prefab 引用计数；检测不自动改写。

exit 0 = 通过（或只有 NOTICE）；exit 1 = 有 BLOCKING；exit 2 = 环境/参数问题；
exit 3 = 超时未完成（pre-commit 仅告警，继续后续检查与提交）。
"""

import argparse
import codecs
import json
import collections
import os
import re
import signal
try:
    import sqlite3
except (ImportError, OSError):
    # 精简 Python 或 SQLite 动态库不可用时，只禁用本机持久缓存。
    sqlite3 = None
import subprocess
import sys
import tempfile
import threading
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor

# ---------------------------------------------------------------- 常量

# .meta 的 guid 在文件头部；引用侧则写成 `guid: <32hex>` 夹在 {fileID: N, guid: X, type: N} 里
RE_META_GUID = re.compile(r"^guid:\s*([0-9a-f]{32})", re.M)
RE_REF_GUID = re.compile(r"guid:\s*([0-9a-f]{32})")
# 与旧的逐 diff 行匹配等价：空白可含 Unicode，但不能跨 splitlines 的行边界。
RE_REF_LINE_GUID = re.compile(r"guid:[^\S\n\r\v\f\x1c-\x1e\x85\u2028\u2029]*([0-9a-f]{32})")
RE_REF_ASCII_GUID = re.compile(rb"guid:[ \t]*([0-9a-f]{32})")
RE_GUID_VALUE = re.compile(r"[0-9a-f]{32}")
RE_BLOB_ID = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")

# Unity 内置资产的 GUID，永远解析不到工程内文件，必须排除，否则满屏误报：
#   0000...0000  空引用
#   0000...f000...  unity default resources（内置 shader / mesh / font）
#   0000...e000...  unity builtin extra（Default-Material 等）
BUILTIN_GUIDS = {
    "0" * 32,
    "0000000000000000f000000000000000",
    "0000000000000000e000000000000000",
}

# 会引用别的资产的文件类型。.meta 不在内 —— 它只**声明**自己的 guid，
# 极少数 importer 字段（如 AssetBundle 依赖）虽含 guid，但不属于本闸判据。
ALL_REF_EXTS = (".prefab", ".mat", ".asset", ".unity", ".anim", ".controller", ".playable", ".spriteatlas")
REF_EXTS = (".prefab", ".mat")

ASSETS_ROOT = "client/Assets"

# 建 GUID 索引时必须覆盖的根。⚠️ 少一个就会大量误报：
# 材质/prefab 合法地引用**包内**资产（URP 的 shader、UI Extensions 的
# UIParticleSystem、Spine 的 runtime 材质…），这些资产的 .meta 在 Packages/ 或
# Library/PackageCache/ 下而不在 Assets/ 下。只扫 Assets 会把它们全判成悬空。
# 实证 2026-09-18：只扫 client/Assets 得 GUID 4.4 万个，加上另两个根后 5.7 万个 ——
# 差出来的 1.3 万个正是包内资产，其中就有 UIParticleSystem.cs（AC 特效的材质持有者）。
# Library/PackageCache 不进 git，但 GUID 解析是**本地行为**，判悬空必须按本地实际可见的
# 资产来算，否则 CI 与本地结论会不一致。
INDEX_ROOTS = ("client/Assets", "client/Packages", "client/Library/PackageCache")
META_CACHE = ".githooks/guid_meta_cache.json"
REF_CACHE = ".githooks/guid_ref_cache.json"
TRACKED_ROOTS = INDEX_ROOTS[:2]

# 排除目录 —— ⚠️ **只影响「判定」，绝不影响「索引」**。这两件事必须分开，混为一谈会大量误报：
#   索引（guid -> 资产）必须**全量**，因为 GUID 解析是全局的：工程内的资产完全合法地引用
#     Plugins/ 里的第三方脚本。实证 2026-09-18 假阳性回放：初版把 Plugins/ 一起排除出索引，
#     结果新增的 Res/Config/FunctionJump/GuideTradeSurcharge.asset 因 m_Script 指向
#     Plugins/ThirdParty/Behavior Designer/Runtime/ExternalBehaviorTree.cs 被报成悬空 —— 纯误拦。
#   判定才用得上排除：AcTemp/ 是 X2/P2 留档、不参与构建，其存量悬空是历史欠债，不该拦新提交；
#     Plugins/ 的 GUID 由第三方自己管，撞号也轮不到我们拦。
EXCLUDED_PREFIXES = (
    "client/Assets/AcTemp/",
    "client/Assets/Plugins/",
)


# ---------------------------------------------------------------- 基础设施

GIT_TIMEOUT_SECONDS = 15


class GitTimeoutError(OSError):
    """环境超时不等于检测通过，也不能触发更慢的全扫回退。"""


def run_git_process(*args, **kwargs):
    try:
        return subprocess.run(*args, timeout=GIT_TIMEOUT_SECONDS, **kwargs)
    except subprocess.TimeoutExpired as exc:
        raise GitTimeoutError("Git 子进程超过 %s 秒，检测未完成" % GIT_TIMEOUT_SECONDS) from exc


@contextmanager
def streaming_git(args, **kwargs):
    # 管道逐行读取没有 timeout；独立定时器终止 Git，使读取返回。
    with subprocess.Popen(args, **kwargs) as process:
        expired = threading.Event()
        def expire():
            expired.set()
            try:
                process.kill()
            except OSError:
                pass
        timer = threading.Timer(GIT_TIMEOUT_SECONDS, expire)
        timer.daemon = True
        timer.start()
        try:
            yield process
        finally:
            # 解析异常/提前结束也要关闭子进程，避免 __exit__ 一直等待。
            if process.poll() is None:
                process.kill()
            process.wait()
            timer.cancel()
            timer.join()
        if expired.is_set():
            raise GitTimeoutError("Git 子进程超过 %s 秒，检测未完成" % GIT_TIMEOUT_SECONDS)


def run_git(args, cwd=None):
    """跑 git，返回 stdout 文本。失败返回 None（调用方自行决定降级策略）。"""
    try:
        out = run_git_process(
            ["git"] + args,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    except GitTimeoutError:
        raise
    except OSError:
        return None
    if out.returncode != 0:
        return None
    return out.stdout.decode("utf-8", "replace")


def repo_root():
    out = run_git(["rev-parse", "--show-toplevel"])
    return out.strip() if out else None


def is_excluded(path):
    return any(path.startswith(p) for p in EXCLUDED_PREFIXES)


def filesystem_path(path):
    """Windows SDK 包路径常超过 260 字符；目录遍历和实际头部核实使用同一长路径形式。"""
    path = os.fspath(path)
    if os.name != "nt":
        return path
    full = os.path.abspath(path)
    if full.startswith("\\\\?\\"):
        return full
    if full.startswith("\\\\"):
        return "\\\\?\\UNC\\" + full[2:]
    return "\\\\?\\" + full


def git_bytes(root, args):
    result = run_git_process(["git"] + args, cwd=root, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=False)
    if result.returncode != 0:
        raise OSError(result.stderr.decode("utf-8", "replace"))
    return result.stdout


def write_meta_cache(root):
    """从 HEAD 生成可跨机器复用的 blob -> GUID 索引，不收录本机未提交的改动。

    blob ID 是 Git 内容哈希，不依赖绝对路径、mtime 或换行格式。缓存陈旧时仅
    未命中的 blob 需要读磁盘；不必每次资源改动都重新提交整份索引。
    """
    paths = {}
    for row in git_bytes(root, ["ls-tree", "-rz", "HEAD", "--"] + list(TRACKED_ROOTS)).split(b"\0"):
        if not row:
            continue
        info, path = row.split(b"\t", 1)
        mode, kind, oid = info.split()
        if kind == b"blob" and mode in (b"100644", b"100755") and path.endswith(b".meta"):
            paths[path.decode("utf-8", "surrogateescape")] = oid.decode("ascii")
    entries = dict.fromkeys(paths.values())
    result = run_git_process(
        ["git", "grep", "-I", "--null", "-e", "^guid:", "HEAD", "--"]
        + [":(glob)" + sub + "/**/*.meta" for sub in TRACKED_ROOTS],
        cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if result.returncode not in (0, 1):
        raise OSError(result.stderr.decode("utf-8", "replace"))
    for row in result.stdout.splitlines():
        if b"\0" not in row:
            continue
        path, line = row.split(b"\0", 1)
        oid = paths.get(path.decode("utf-8", "surrogateescape").removeprefix("HEAD:"))
        match = RE_META_GUID.search(line.decode("utf-8", "replace"))
        if oid and match:
            entries[oid] = match.group(1)
    target = os.path.join(root, META_CACHE)
    # 写完整后替换，避免中断留下半份 JSON。
    temporary = target + ".tmp"
    # 包缓存不受 Git 管理：只保存查找提示，使用前仍验证实际文件头。
    package_idx, _ = build_meta_index(root, use_cache=False, roots=INDEX_ROOTS[2:])
    packages = {guid: [p.removeprefix("[pkg] ") + ".meta" for p in owners]
                for guid, owners in package_idx.items()}
    with open(temporary, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"version": 1, "blobs": entries, "packages": packages},
                  fh, sort_keys=True, indent=2)
        fh.write("\n")
    os.replace(temporary, target)
    print("[guid] 已生成共享索引：%s（%d 个 .meta blob）" % (META_CACHE, len(entries)))


class LocalMetaCache:
    """共享索引作为底稿；本机补齐结果存在当前 worktree 的 Git 私有目录。

    Git 声明按不可变 blob ID 缓存；未暂存/未跟踪文件按本机 stat 指纹缓存。
    两类结果分表，绝不把工作区 GUID 写到暂存 blob ID 下。
    缓存写入失败只影响速度，不影响检测结果。
    """
    def __init__(self, root, load_shared=True):
        self.root = root
        self.blobs = {}
        self.local_blobs = None
        self.pending_blobs = {}
        self.package_hints = {}
        self.files = None
        self.pending_files = {}
        self.shared_references = None
        self.references = {}
        self.local_references = None
        self.pending_references = {}
        self.connection = None
        try:
            if load_shared:
                with open(os.path.join(root, META_CACHE), encoding="utf-8") as fh:
                    shared = json.load(fh)
                if shared.get("version") == 1 and isinstance(shared.get("blobs"), dict):
                    # OID 来自 Git；只验证实际命中的值，不遍历检查从未使用的缓存键。
                    self.blobs = shared["blobs"]
                if shared.get("version") == 1 and isinstance(shared.get("packages"), dict):
                    self.package_hints = shared["packages"]
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        if sqlite3 is None:
            return
        try:
            name = git_bytes(root, ["rev-parse", "--git-path", "x3-guid-cache-v1.sqlite3"]).decode().strip()
            self.path = os.path.abspath(os.path.join(root, name))
            self.connection = sqlite3.connect(self.path, timeout=0.1)
            # 缓存不承担提交数据的持久化：允许掉电后重新补齐，但仍保持事务一致性。
            self.connection.execute("PRAGMA journal_mode=WAL")
            self.connection.execute("PRAGMA synchronous=NORMAL")
            self.connection.execute("BEGIN")
            self.connection.execute("CREATE TABLE IF NOT EXISTS blobs (oid TEXT PRIMARY KEY, guid TEXT)")
            self.connection.execute("CREATE TABLE IF NOT EXISTS files "
                                    "(path TEXT PRIMARY KEY, stamp TEXT, guid TEXT)")
        except GitTimeoutError:
            self.disable()
            raise
        except (OSError, ValueError, sqlite3.Error):
            self.disable()

    def disable(self):
        if self.connection is not None:
            try:
                self.connection.close()
            except sqlite3.Error:
                pass
            self.connection = None

    def query(self, sql, values):
        if self.connection is None:
            return None
        try:
            return self.connection.execute(sql, values).fetchone()
        except sqlite3.Error:
            self.disable()
            return None

    def blob(self, oid):
        if oid in self.blobs:
            guid = self.blobs[oid]
            if guid is None or (isinstance(guid, str) and RE_GUID_VALUE.fullmatch(guid)):
                return True, guid
        if self.local_blobs is None:
            self.local_blobs = {}
            if self.connection is not None:
                try:
                    self.local_blobs = dict(self.connection.execute("SELECT oid, guid FROM blobs"))
                except sqlite3.Error:
                    self.disable()
        if oid in self.local_blobs:
            guid = self.local_blobs[oid]
            if guid is None or (isinstance(guid, str) and RE_GUID_VALUE.fullmatch(guid)):
                return True, guid
        return False, None

    def remember_blob(self, oid, guid):
        self.blobs[oid] = guid
        self.pending_blobs[oid] = guid

    def reference_counts(self, oid):
        if self.shared_references is None:
            self.shared_references = {}
            try:
                with open(os.path.join(self.root, REF_CACHE), encoding="utf-8") as fh:
                    shared = json.load(fh)
                if shared.get("version") == 1 and isinstance(shared.get("blobs"), dict):
                    self.shared_references = shared["blobs"]
            except (OSError, ValueError, TypeError, AttributeError):
                pass
            if self.connection is not None:
                try:
                    self.connection.execute("CREATE TABLE IF NOT EXISTS refs (oid TEXT PRIMARY KEY, counts TEXT)")
                except sqlite3.Error:
                    self.disable()
        if oid in self.references:
            return self.references[oid]
        counts = self.shared_references.get(oid)
        valid = valid_reference_counts(counts)
        if not valid:
            if self.local_references is None:
                self.local_references = {}
                if self.connection is not None:
                    try:
                        self.local_references = dict(self.connection.execute("SELECT oid, counts FROM refs"))
                    except sqlite3.Error:
                        self.disable()
            try:
                row = self.local_references.get(oid)
                counts = json.loads(row) if row is not None else None
            except (ValueError, TypeError):
                counts = None
            valid = valid_reference_counts(counts)
        if valid:
            self.references[oid] = counts
            return counts
        return None

    def remember_references(self, oid, counts):
        self.references[oid] = counts
        self.pending_references[oid] = counts

    def file_guid(self, rel, full=None):
        full = full if full is not None else os.path.join(self.root, rel)
        full = filesystem_path(full)
        def fingerprint(stat):
            # 读取会更新 atime，不能把访问时间当成文件内容变更。
            return ":".join(str(v) for v in (stat.st_mtime_ns, stat.st_ctime_ns,
                                            stat.st_size, stat.st_ino, stat.st_dev))
        if self.files is None:
            self.files = {}
            if self.connection is not None:
                try:
                    self.files = {path: (stamp, guid) for path, stamp, guid in
                                  self.connection.execute("SELECT path, stamp, guid FROM files")}
                except sqlite3.Error:
                    self.disable()
        row = self.files.get(rel)
        if row is not None and (row[1] is None or (isinstance(row[1], str) and RE_GUID_VALUE.fullmatch(row[1]))):
            if row[0] == fingerprint(os.stat(full)):
                return row[1]
        with open(full, "rb") as fh:
            # 首次补齐不需要先按路径 stat：从已打开的句柄取得同一文件的指纹。
            # 读完仍按路径核对，文件被替换或内容变更时不保存本次结果。
            stamp = fingerprint(os.fstat(fh.fileno()))
            match = RE_META_GUID.search(fh.read(200).decode("utf-8", "replace"))
        guid = match.group(1) if match else None
        after = os.stat(full)
        if stamp == fingerprint(after):
            self.files[rel] = (stamp, guid)
            self.pending_files[rel] = (stamp, guid)
        return guid

    def __enter__(self):
        return self

    def __exit__(self, *args):
        if self.connection is not None:
            try:
                self.connection.executemany("INSERT OR REPLACE INTO files VALUES (?, ?, ?)",
                                            ((path, stamp, guid) for path, (stamp, guid)
                                             in self.pending_files.items()))
                self.connection.executemany("INSERT OR REPLACE INTO blobs VALUES (?, ?)",
                                            self.pending_blobs.items())
                if self.pending_references:
                    self.connection.executemany("INSERT OR REPLACE INTO refs VALUES (?, ?)",
                                                ((oid, json.dumps(counts, separators=(",", ":")))
                                                 for oid, counts in self.pending_references.items()))
                self.connection.commit()
            except sqlite3.Error:
                pass
            self.disable()


def indexed_meta_guids(root, rows, cache):
    """从 index 的 blob 读取声明，自动将共享缓存未覆盖的结果保存到本机。"""
    records = {}
    for row in rows.split(b"\0"):
        # 数据来自 Git 的 ls-files --stage；未跟踪路径没有这一固定前缀。
        if not row.startswith((b"100644 ", b"100755 ")):
            continue
        info, path = row.split(b"\t", 1)
        if info.endswith(b" 0") and path.endswith(b".meta"):
            records[path.decode("utf-8", "surrogateescape")] = info[7:-2].decode("ascii")
    values = {}
    missing = []
    for oid in dict.fromkeys(records.values()):
        hit, guid = cache.blob(oid)
        if hit:
            values[oid] = guid
        else:
            missing.append(oid)
    if missing:
        # Git 原生批量搜索比 cat-file 逐对象响应快；重建头部仍严格只取前 200 字节。
        heads = {oid: b"" for oid in missing}
        for oid, line in blob_search_lines(root, missing, "", binary=True):
            if len(heads[oid]) < 200:
                heads[oid] += line[:200 - len(heads[oid])]
        for oid, head in heads.items():
            match = RE_META_GUID.search(head.decode("utf-8", "replace"))
            guid = match.group(1) if match else None
            values[oid] = guid
            cache.remember_blob(oid, guid)
    return {path: values[oid] for path, oid in records.items()}


def cached_meta_guids(root, meta_cache=None):
    """仅复用索引与工作区一致的普通文件；变更/冲突/未跟踪文件仍读磁盘。

    Git 根据本机 stat / 内容检查工作区变化；跨机器复用的是 blob ID，
    绝不复用另一台机器的时间戳。失败时回退原来的全量读取。
    """
    if meta_cache is None:
        with LocalMetaCache(root) as cache:
            return cached_meta_guids(root, cache)
    try:
        dirty = set(git_bytes(root, ["diff-files", "--name-only", "-z", "--"]
                              + list(TRACKED_ROOTS)).split(b"\0"))
        # 不传 --exclude-standard：未跟踪及被忽略的 .meta 都要覆盖，保持原扫描语义。
        rows = git_bytes(root, ["ls-files", "--stage", "--others", "-z", "--"]
                         + [":(glob)" + sub + "/**/*.meta" for sub in TRACKED_ROOTS])
        paths = set()
        for row in rows.split(b"\0"):
            if not row:
                continue
            if not re.match(rb"^[0-7]{6} [0-9a-f]+ [0-3]\t", row):
                paths.add(row.decode("utf-8", "surrogateescape"))
                continue
            info, path = row.split(b"\t", 1)
            paths.add(path.decode("utf-8", "surrogateescape"))
        indexed = indexed_meta_guids(root, rows, meta_cache)
        result = {path: guid for path, guid in indexed.items()
                  if path.encode("utf-8", "surrogateescape") not in dirty}
        return result, paths
    except GitTimeoutError:
        raise
    except (OSError, ValueError, TypeError, AttributeError):
        return {}, None


class PackageGuidLookup:
    """提示按实际文件验证；暂存检测批量查询未知 GUID，失败时回退全扫。"""
    def __init__(self, root, meta_cache=None):
        self.root = root
        self.meta_cache = meta_cache
        self.hints = {}
        self.verified = set()
        self.absent = set()
        self.fallback = None
        if meta_cache is not None:
            self.hints = meta_cache.package_hints
            return
        try:
            with open(os.path.join(root, META_CACHE), encoding="utf-8") as fh:
                cache = json.load(fh)
            if cache.get("version") == 1 and isinstance(cache.get("packages"), dict):
                self.hints = cache["packages"]
        except (OSError, ValueError, AttributeError):
            pass

    def hint_contains(self, guid):
        if guid in self.verified:
            return True
        paths = self.hints.get(guid, [])
        for path in paths if isinstance(paths, list) else []:
            # 提示必须局限于包缓存目录，不能读取缓存中任意路径。
            if (not isinstance(path, str) or "\\" in path or ".." in path.split("/")
                    or not path.startswith("client/Library/PackageCache/")
                    or not path.endswith(".meta")):
                continue
            try:
                with open(filesystem_path(os.path.join(self.root, path)), "rb") as fh:
                    match = RE_META_GUID.search(fh.read(200).decode("utf-8", "replace"))
                if match and match.group(1) == guid:
                    self.verified.add(guid)
                    return True
            except OSError:
                pass
        return False

    def resolve(self, guids):
        """原生搜索只筛匹配文件；最终仍读取真实 meta 前 200 字节确认声明。

        一次查询所有未知 GUID，避免每个悬空引用都遍历包目录。搜索不依赖
        Git index/ignore；任何错误（包括返回 0 的部分读取错误）都走原来的全扫。
        """
        wanted = {g for g in guids if g not in self.absent and not self.hint_contains(g)}
        if not wanted:
            return
        if not os.path.isdir(os.path.join(self.root, INDEX_ROOTS[2])):
            self.absent.update(wanted)
            return
        if os.path.islink(os.path.join(self.root, INDEX_ROOTS[2])):
            self.build_fallback()
            return
        try:
            with tempfile.TemporaryDirectory(prefix="x3-guid-packages-") as directory:
                patterns = os.path.join(directory, "guids.txt")
                with open(patterns, "w", encoding="ascii", newline="\n") as fh:
                    fh.write("\n".join(sorted(wanted)) + "\n")
                found = run_git_process(
                    ["git", "-c", "core.longpaths=true", "grep", "--no-index",
                     "--no-exclude-standard", "--threads=8", "-a", "-l", "--null",
                     "-F", "-f", patterns, "--", ":(glob)" + INDEX_ROOTS[2] + "/**/*.meta"],
                    cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
            if found.returncode not in (0, 1) or found.stderr.strip():
                raise OSError("包目录查询不完整")
            matched = [raw.decode("utf-8", "surrogateescape")
                       for raw in found.stdout.split(b"\0") if raw]
            # Git 的文件系统搜索不跟随文件符号链接；原扫描允许 .meta 文件链接。
            matched.extend(path for path, _ in iter_meta_files(self.root, INDEX_ROOTS[2], symlinks_only=True))
            for path in dict.fromkeys(matched):
                if not path.startswith(INDEX_ROOTS[2] + "/") or ".." in path.split("/"):
                    raise OSError("包目录查询路径无效")
                try:
                    if self.meta_cache is not None:
                        guid = self.meta_cache.file_guid(path)
                    else:
                        with open(filesystem_path(os.path.join(self.root, path)), "rb") as fh:
                            match = RE_META_GUID.search(fh.read(200).decode("utf-8", "replace"))
                        guid = match.group(1) if match else None
                except OSError:
                    raise OSError("包文件无法核实")
                if guid in wanted:
                    self.verified.add(guid)
            self.absent.update(wanted - self.verified)
        except GitTimeoutError:
            raise
        except OSError:
            self.build_fallback()

    def build_fallback(self):
        if self.fallback is None:
            if self.meta_cache is None:
                self.fallback, _ = build_meta_index(self.root, roots=INDEX_ROOTS[2:])
            else:
                self.fallback, _ = _build_meta_index(self.root, INDEX_ROOTS[2:], self.meta_cache)

    def contains(self, guid):
        if self.hint_contains(guid):
            return True
        if guid in self.absent:
            return False
        self.build_fallback()
        return guid in self.fallback


def iter_meta_files(root, sub, symlinks_only=False):
    """遍历时直接携带相对路径，避免 Windows 对每个文件重复解析盘符。"""
    pending = [(filesystem_path(os.path.join(root, sub)), sub)]
    visited = set()
    while pending:
        directory, relative = pending.pop()
        try:
            # junction 不一定是 symlink；按目标身份去重，根目录链接仍可读。
            stat = os.stat(directory)
            identity = (stat.st_dev, stat.st_ino) if stat.st_ino else os.path.normcase(os.path.realpath(directory))
            if identity in visited:
                continue
            visited.add(identity)
            with os.scandir(directory) as entries:
                for entry in entries:
                    rel = relative + "/" + entry.name
                    try:
                        if entry.is_dir():
                            # 与 os.walk 默认行为一致：不递归目录符号链接。
                            if not entry.is_symlink():
                                pending.append((entry.path, rel))
                        elif entry.name.endswith(".meta") and (not symlinks_only or entry.is_symlink()):
                            yield rel, entry.path
                    except OSError:
                        continue
        except OSError:
            continue


def build_meta_index(root, use_cache=True, roots=INDEX_ROOTS):
    """guid -> [资源路径, ...]（相对仓库根）。遍历所需目录建立索引。

    为什么不对每个 guid 单独 grep：仓库有 4.4 万个 .meta，逐个搜会慢两个数量级
    （同 check_display_guid.py 的 build_meta_index 注释）。
    Git 内容哈希命中共享缓存且工作区未修改的文件无需读取；其余只读前 200 字节。

    返回 list 而非单值，因为**撞号本身就是闸 A 要查的东西**，不能在建索引时丢掉重复。
    """
    if use_cache:
        with LocalMetaCache(root, load_shared=any(sub in TRACKED_ROOTS for sub in roots)) as cache:
            return _build_meta_index(root, roots, cache)
    return _build_meta_index(root, roots, None)


def _build_meta_index(root, roots, meta_cache):
    idx = {}
    total = 0
    cached, git_paths = (cached_meta_guids(root, meta_cache)
                         if meta_cache is not None and any(sub in TRACKED_ROOTS for sub in roots)
                         else ({}, None))
    for sub in roots:
        base = os.path.join(root, sub)
        if not os.path.isdir(base):
            continue
        # 包内资产只做「存在性」判据，不参与撞号判定（包与包之间的 GUID 不归我们管），
        # 故记到索引里但标注来源，撞号检查只看 Assets 下的。
        # ⚠️ 这里**不做 is_excluded 过滤** —— 索引必须全量，理由见 EXCLUDED_PREFIXES 的注释。
        in_assets = sub == ASSETS_ROOT
        if git_paths is not None and sub in TRACKED_ROOTS:
            paths = ((p, os.path.join(root, p)) for p in sorted(git_paths)
                     if p.startswith(sub + "/"))
        else:
            paths = iter_meta_files(root, sub)
        for rel, full in paths:
            if rel in cached:
                guid = cached[rel]
            elif meta_cache is not None:
                try:
                    guid = meta_cache.file_guid(rel, full)
                except OSError:
                    continue
            else:
                try:
                    with open(full, "rb") as fh:
                        head = fh.read(200)
                except OSError:
                    continue
                m = RE_META_GUID.search(head.decode("utf-8", "replace"))
                guid = m.group(1) if m else None
            total += 1
            if not guid:
                continue
            entry = rel[: -len(".meta")]
            if not in_assets:
                entry = "[pkg] " + entry
            idx.setdefault(guid, []).append(entry)
    return idx, total


# ---------------------------------------------------------------- 闸 C

def parse_meta_guid_changes(root, staged=True, rev_range=None):
    """找出「.meta 的 guid 行被修改」的资产，返回 [(路径, 旧guid, 新guid)]。

    只收 diff-filter=M（修改）—— 新增 .meta 只有 +guid 没有 -guid，那是闸 A 的范畴。
    用 -U0 让 hunk 只含变更行，避免把上下文里的 guid 误当成变更。
    """
    args = ["diff", "-U0", "--diff-filter=M"]
    if staged:
        args.append("--cached")
    if rev_range:
        args.append(rev_range)
    args += ["--", "*.meta"]
    out = run_git(args, cwd=root)
    if out is None:
        return []

    changes = []
    cur_path = None
    old_guid = None
    for line in out.splitlines():
        if line.startswith("+++ b/"):
            cur_path = line[6:].strip()
            old_guid = None
            continue
        if cur_path is None:
            continue
        if line.startswith("-guid:"):
            m = RE_META_GUID.search(line[1:])
            if m:
                old_guid = m.group(1)
            continue
        if line.startswith("+guid:") and old_guid:
            m = RE_META_GUID.search(line[1:])
            if m and m.group(1) != old_guid:
                asset = cur_path[: -len(".meta")] if cur_path.endswith(".meta") else cur_path
                changes.append((asset, old_guid, m.group(1)))
            old_guid = None
    return changes


def grep_guids(root, guids, pathspecs, staged=True, at_rev=None):
    """一次 git grep 查一批 GUID，返回 {guid: [文件路径, ...]}。

    ⚠️ **必须批量，不能每个 GUID 各跑一次 git grep**：本仓 git grep 单次约 2s（与仓库规模
    相关、与查几个 GUID 无关），逐个查时 99b330bd909 那种改了 15 个 guid 的提交需要
    15×2×2s ≈ 70s（引用与 .meta 各一次），pre-commit 上完全不可接受。
    批量后固定 2 次 grep，实测从 4.6s（单个 GUID）降到 ~2s 且**不随 GUID 数增长**。

    用 git grep 而非遍历磁盘：只搜 git 跟踪的文件、走索引，比 os.walk 快得多。
    --cached 搜暂存区快照 —— 与「提交进去的是暂存区内容」对齐（同第 7 道闸的取向）。
    at_rev 给定时改在**那个 commit 的树**上搜，供历史回归测试用（"这道闸当年拦不拦得住 X"）；
    没有它，拿已经修好的仓库去测只会得到假阴性。
    """
    result = {}
    if not guids:
        return result
    # -n 输出 `file:line:content`，从 content 里把命中的 guid 摘回来 —— 用 -l 拿不到
    # 「哪个文件命中了哪个 guid」的对应关系。
    # -F + 模式文件：固定字符串多模式匹配；不用数百个 -e 参数，避免 Windows
    # 命令行 32767 字符限制（积压三个月，831 个 GUID 实测触发 WinError 206）。
    args = ["grep", "-n", "-F"]
    if at_rev:
        pass
    elif staged:
        args.append("--cached")
    if at_rev:
        args.append(at_rev)
    args += ["--"]
    args += pathspecs
    # Windows 上必须关闭临时文件后再让 Git 打开它。
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                     prefix="x3-guid-", suffix=".patterns", delete=False) as patterns:
        for g in sorted(guids):
            patterns.write("guid: " + g + "\n")
        patterns_path = patterns.name
    try:
        out = run_git(args[:3] + ["-f", patterns_path] + args[3:], cwd=root)
    finally:
        os.unlink(patterns_path)
    if not out:
        return result
    for line in out.splitlines():
        if not line.strip():
            continue
        if at_rev and line.startswith(at_rev + ":"):
            line = line[len(at_rev) + 1:]
        # file:line:content —— 路径自身可能含 ':'（罕见），故只按前两个冒号右侧取 content
        parts = line.split(":", 2)
        if len(parts) < 3:
            continue
        path, content = parts[0], parts[2]
        if is_excluded(path):
            continue
        for g in RE_REF_GUID.findall(content):
            if g in guids:
                result.setdefault(g, [])
                if path not in result[g]:
                    result[g].append(path)
    return result


def gate_c(root, staged=True, rev_range=None, at_rev=None):
    """闸 C：.meta 的 guid 变了，旧 guid 的引用有没有跟随。

    分级依据「判定是否依赖意图」（同第 7 道闸 BLOCKING/WARN 的划法）——
    ⚠️ 这里的细分是 2026-09-18 拿 99b330bd909 做回归测试时**用实际数据推翻初版判据**得来的，
    别退回「有引用就阻断」那个更简单的写法：

      旧 GUID 已无任何 .meta 持有 + 仍有引用
        -> BLOCKING。引用必然悬空，没有第二种可能，判定不依赖意图。

      旧 GUID 仍被另一个资产持有 + 仍有引用
        -> WARN。引用会被解析到那个资产上，**可能恰好是对的**。实证：99b330bd909 把
           Res/UI/Materials/UIActvMarble/Textures/Obj_221.tga 的 GUID 换掉后，旧 GUID 归
           Res/UI/ActvAC/Sprite/Obj_221.tga 所有，而仍指旧 GUID 的
           ActvAC/Material/Obj_221_b_UI.mat 本来就该用 AC 自己那张图 —— 它指对了。
           同一批里 UIActvMarble.prefab 指旧 GUID 则是**指错了**。两者机器无法区分
           （差别只在"作者本意用哪一份"），故只能报给人判。

      旧 GUID 无引用
        -> NOTICE。多半是 Unity 自动重分配后被顺手 git add，提示一句让人确认。
    """
    changes = parse_meta_guid_changes(root, staged=staged, rev_range=rev_range)
    if not changes:
        return 0, 0

    # 两次批量 grep：一次查「谁还引用旧 GUID」，一次查「旧 GUID 还有没有主人」。
    # 成本固定、不随变更的 GUID 数增长（理由见 grep_guids 的注释）。
    #
    # ⚠️ **刻意分两次，别合并成一次 pathspec** —— 反直觉但实测如此（2026-09-18，本仓）：
    #     搜引用类文件（4340 个）  3628ms
    #     搜 .meta      （44374 个） 396ms
    #     两者合成一次              4594ms  ← 比分开跑的 4024ms 还慢
    # 因为 git grep 的成本跟**字节数**走、不跟文件数走：引用类文件少 10 倍却大得多
    # （UIActvMarble.prefab 单个就 68 万行），而 .meta 只有几行。合并后 pathspec 展开
    # 与匹配调度的开销反而盖过了「少调一次进程」的收益。
    old_guids = set(old for _a, old, _n in changes)
    ref_map = grep_guids(root, old_guids,
                         [ASSETS_ROOT + "/**/*" + ext for ext in REF_EXTS],
                         staged=staged, at_rev=at_rev)
    owner_map = grep_guids(root, old_guids, [ASSETS_ROOT + "/**/*.meta"],
                           staged=staged, at_rev=at_rev)

    blocking = 0
    notice = 0
    for asset, old, new in changes:
        refs = ref_map.get(old, [])
        if not refs:
            notice += 1
            print("[guid] ℹ️  本次把资产 %s 的 GUID 由 %s 改成了 %s（旧 GUID 已无引用）"
                  % (asset, old[:8], new[:8]), file=sys.stderr)
            continue

        owners = [p[: -len(".meta")] if p.endswith(".meta") else p
                  for p in owner_map.get(old, [])]
        if owners:
            # WARN：旧 GUID 有新主人，引用会落到它身上 —— 对不对取决于作者本意
            print("", file=sys.stderr)
            print("[guid] ⚠️  资产 GUID 变了，%d 处引用仍指着旧 GUID；旧 GUID 现归另一个资产所有，"
                  "这些引用会**静默改指到它**：" % len(refs), file=sys.stderr)
            print("       改了的资产 : %s" % asset, file=sys.stderr)
            print("       旧 GUID    : %s  现属于 → %s" % (old, owners[0]), file=sys.stderr)
            for r in refs[:10]:
                print("       仍指旧的   : %s" % r, file=sys.stderr)
            if len(refs) > 10:
                print("       ...        另 %d 处" % (len(refs) - 10), file=sys.stderr)
            print("       逐个确认：该指 %s 的改过来，本来就该指 %s 的保持不动。"
                  % (asset, owners[0]), file=sys.stderr)
            notice += 1
        else:
            blocking += 1
            print("", file=sys.stderr)
            print("[guid] ⛔ 资产 GUID 变了，%d 处引用仍指着旧 GUID，而旧 GUID 已无任何资产持有"
                  " → 这些引用现在是悬空的：" % len(refs), file=sys.stderr)
            print("       资产 : %s" % asset, file=sys.stderr)
            print("       旧   : %s" % old, file=sys.stderr)
            print("       新   : %s" % new, file=sys.stderr)
            for r in refs[:10]:
                print("       引用 : %s" % r, file=sys.stderr)
            if len(refs) > 10:
                print("       ...  另 %d 处" % (len(refs) - 10), file=sys.stderr)

    if notice and not blocking:
        print("[guid]    若 GUID 变更不是你有意做的，多半是 Unity 自动重分配后被顺手 git add ——"
              " 确认一下再提交。", file=sys.stderr)
    return blocking, notice


# ---------------------------------------------------------------- 闸 A / 闸 B

def changed_files_in_range(root, rev_range, scoped=False):
    """范围内新增/修改的文件，返回 [(status, path)]，status 为 'A' 或 'M'。

    A 与 M 必须分开，因为两者的判据完全不同（见 gate_b 的注释）：
    新增文件整份都是本次带进来的，修改文件则绝大部分内容是存量。
    """
    args = ["diff", "--name-status", "--diff-filter=AM", rev_range]
    if scoped:
        # 不做全仓重命名配对，也不展开代码/配置等与本闸无关的 diff。
        args.insert(1, "--no-renames")
        args += ["--"] + [":(glob)" + sub + "/**/*" + ext
                          for sub in TRACKED_ROOTS for ext in (".meta", ".mat", ".prefab")]
    out = run_git(args, cwd=root)
    if out is None:
        return []
    rows = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status, path = parts[0].strip()[:1], parts[-1].strip()
        if path and not is_excluded(path):
            rows.append((status, path))
    return rows


# ── 取“本次新增行里的 GUID”：按需窗口缓存（不逐文件起 git 进程）──────────────
# 原写法每个文件一次 `git diff -U0 <range> -- <path>`；单次 ~20ms 全是进程启动，
# 而闸 B 会对每个改动中的资源文件各调一次，范围大时累成秒级。
_GUID_CACHE: dict = {}
_GUID_ORDER: dict = {}
_GUID_WINDOW = 100


def _diff_header_path(value):
    """还原 Git 的 C 风格路径引用（含 UTF-8 字节的八进制转义）。"""
    value = value.split("\t", 1)[0]  # Git 在含空格的路径后附加制表符分隔元数据。
    if value.startswith('"') and value.endswith('"'):
        value = codecs.escape_decode(value[1:-1].encode("utf-8"))[0].decode("utf-8", "surrogateescape")
    return value[2:] if value.startswith(("a/", "b/")) else value


def _absorb_guids(root, rev_range, out):
    """把整段 `git diff -U0` 按文件切开，逐文件算净新增 GUID（见 _net_added）回填缓存。

    实际路径以独立的 --- / +++ 头为准，避免 diff --git 的双路径分隔歧义；
    还原带中文等字符的 Git 转义路径。仍不把改名的不同源/目标路径归到同一个键。
    **key 带 root**：root 是参数，同一进程内换 root 会串味（审计 C5 §4-6）。
    """
    cur, plus, minus = None, collections.Counter(), collections.Counter()
    source = None

    def flush():
        if cur is not None:
            _GUID_CACHE[(root, rev_range, cur)] = _net_added(plus, minus)

    for line in (out or "").splitlines():
        if line.startswith("diff --git "):
            flush()
            m = re.match(r"^diff --git a/(.*?) b/(.*)$", line)
            name = m.group(2) if m else None
            if m and m.group(1) != m.group(2):
                name = None
            cur, plus, minus = name, collections.Counter(), collections.Counter()
            source = None
        elif line.startswith("--- "):
            source = _diff_header_path(line[4:])
        elif line.startswith("+++ "):
            target = _diff_header_path(line[4:])
            cur = target if target != "/dev/null" and source in (None, "/dev/null", target) else None
        elif cur is not None:
            _count_diff_line(line, plus, minus)
    flush()


def _count_diff_line(line, plus, minus):
    if line.startswith("+") and not line.startswith("+++"):
        plus.update(RE_REF_GUID.findall(line))
    elif line.startswith("-") and not line.startswith("---"):
        minus.update(RE_REF_GUID.findall(line))


def _net_added(plus, minus):
    """`+` 侧出现次数多于 `-` 侧的 GUID 才算本次新增。

    Unity 重序列化会把未改动的存量行整段重写成 `-`/`+` 各一份，只看 `+` 会把存量悬空判成新引入
    （2026-09-22 dev_lww_bugfix1 push 被 UIManufacture.prefab 的存量 f73f51f5 拦下即此）。
    按次数而非集合相减：复制出一个带悬空引用的节点时 `+` 多一次，仍要拦。
    """
    return {g for g, n in plus.items() if n > minus.get(g, 0)}


def added_ref_guids(root, rev_range, path):
    """本次 diff **净新增**引用的 GUID 集合（`+` 侧次数多于 `-` 侧，见 _net_added）。

    ⚠️ 这是整个闸 B 的关键：判据必须是「本次新增的引用」，而不是「改动文件里的所有引用」。
    2026-09-18 假阳性回放实测：按后者判，改 UIActvMarble.prefab 的任何一行都会把该文件里
    08-21 就存在的存量悬空引用（dd9749ac，zhangli「prefab 修正」引入）报成阻断，
    Mask_263_Ss_2a_UI.mat 同理（36db7ba8，06-30 蒋华亮引入）——
    等于「碰了同一个文件就连坐」，HEAD~5..HEAD 这种日常推送范围就会被拦死。
    一个总是红的门禁比没有门禁更糟，那样这道闸上线当天就会被 SKIP_GUID_CHECK 永久绕过。
    """
    if (root, rev_range, path) in _GUID_CACHE:
        return _GUID_CACHE[(root, rev_range, path)]
    order = _GUID_ORDER.get((root, rev_range))
    if order is None:
        names = run_git(["diff", "--name-only", rev_range], cwd=root)
        order = [x.strip() for x in (names or "").splitlines() if x.strip()]
        _GUID_ORDER[(root, rev_range)] = order
    if path in order:
        i = order.index(path)
        _absorb_guids(root, rev_range,
                run_git(["diff", "-U0", rev_range, "--", *order[i:i + _GUID_WINDOW]], cwd=root))
        if (root, rev_range, path) in _GUID_CACHE:
            return _GUID_CACHE[(root, rev_range, path)]
    out = run_git(["diff", "-U0", rev_range, "--", path], cwd=root)
    if out is None:
        return set()
    plus, minus = collections.Counter(), collections.Counter()
    for line in out.splitlines():
        _count_diff_line(line, plus, minus)
    return _net_added(plus, minus)


def gate_a(root, changed, idx):
    """闸 A：新增 .meta 撞号仅告警，返回告警数量，不作为阻断计数。

    只收 status == 'A'。修改中的 .meta 若 guid 没变，撞号是存量、与本次改动无关（会连坐）；
    若 guid 变了，那属于闸 C 的范畴。
    """
    warnings = 0
    seen = set()
    reports = []
    path_to_guid = {owner.removeprefix("[pkg] "): guid
                    for guid, owners in idx.items() for owner in owners}
    for status, path in changed:
        if status != "A" or not path.endswith(".meta"):
            continue
        # 索引已按本机实际内容构建，新增 .meta 不必再重复打开一遍。
        guid = path_to_guid.get(path[:-len(".meta")])
        if not guid or guid in seen:
            continue
        # 撞号只判 Assets 内部、且排除 AcTemp/ 与 Plugins/：
        # 包与包之间、包与工程之间的 GUID 空间由 Unity 包管理器负责，不是本仓能改也不该拦的
        # （而且 PackageCache 会随包版本整包换掉）；AcTemp/ 是留档副本的集散地，
        # Plugins/ 的 GUID 由第三方自己管。索引里它们仍在（供闸 B 判存在性），只是不参与撞号。
        owners = [o for o in idx.get(guid, [])
                  if not o.startswith("[pkg] ") and not is_excluded(o)]
        if len(owners) > 1:
            warnings += 1
            seen.add(guid)
            reports.append("")
            reports.append("[guid] ⚠️ GUID 撞号：%s 被 %d 个资产同时持有（仅告警，不阻止提交）"
                           % (guid, len(owners)))
            for o in owners:
                reports.append("       %s" % o)
            reports.append("       Unity 打开工程时会自动重分配其中一份，而引用侧不会跟着改 —— "
                           "这正是洋红/丢图的成因。")
    if reports:
        print("\n".join(reports), file=sys.stderr)
    return warnings


def gate_b(root, rev_range, changed, idx, package_lookup=None, batch_diff=False):
    """闸 B：本次**新引入**的引用解析不到任何资产。

    判据按 status 分两种，不能一视同仁（详见 added_ref_guids 的注释）：
      A（新增文件）—— 整份都是本次带进来的，检查文件里全部引用。
                      这正是 08-21 b5e5deec26d 那种「从 X2 整批 port 资源，引用的 GUID
                      在 X3 根本不存在」要拦的场景。
      M（修改文件）—— 只检查 diff 净新增的 GUID（见 _net_added）。文件里的存量悬空**不是本次改动的责任**，
                      报了就是连坐，会让日常推送被拦死。
    """
    blocking = 0
    _GUID_ORDER[(root, rev_range)] = [p for status, p in changed
                                     if status == "M" and p.endswith(REF_EXTS)]
    if batch_diff and _GUID_ORDER[(root, rev_range)]:
        # 路径参数按类型收窄，避免逐窗口起 Git，也不把数千个文件名塞进命令行。
        out = run_git(["diff", "--no-renames", "--diff-filter=M", "-U0", rev_range, "--"]
                      + [":(glob)" + sub + "/**/*" + ext
                         for sub in TRACKED_ROOTS for ext in REF_EXTS]
                      + [":(exclude)" + prefix + "**" for prefix in EXCLUDED_PREFIXES], cwd=root)
        if out is None:
            raise OSError("无法读取材质/Prefab 引用差异")
        _absorb_guids(root, rev_range, out)
    for status, path in changed:
        if not path.endswith(REF_EXTS):
            continue
        full = os.path.join(root, path)
        if not os.path.exists(full):
            continue

        if status == "A":
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as fh:
                    candidates = set(RE_REF_GUID.findall(fh.read()))
            except OSError:
                continue
        else:
            candidates = added_ref_guids(root, rev_range, path)

        dangling = set()
        for g in candidates:
            if g in BUILTIN_GUIDS or g in idx:
                continue
            if package_lookup is not None and package_lookup.contains(g):
                continue
            dangling.add(g)
        if dangling:
            blocking += 1
            print("", file=sys.stderr)
            print("[guid] ⛔ %s 引用了 %d 个工程内不存在的 GUID：" % (path, len(dangling)), file=sys.stderr)
            for g in sorted(dangling)[:8]:
                print("       %s" % g, file=sys.stderr)
            if len(dangling) > 8:
                print("       ... 另 %d 个" % (len(dangling) - 8), file=sys.stderr)
    return blocking


def valid_reference_counts(counts):
    return isinstance(counts, dict) and all(
        isinstance(guid, str) and RE_GUID_VALUE.fullmatch(guid)
        and type(count) is int and count > 0 for guid, count in counts.items())


def blob_search_lines(root, oids, pattern, binary=False):
    """一次搜索指定的不可变 blob，返回 (blob ID, 原始匹配行)。

    临时树仅写入 Git 对象库，不改变 HEAD、暂存区或工作区；编号文件名消除
    Windows 参数长度限制和中文/换行路径歧义。
    """
    oids = sorted(set(oids))
    if not oids:
        return
    if not all(RE_BLOB_ID.fullmatch(oid) for oid in oids):
        raise OSError("引用 blob ID 无效")
    # 原始树只包含已由 Git 读出的 blob ID；不让 mktree 再次逐个查对象类型。
    tree = run_git_process(["git", "hash-object", "-w", "-t", "tree", "--stdin"], cwd=root,
                          input=b"".join(("100644 %08x\0" % i).encode("ascii") + bytes.fromhex(oid)
                                         for i, oid in enumerate(oids)),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    tree_id = tree.stdout.decode("ascii", "replace").strip()
    if tree.returncode or not RE_BLOB_ID.fullmatch(tree_id):
        raise OSError("无法构建引用 blob 查找树")
    # stderr 单独落临时文件，防止大量读取错误堵住管道；错误时不返回部分结果。
    with tempfile.TemporaryFile() as errors:
        with streaming_git(["git", "grep", "--threads=1", "--no-color", "--no-heading",
                               "--no-break", "--no-textconv", "--full-name", "--no-line-number",
                               "--no-column", "-a" if binary else "-I", "--null",
                               "-F", "-e", pattern, tree_id, "--"], cwd=root,
                              stdout=subprocess.PIPE, stderr=errors) as found:
            for output in found.stdout:
                name, line = output.split(b"\0", 1)
                number = int(name.rsplit(b":", 1)[1], 16)
                yield oids[number], line
            result = found.wait()
        errors.seek(0)
        if result not in (0, 1) or errors.read(1):
            raise OSError("无法读取材质/Prefab blob 引用")


def read_reference_counts(root, oids):
    """没有 GUID 的 blob 也保存空字典，第二次不重新搜索。"""
    counts = {oid: {} for oid in set(oids)}
    decoded = {}
    for oid, line in blob_search_lines(root, oids, "guid:"):
        if line.isascii():
            guids = []
            for raw in RE_REF_ASCII_GUID.findall(line):
                guid = decoded.get(raw)
                if guid is None:
                    guid = raw.decode("ascii")
                    decoded[raw] = guid
                guids.append(guid)
        else:
            guids = RE_REF_LINE_GUID.findall(line.decode("utf-8", "replace"))
        counter = counts[oid]
        for guid in guids:
            counter[guid] = counter.get(guid, 0) + 1
    return counts


def write_ref_cache(root):
    oids = set()
    for row in git_bytes(root, ["ls-tree", "-rz", "HEAD", "--"] + list(TRACKED_ROOTS)).split(b"\0"):
        if not row:
            continue
        info, path = row.split(b"\t", 1)
        mode, kind, oid = info.split()
        if (kind == b"blob" and path.endswith((b".mat", b".prefab"))
                and not is_excluded(path.decode("utf-8", "surrogateescape"))):
            oids.add(oid.decode("ascii"))
    entries = read_reference_counts(root, oids)
    target = os.path.join(root, REF_CACHE)
    temporary = target + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"version": 1, "blobs": entries}, fh, sort_keys=True, separators=(",", ":"))
        fh.write("\n")
    os.replace(temporary, target)
    print("[guid] 已生成共享引用索引：%s（%d 个 mat/prefab blob）" % (REF_CACHE, len(entries)))


def staged_blob_changes(root, parent):
    specs = [":(glob)" + sub + "/**/*" + ext for sub in TRACKED_ROOTS
             for ext in (".meta", ".mat", ".prefab")]
    raw = git_bytes(root, ["diff", "--cached", "--raw", "--no-abbrev", "--no-renames",
                          "-z", "--diff-filter=AM", parent, "--"] + specs).split(b"\0")
    changes = {}
    for header, path in zip(raw[::2], raw[1::2]):
        if not header:
            continue
        fields = header.split()
        path = path.decode("utf-8", "surrogateescape")
        if not is_excluded(path):
            changes[path] = (fields[4].decode("ascii"), fields[2].decode("ascii"), fields[3].decode("ascii"))
    return changes


def cached_reference_values(snapshots, paths, cache):
    required = {oid for changes in snapshots for path in paths
                for oid in changes[path][1:] if oid.strip("0")}
    values = {}
    missing = []
    for oid in required:
        counts = cache.reference_counts(oid)
        if counts is None:
            missing.append(oid)
        else:
            values[oid] = counts
    return values, missing


def staged_reference_candidates(root, snapshots, paths, cache, values=None, pending=None):
    if values is None:
        values, missing = cached_reference_values(snapshots, paths, cache)
        scanned = read_reference_counts(root, missing)
    else:
        scanned = pending.result() if pending is not None else {}
    for oid, counts in scanned.items():
        values[oid] = counts
        cache.remember_references(oid, counts)
    candidates = {}
    for path in paths:
        own = None
        for changes in snapshots:
            _, before, after = changes[path]
            added = _net_added(values.get(after, {}), values.get(before, {}))
            own = added if own is None else own & added
        candidates[path] = own
    return candidates


def gate_staged(root, base="HEAD", warnings=None):
    """提交只查 index；合并时只查相对于双方父树都新引入的引用。

    不读取工作区文件：部分暂存时，尚未 add 的引用/资源不能掩盖待提交快照的问题。
    """
    snapshots = [staged_blob_changes(root, base)]
    changed = [(data[0], path) for path, data in snapshots[0].items()]
    if not changed:
        return 0
    merge_parent = run_git(["rev-parse", "--verify", "-q", "MERGE_HEAD"], cwd=root)
    for parent in (merge_parent or "").splitlines():
        incoming = staged_blob_changes(root, parent)
        snapshots.append(incoming)
        changed = [(status, p) for status, p in changed if p in incoming]
        if not changed:
            return 0
    ref_paths = [p for _, p in changed if p.endswith(REF_EXTS)]
    with LocalMetaCache(root) as cache:
        values, missing = cached_reference_values(snapshots, ref_paths, cache)
        def declarations_from_index():
            rows = git_bytes(root, ["ls-files", "--stage", "-z", "--"]
                             + [":(glob)" + sub + "/**/*.meta" for sub in TRACKED_ROOTS])
            return indexed_meta_guids(root, rows, cache)
        if missing:
            # 两个读取过程独立；SQLite 查询/写入仍只在主线程执行。
            with ThreadPoolExecutor(max_workers=1) as executor:
                pending = executor.submit(read_reference_counts, root, missing)
                declarations = declarations_from_index()
                candidates = staged_reference_candidates(root, snapshots, ref_paths, cache, values, pending)
        else:
            candidates = staged_reference_candidates(root, snapshots, ref_paths, cache, values)
            declarations = None
        if not any(candidates.values()) and not any(s == "A" and p.endswith(".meta") for s, p in changed):
            return 0
        # 批量查 index 内的声明，覆盖新增 .meta；不把未暂存/未跟踪资源当成合法主人。
        if declarations is None:
            declarations = declarations_from_index()
        idx = {}
        for path, guid in declarations.items():
            if guid:
                owner = path[:-len(".meta")]
                if not path.startswith(ASSETS_ROOT + "/"):
                    owner = "[pkg] " + owner
                idx.setdefault(guid, []).append(owner)
        collision_warnings = gate_a(root, changed, idx)
        if warnings is not None:
            warnings.append(collision_warnings)
        blocking = 0
        packages = PackageGuidLookup(root, cache)
        unknown = {g for guids in candidates.values() for g in guids
                   if g not in BUILTIN_GUIDS and g not in idx}
        packages.resolve(unknown)
        unresolved = {g for g in unknown if not packages.contains(g)}
        if not unresolved:
            return 0
        reports = []
        for path, guids in candidates.items():
            missing = sorted(guids & unresolved)
            if missing:
                blocking += 1
                reports.append("[guid] ⛔ 暂存资源 %s 新引用的 GUID 无法解析：%s"
                               % (path, ", ".join(missing[:8])))
        if reports:
            print("\n".join(reports), file=sys.stderr)
        return blocking


# ---------------------------------------------------------------- main

def main():
    global REF_EXTS
    ap = argparse.ArgumentParser(
        description="Unity 资产 GUID 完整性检查（闸 A 撞号 / 闸 B 悬空 / 闸 C 变更未同步）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--staged", action="store_true",
                    help="检查暂存 mat/prefab 新引用；新增 .meta 撞号仅告警（供 pre-commit 用）")
    ap.add_argument("--range", dest="rev_range", metavar="A..B",
                    help="闸 A+B：检查该 commit 范围内新增/修改的资产（需建全量索引）")
    ap.add_argument("--quiet-ok", action="store_true",
                    help="通过时不打印任何东西（hook 里用，避免每次提交刷屏）")
    ap.add_argument("--write-meta-cache", action="store_true",
                    help="从 HEAD 生成共享 .meta 索引，可随工程提交；不含未提交改动")
    ap.add_argument("--write-ref-cache", action="store_true",
                    help="从 HEAD 生成共享 mat/prefab 引用计数，可随工程提交；不含未提交改动")
    ap.add_argument("--full", action="store_true",
                    help="完整检查：所有引用资源类型，以及 .meta GUID 变更后遗留的旧引用（较慢）")
    args = ap.parse_args()
    REF_EXTS = ALL_REF_EXTS if args.full else (".prefab", ".mat")

    if not args.staged and not args.rev_range and not args.write_meta_cache and not args.write_ref_cache:
        ap.error("至少要给 --staged、--range、--write-meta-cache 或 --write-ref-cache 之一")

    root = repo_root()
    if root is None:
        print("[guid] ⚠️ 不在 git 仓库里，跳过。", file=sys.stderr)
        return 2

    if args.write_meta_cache or args.write_ref_cache:
        try:
            if args.write_meta_cache:
                write_meta_cache(root)
            if args.write_ref_cache:
                write_ref_cache(root)
        except GitTimeoutError:
            raise
        except OSError as exc:
            print("[guid] 共享索引生成失败：%s" % exc, file=sys.stderr)
            return 2
        if not args.staged and not args.rev_range:
            return 0

    blocking = 0
    notice = 0

    if args.staged:
        if args.full:
            b, n = gate_c(root, staged=True)
            blocking += b
            notice += n
        else:
            try:
                staged_warnings = []
                blocking += gate_staged(root, warnings=staged_warnings)
                notice += sum(staged_warnings)
            except GitTimeoutError:
                raise
            except OSError as exc:
                print("[guid] 检测失败：%s" % exc, file=sys.stderr)
                return 2

    if args.rev_range:
        # 日常范围只查 mat/prefab 引用差异；全局旧引用同步检查显式走 --full。
        # at_rev 取范围右端，完整检查必须站在那个时点的树上查旧引用。
        at_rev = args.rev_range.split("..")[-1] or "HEAD"
        if args.full:
            b, n = gate_c(root, staged=False, rev_range=args.rev_range, at_rev=at_rev)
            blocking += b
            notice += n

        changed = changed_files_in_range(root, args.rev_range, scoped=not args.full)
        # 没有资产类改动就不建索引 —— 纯代码提交零开销
        if any(p.endswith(".meta") or p.endswith(REF_EXTS) for _s, p in changed):
            if not args.quiet_ok:
                print("[guid] 建 .meta 索引中（复用共享缓存，变更及本机包按实际内容检查）...",
                      file=sys.stderr)
            idx, total = build_meta_index(root, roots=TRACKED_ROOTS)
            if not args.quiet_ok:
                print("[guid] Assets/Packages .meta %d 个 → GUID %d 个；本次范围内改动资产 %d 个"
                      % (total, len(idx), len(changed)), file=sys.stderr)
            notice += gate_a(root, changed, idx)
            blocking += gate_b(root, args.rev_range, changed, idx, PackageGuidLookup(root),
                               batch_diff=not args.full)

    if blocking:
        print("", file=sys.stderr)
        print("[guid] ⛔ 共 %d 项阻断。这类问题不报错、不崩溃，只会让资源渲染成洋红或不显示，"
              "合进主线后往往几天后才被发现。" % blocking, file=sys.stderr)
        print("[guid]    确需跳过：SKIP_GUID_CHECK=1 git commit ... / git push ...", file=sys.stderr)
        return 1

    if not args.quiet_ok and (notice == 0):
        print("[guid] ✅ GUID 完整性检查通过。", file=sys.stderr)
    return 0


def cli():
    try:
        return main()
    except GitTimeoutError as exc:
        print("[guid] ⚠️ 检测超时未完成：%s" % exc, file=sys.stderr)
        return 3


def run_with_deadline(command, timeout=15):
    """独立父进程计时，覆盖 Python 文件读取/遍历及所有 Git 调用的总耗时。"""
    options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
               else {"start_new_session": True})
    with subprocess.Popen(command, **options) as worker:
        try:
            return worker.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            print("[guid] ⚠️ 检测总耗时超过 %s 秒，检测未完成；pre-commit 将告警并继续后续检查。" % timeout,
                  file=sys.stderr, flush=True)
            return 3
        finally:
            if worker.poll() is None:
                # 只终止本次检测的进程树，不触碰父 hook 或其他检查。
                if os.name == "nt":
                    try:
                        subprocess.run(["taskkill", "/PID", str(worker.pid), "/T", "/F"],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
                    except (OSError, subprocess.TimeoutExpired):
                        pass
                else:
                    try:
                        os.killpg(worker.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                if worker.poll() is None:
                    worker.kill()
                worker.wait()


def entrypoint():
    # 手工生成共享索引不受日常检测总时限约束；内部 worker 标志只防止递归启动。
    if "--guid-worker" in sys.argv:
        sys.argv.remove("--guid-worker")
        return cli()
    if any(arg == "--staged" or arg == "--range" or arg.startswith("--range=")
           for arg in sys.argv[1:]):
        return run_with_deadline([sys.executable, sys.argv[0], "--guid-worker", *sys.argv[1:]])
    return cli()


if __name__ == "__main__":
    sys.exit(entrypoint())
