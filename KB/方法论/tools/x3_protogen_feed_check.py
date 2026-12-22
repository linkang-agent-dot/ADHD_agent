# -*- coding: utf-8 -*-
r"""X3 本地验配置：ProtoGen「喂到没喂 / 被谁盖了」一条命令查清（并可安全重喂）。

## 为什么要这个（2026-08-26 周年福箱通行证验收实踩，一晚被盖两次）
本机同时开着 10+ 个 gdconfig worktree，每条会话都会 `ExportTable.py` 出一份
`temp_dev/ProtoGen/`，然后**都往同一个 `client/Assets/Res/Config/ProtoGen/` 拷**。
⇒ 客户端那份是**全局唯一共享写入点，谁后拷谁赢**，而且各会话基线不同
（有的从 `dev` 导、有的从 `dev_festival` 导）⇒ 结果是**半新半旧**：
`ActvOnline.bytes` 是你的、`Reward.bytes` 是别人的 —— 表现成"活动开出来了但奖励格子空"
这种看着像配置写错、其实是喂的问题的假 BUG。**别靠"我记得拷过了"，用 md5 对账。**

★ 关键判据：不一致的文件，拿它的 md5 去**全机 worktree 的 temp_dev 反查**，
   就能指出是哪条会话盖的（本次实证：`gdconfig-wt-i18n-fix` 23:01 盖一次、
   `gdconfig-anniversary-20260824` 23:26 又盖一次，两条都是 dev 基线）。

★ 另一条容易漏的地形（2026-08-26 起）：本地服 3080 若起自主仓
   `x3-project\server\...\bin\Debug\net8.0`，它读的 `server\Resource\Assets\Res\Config\ProtoGen`
   是一个 **JUNCTION → `client\Assets\Res\Config\ProtoGen`** ⇒ **喂一次两边同时生效**，
   不用再像隔离构建目录那样拷 game/map 两份。本工具会把这个链路打出来，别再凭印象判。

## 用法
    # 只体检：导表产物 vs 客户端（含 i18n 子目录 + manifest）
    python x3_protogen_feed_check.py                      # 默认 --export C:\x3-project（读 gdconfig\temp_dev\ProtoGen）
    python x3_protogen_feed_check.py --export C:\x3p-wt-xxx   # x3-project 的某个 worktree
    （2026-09-23 默认仓已切 C:/x3-project；禁用老仓 C:/x3/gdconfig 及 gdcfg-* 传进来会被拒 exit2）

    # 体检 + 反查是谁盖的
    python x3_protogen_feed_check.py --export <worktree> --trace

    # 体检 + 重喂（自动备份被覆盖的原文件；喂完自己复验一遍）
    python x3_protogen_feed_check.py --export <worktree> --feed

    # 隔离构建目录时代的服务端（非 junction）也要喂：
    python x3_protogen_feed_check.py --export <worktree> --feed \
        --target "C:\Users\linkang\AppData\Local\Temp\x3-3080-xxx\game\Assets\Res\Config\ProtoGen" \
        --target "...\map\Assets\Res\Config\ProtoGen"

退出码：0=全一致；1=有不一致（--feed 后仍不一致才算 1）；2=参数/路径错。
喂完记得 `!gm ReloadGameServer` 并**查服务端日志**（`reload[N] success` 且无 `Reload error`），
客户端要**退出 Play 再进**（配置 Play 启动时预载，Refresh 不重载）。
"""
import argparse
import glob
import hashlib
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_CLIENT = r"C:\x3-project\client\Assets\Res\Config\ProtoGen"
SERVER_RES = r"C:\x3-project\server\Resource\Assets\Res\Config\ProtoGen"
# ⛔ 2026-09-23：原先扫老仓 C:\x3\gdconfig* 与 gdcfg-* worktree（已禁用，连查询都不许）。
#    反查来源改为扫 x3-project 的全部 worktree：<wt>\gdconfig\temp_dev\ProtoGen（见 _x3p_worktrees）。
WORKTREE_GLOBS = []
MANIFEST = "AllTableDataMd5.txt"
SERVER_ROOT = r"C:\x3-project"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def mtime(path):
    return time.strftime("%m-%d %H:%M:%S", time.localtime(os.path.getmtime(path)))


def export_files(src):
    """导表产物里该喂的全部文件（顶层 .bytes + i18n/*.bytes + manifest）。"""
    out = []
    for p in sorted(glob.glob(os.path.join(src, "*.bytes"))
                    + glob.glob(os.path.join(src, "i18n", "*.bytes"))):
        out.append(os.path.relpath(p, src))
    if os.path.isfile(os.path.join(src, MANIFEST)):
        out.append(MANIFEST)
    return out


