# -*- coding: utf-8 -*-
r"""X3 配置真源「仓根判定」共用模块 —— 2026-09-23 抽出，KB 下所有读 X3 tsv 的工具统一 import 它。

背景铁律（2026-09-22 起）：
  - 老仓 C:\x3\gdconfig 及 gdcfg-* worktree **全禁用，连查询都不许**。
  - 真源 = C:\x3-project\gdconfig\tsv\（主仓里的普通目录，表路径带 `gdconfig/` 前缀）。
  - ☠ C:\x3-project\gdconfig 目录本身目前仍是**老仓的嵌套 checkout**（自带 .git）：
    `git -C C:\x3-project\gdconfig show ...` 读到的是老仓！
    ⇒ git 读取一律在仓根跑：`git -C C:\x3-project show <ref>:gdconfig/tsv/<表>.tsv`。
  - 安全写法（memory reference_x3_gdconfig_truth）：
    路径 leaf 是 gdconfig 且父目录有 .git ⇒ 回退到父目录(仓根) + 表路径加 `gdconfig/` 前缀。
  - 读磁盘（不带 ref）一直是对的：C:\x3-project\gdconfig\tsv 下的文件属于新仓。

用法：
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import x3_repo_root as RR
    root = RR.resolve(args.repo)          # 仓根（或 x3-project 的 worktree 根）
    rel  = RR.TSV + "Pack__Pack.tsv"      # 'gdconfig/tsv/Pack__Pack.tsv'
    txt  = RR.git_show(root, "origin/dev", rel)
"""
import os
import subprocess
import sys

DEFAULT_REPO = "C:" + chr(92) + "x3-project"
PREFIX = "gdconfig/"            # 仓根相对的配置子目录
TSV = PREFIX + "tsv/"           # 'gdconfig/tsv/'
I18N_TEXT = TSV + "i18n/Text__Text.tsv"

# 禁用：老仓 + 它的 gdcfg-* worktree（只用于拦截，不是默认值）
_BANNED_OLD_REPO = os.path.normcase(os.path.normpath("C:" + chr(92) + "x3" + chr(92) + "gdconfig"))


def _die(msg):
    sys.stdout.flush()
    try:
        sys.stderr.buffer.write(("[x3_repo_root] " + msg + "\n").encode("utf-8"))
        sys.stderr.flush()
    except AttributeError:
        sys.stderr.write("[x3_repo_root] " + msg + "\n")
    sys.exit(2)


def is_banned(path):
    p = os.path.normcase(os.path.normpath(os.path.abspath(path)))
    if p == _BANNED_OLD_REPO or p.startswith(_BANNED_OLD_REPO + os.sep):
        return True
    return os.path.basename(p).startswith("gdcfg-")


def _has_git(d):
    g = os.path.join(d, ".git")
    return os.path.isdir(g) or os.path.isfile(g)      # worktree 的 .git 是文件


def resolve(repo=None):
    """返回可安全 `git -C` 的仓根。拒绝老仓；传 x3-project\\gdconfig 自动回退到仓根。"""
    repo = os.path.normpath(os.path.abspath(repo or DEFAULT_REPO))
    if is_banned(repo):
        _die("拒绝：%s 是已禁用的老仓/gdcfg-* worktree（2026-09-22 起连查询都不许）。"
             "真源 = %s（表路径 %s<表>.tsv）" % (repo, DEFAULT_REPO, TSV))
    parent, leaf = os.path.split(repo)
    if leaf.lower() == "gdconfig" and _has_git(parent):
        # ☠ 嵌套老仓 checkout：回退到仓根，否则 git 读的是老仓
        return parent
    if leaf.lower() == "tsv" and os.path.basename(parent).lower() == "gdconfig" \
            and _has_git(os.path.dirname(parent)):
        return os.path.dirname(parent)
    if not _has_git(repo):
        _die("%s 不是 git 仓根/worktree 根。请传 x3-project 仓根或它的 worktree 根（默认 %s）"
             % (repo, DEFAULT_REPO))
    if os.path.isdir(os.path.join(repo, "tsv")) and not os.path.isdir(os.path.join(repo, "gdconfig")):
        _die("%s 是老仓布局（根下直接 tsv/），已禁用。请改用 %s" % (repo, DEFAULT_REPO))
    return repo


def tsv_dir(root):
    """磁盘上的 tsv 目录（读工作区用）。"""
    return os.path.join(root, "gdconfig", "tsv")


def gdconfig_dir(repo=None):
    """磁盘读取用：返回「下面有 tsv/ 的 gdconfig 目录」。
    接受 x3-project 仓根 / worktree 根 / 它们下面的 gdconfig 目录；拒绝老仓。
    （读磁盘不走 git，所以 x3-project\\gdconfig 直接可用；git 读取请用 resolve()。）"""
    p = os.path.normpath(os.path.abspath(repo or DEFAULT_REPO))
    if is_banned(p):
        _die("拒绝：%s 是已禁用的老仓/gdcfg-* worktree（2026-09-22 起连查询都不许）。"
             "真源 = %s" % (p, os.path.join(DEFAULT_REPO, "gdconfig")))
    if os.path.isdir(os.path.join(p, "gdconfig", "tsv")):
        return os.path.join(p, "gdconfig")
    if os.path.basename(p).lower() == "gdconfig" and os.path.isdir(os.path.join(p, "tsv")):
        return p
    _die("%s 下找不到 gdconfig/tsv/（请传 x3-project 仓根、worktree 根或其 gdconfig 目录）" % p)


def git(root, *args, check=False):
    r = subprocess.run(["git", "-C", root] + list(args), capture_output=True)
    if check and r.returncode != 0:
        _die("git %s 失败: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace").strip()[:300]))
    return r


def git_out(root, *args, check=True):
    return git(root, *args, check=check).stdout.decode("utf-8", "replace")


def git_show(root, ref, rel):
    """读 <ref>:<rel>（rel 必须是仓根相对路径，如 gdconfig/tsv/X.tsv）。不存在返回 None。"""
    r = git(root, "show", "%s:%s" % (ref, rel))
    if r.returncode != 0:
        return None
    return r.stdout.decode("utf-8", "replace")


def to_rel(name):
    """表名 / 老式 tsv/X.tsv / 新式 gdconfig/tsv/X.tsv → 统一成 gdconfig/tsv/X.tsv。"""
    n = name.replace(chr(92), "/").lstrip("/")
    if n.startswith(TSV):
        return n
    if n.startswith("tsv/"):
        return PREFIX + n
    return TSV + n