def junction_target(path):
    """返回 path 的 junction/symlink 目标，不是链接就返 None。"""
    if not os.path.isdir(path):
        return None
    try:
        real = os.path.realpath(path)
    except OSError:
        return None
    return real if os.path.normcase(real) != os.path.normcase(os.path.abspath(path)) else None


_trace_index = None   # md5 -> [(worktree名, rel, mtime, 分支)]；只建一次


def _build_trace_index(skip_root):
    """把全机 worktree 的 temp_dev 扫一遍建 md5 索引。
    🪤 早期版本对**每个**不一致文件都重扫一次全机（O(不一致数 × worktree数 × 488)）——
       29 个不一致时 600s 都跑不完。索引只建一次即可。"""
    idx = {}
    roots = []
    for g in WORKTREE_GLOBS:
        roots.extend(p for p in glob.glob(g) if os.path.isdir(p))
    roots.extend(os.path.join(w, "gdconfig") for w in _x3p_worktrees())   # x3-project 各 worktree 的 gdconfig
    for root in sorted(set(roots)):
        if os.path.normcase(os.path.abspath(root)) == os.path.normcase(os.path.abspath(skip_root)):
            continue
        pg = os.path.join(root, "temp_dev", "ProtoGen")
        if not os.path.isdir(pg):
            continue
        br = branch_of(root)
        for rel in export_files(pg):
            p = os.path.join(pg, rel)
            try:
                idx.setdefault(md5(p), []).append((os.path.basename(os.path.dirname(root)) if os.path.basename(root).lower() == "gdconfig" else os.path.basename(root), rel, mtime(p), br))
            except OSError:
                pass
    return idx


def trace_source(target_md5, skip_root):
    """拿 md5 去全机 worktree 的 temp_dev 反查，指出这份文件是谁导的。"""
    global _trace_index
    if _trace_index is None:
        print("  (首次 --trace：扫描全机 worktree 的 temp_dev 建 md5 索引，稍等…)")
        _trace_index = _build_trace_index(skip_root)
    return _trace_index.get(target_md5, [])


def server_bin_protogens():
    """server/<X>Server/bin/Debug/net8.0/Assets/Res/Config/ProtoGen —— 跑服进程真正读的那几份。

    ☠ 2026-09-22 实证：这几个是**真目录不是 junction**（历史上被换掉了，旁边还留着
    `ProtoGen.broken-junction-20260828` 备份目录），只喂客户端那份的话 `!gm ReloadGameServer`
    回的是 `0 tables reloaded` —— 文件 md5 全绿、服务端内存里却还是旧配置，最容易误判成"改了没生效"。
    """
    out = []
    root = os.path.join(SERVER_ROOT, "server")
    for name in ("GameServer", "MapServer", "CenterServer"):
        d = os.path.join(root, name, "bin", "Debug", "net8.0", "Assets", "Res", "Config", "ProtoGen")
        if not os.path.isdir(d):
            continue
        jt = junction_target(d)
        if jt and os.path.normcase(jt) == os.path.normcase(os.path.abspath(DEFAULT_CLIENT)):
            continue          # 已 junction 到客户端那份，喂客户端即覆盖
        out.append(d)
    return out


def _x3p_worktrees():
    """x3-project 的全部 worktree 根（git worktree list）。"""
    r = subprocess.run(["git", "-C", RR.DEFAULT_REPO, "worktree", "list", "--porcelain"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [os.path.normpath(l[9:]) for l in (r.stdout or "").splitlines() if l.startswith("worktree ")]


def branch_of(root):
    # ☠ root 若是 <仓>\gdconfig（嵌套老仓 checkout），在它里面 rev-parse 读到的是老仓分支 ⇒ 先回退仓根
    if os.path.basename(os.path.normpath(root)).lower() == "gdconfig" and \
            os.path.exists(os.path.join(os.path.dirname(os.path.normpath(root)), ".git")):
        root = os.path.dirname(os.path.normpath(root))
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=root,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout or "").strip() or "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根/worktree 根、其 gdconfig 目录，或直接给 ProtoGen 目录（默认 %(default)s）")
    ap.add_argument("--target", action="append", default=[], help="要喂的 ProtoGen 目录，可多次；默认=客户端那份 + server/*Server/bin/Debug/net8.0 下各自那份")
    ap.add_argument("--feed", action="store_true", help="把不一致的文件拷过去（先备份原文件）")
    # 🪤 备份目录绝不能落在 Unity 工程里（Assets 下）——Unity 会去导入那些 .bytes、还会被 git status 看见。
    ap.add_argument("--backup-dir", default=None,
                    # 🪤 argparse 的 help 串里 % 是格式占位符，写 %TEMP% 会 ValueError: badly formed help string
                    help="备份目录，默认 %%TEMP%%\\x3_protogen_bak\\<时间>（刻意放到工程外）")
    ap.add_argument("--trace", action="store_true", help="不一致的文件用 md5 反查是哪条会话导的")
    args = ap.parse_args()

    src = args.export
    if RR.is_banned(src) or any(os.path.basename(x).lower().startswith("gdcfg-")
                                for x in os.path.normpath(os.path.abspath(src)).split(os.sep)):
        print("[x3_repo_root] 拒绝：%s 在已禁用的老仓/gdcfg-* worktree 下（真源 %s）" % (src, RR.DEFAULT_REPO))
        return 2
    if os.path.basename(src.rstrip("\\/")).lower() != "protogen":
        if os.path.isdir(os.path.join(src, "gdconfig", "temp_dev")):   # 传的是 x3-project 仓根/worktree 根
            src = os.path.join(src, "gdconfig")
        src = os.path.join(src, "temp_dev", "ProtoGen")
    if not os.path.isdir(src):
        print("[错] 找不到导表产物目录:", src)
        return 2
    export_root = os.path.abspath(os.path.join(src, "..", ".."))

    # 默认＝客户端那份 + 跑服进程各自 bin 下那份（后者是真目录，不喂就 0 tables reloaded）
    targets = args.target or ([DEFAULT_CLIENT] + server_bin_protogens())

    # 地形：服务端 Resource 是不是 junction 到客户端
    jt = junction_target(SERVER_RES)
    print("导表产物 :", src, "(分支", branch_of(export_root) + ")")
    if jt:
        same = os.path.normcase(jt) == os.path.normcase(os.path.abspath(DEFAULT_CLIENT))
        print("服务端链路: %s\n            -> JUNCTION -> %s%s" %
              (SERVER_RES, jt, "  ⇒ 与客户端同一份，喂一次两边生效" if same else "  ⚠ 指向别处，注意"))
    else:
        print("服务端链路: %s 不是链接（或不存在）⇒ 隔离构建目录时代，服务端那份要用 --target 单独喂" % SERVER_RES)

    files = export_files(src)
    print("导表产物文件数:", len(files))

    rc = 0
    for tgt in targets:
        print("\n===== 目标: %s =====" % tgt)
        if not os.path.isdir(tgt):
            print("  [错] 目录不存在")
            rc = 2
            continue
        same, diff, missing = 0, [], []
        for rel in files:
            s, d = os.path.join(src, rel), os.path.join(tgt, rel)
            if not os.path.isfile(d):
                missing.append(rel)
            elif md5(s) == md5(d):
                same += 1
            else:
                diff.append(rel)
        print("  一致 %d / 不一致 %d / 目标缺失 %d" % (same, len(diff), len(missing)))

        for rel in diff:
            d = os.path.join(tgt, rel)
            line = "  ✗ %-30s 目标 md5=%s mtime=%s" % (rel, md5(d)[:8], mtime(d))
            print(line)
            if args.trace:
                for name, srel, mt, br in trace_source(md5(d), export_root):
                    print("        └─ 来自 %s (分支 %s) 的 temp_dev/%s，导于 %s" % (name, br, srel, mt))
        for rel in missing:
            print("  ? %-30s 目标里没有这个文件" % rel)

        if args.feed and (diff or missing):
            bak = args.backup_dir or os.path.join(
                os.environ.get("TEMP", os.path.expanduser("~")),
                "x3_protogen_bak", time.strftime("%m%d_%H%M%S"))
            fed = 0
            for rel in diff + missing:
                s, d = os.path.join(src, rel), os.path.join(tgt, rel)
                if os.path.isfile(d):
                    b = os.path.join(bak, rel)
                    os.makedirs(os.path.dirname(b), exist_ok=True)
                    shutil.copy2(d, b)
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(s, d)
                fed += 1
            print("  已喂 %d 个文件，被覆盖的原件备份在 %s" % (fed, os.path.normpath(bak)))
            bad = [r for r in files
                   if md5(os.path.join(src, r)) != md5(os.path.join(tgt, r))]
            print("  复验:", "全部一致" if not bad else "★仍不一致 %s" % bad)
            if bad:
                rc = 1
        elif diff or missing:
            rc = 1

    if rc == 1:
        print("\n⇒ 有不一致：加 --feed 重喂；喂完必须 !gm ReloadGameServer（查日志 reload[N] success）"
              "\n   + 客户端退出 Play 再进。若 --trace 指出是别的会话盖的，先跟那条会话说清谁占用，别互相盖。")
    return rc


if __name__ == "__main__":
    sys.exit(main())
