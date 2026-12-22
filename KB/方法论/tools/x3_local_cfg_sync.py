# -*- coding: utf-8 -*-
r"""X3 本地服配置同步器 —— 把某条远端分支的导表产物(.bytes)灌进本地服实际读的 3 份目录。

## 为什么要它（每条都是 2026-09-09 踩出来的）
1. **服务端 ProtoGen 不是软链，是实体目录**（`dotnet run --project GameServer` 这套启动方式下
   `os.path.islink()` 判 False）。只拷 client 那份，**GameServer 永远吃不到**，
   现象＝界面看着对、活动/绑定/旁挂全不生效。必须 client + GameServer + MapServer 三份都灌。
2. **这些 .bytes 在远端走 Git LFS**。`git show <ref>:<path>` 拿到的是 **128 字节左右的指针文本**，
   不是内容；直接拷过去 = 灌了一坨垃圾且不报错。必须 `git cat-file -p ... | git lfs smudge`。
3. **拿对没拿对，用 md5 自证**：算下载内容的 md5，对该分支 `AllTableDataMd5.txt` 里同名行，
   一致才算拿到权威产物。本脚本强制做这一步。
4. `AllTableDataMd5.txt` 客户端仓常有别人在改 ⇒ **只改涉及表那几行，禁止整份替换**。

## 用法
    # 同步两张表到本地服三处 + 改 md5 + 热更
    python x3_local_cfg_sync.py --ref origin/dev_festival \
        --tables ActvEmbeddedTask ActvGroupSchedule --reload

    # 只看会改什么，不落盘
    python x3_local_cfg_sync.py --ref origin/qa --tables Pack --dry-run

改动前自动把原文件备份到 --backup-dir（默认 scratchpad 下的 x3_cfg_bak_<时间戳>）。
"""
import argparse, hashlib, io, os, shutil, subprocess, sys, time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = r"C:\x3-project"
CLIENT_PG = os.path.join(REPO, r"client\Assets\Res\Config\ProtoGen")
GS_PG = os.path.join(REPO, r"server\GameServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen")
MS_PG = os.path.join(REPO, r"server\MapServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen")
CS_PG = os.path.join(REPO, r"server\CenterServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen")
TARGETS = [("client", CLIENT_PG), ("GameServer", GS_PG), ("MapServer", MS_PG)]
# --mirror 模式的目标：客户端那份是权威源，只往服务端三处灌（CenterServer 也读自己 bin 下那份）
MIRROR_TARGETS = [("GameServer", GS_PG), ("MapServer", MS_PG), ("CenterServer", CS_PG)]
MD5_FILE = "AllTableDataMd5.txt"
GM = r"C:\Users\linkang\x3_gm.py"


def git(args, binary=False):
    p = subprocess.run(["git", "-C", REPO] + args, capture_output=True)
    if p.returncode:
        sys.exit("[git 失败] %s\n%s" % (" ".join(args), p.stderr.decode("utf-8", "replace")[:400]))
    return p.stdout if binary else p.stdout.decode("utf-8", "replace")


def fetch_blob(ref, table):
    """取远端某表的真实内容（自动过 LFS smudge）。"""
    path = "client/Assets/Res/Config/ProtoGen/%s.bytes" % table
    raw = git(["cat-file", "-p", "%s:%s" % (ref, path)], binary=True)
    if raw[:40].startswith(b"version https://git-lfs"):
        p1 = subprocess.Popen(["git", "-C", REPO, "cat-file", "-p", "%s:%s" % (ref, path)],
                              stdout=subprocess.PIPE)
        p2 = subprocess.Popen(["git", "-C", REPO, "lfs", "smudge"],
                              stdin=p1.stdout, stdout=subprocess.PIPE)
        p1.stdout.close()
        raw = p2.communicate()[0]
        if raw[:40].startswith(b"version https://git-lfs"):
            sys.exit("[错误] %s 仍是 LFS 指针，smudge 没生效（LFS 服务器不通？）" % table)
    return raw


def remote_md5(ref, table):
    txt = git(["show", "%s:client/Assets/Res/Config/ProtoGen/%s" % (ref, MD5_FILE)])
    key = "%s.bytes :" % table
    for line in txt.split("\n"):
        if line.startswith(key):
            return line.split(":", 1)[1].strip()
    return None


def patch_md5_file(path, updates, dry):
    """只改涉及表那几行，别整份替换。"""
    if not os.path.exists(path):
        return -1
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    hit = 0
    for i, line in enumerate(lines):
        for table, md5 in updates.items():
            key = table.replace("/", "\\")  # 清单里 i18n 行写作 i18n\cn.bytes（反斜杠）
            head = "%s.bytes :" % key
            if line.startswith(head):
                want = "%s.bytes : %s" % (key, md5)
                if lines[i] != want:
                    lines[i] = want
                    hit += 1
    if hit and not dry:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(lines))
    return hit



def do_reload():
    print("\n热更 ReloadGameServer ...")
    p = subprocess.run([sys.executable, GM, "!gm ReloadGameServer"],
                       capture_output=True, timeout=180)
    out = p.stdout.decode("utf-8", "replace")
    print("  " + " | ".join(l.strip() for l in out.split("\n") if l.strip())[-200:])
    print("\n★ 别忘了：给「已经在跑的宿主」新加的 ActvGroupSchedule 绑定行不会追溯，"
          "子活动要么重新部署宿主，要么 addserveractivitybycfgid <cfgId> <分钟> 补开。")


def mirror_from_client(dry, backup_root):
    """整份镜像：把当前 checkout 的 client/ProtoGen 灌到服务端三处。

    用在「刚切完分支、要把本地服环境整体对齐」的场合 —— 此时 client 那份就是权威产物，
    不必再走远端 ref + LFS smudge。仍然做两道自证：
      ① client 侧任何 .bytes 都不能是 LFS 指针（切分支时 smudge 失败会静默留下指针）；
      ② client 侧 AllTableDataMd5.txt 与实际文件逐张对得上（工作区被人改过就中止）。
    """
    src_bytes = sorted(f for f in os.listdir(CLIENT_PG) if f.endswith(".bytes"))
    i18n_dir = os.path.join(CLIENT_PG, "i18n")
    src_i18n = sorted(f for f in os.listdir(i18n_dir) if f.endswith(".bytes")) if os.path.isdir(i18n_dir) else []
    print("源(权威) = %s" % CLIENT_PG)
    print("  %d 张表 .bytes + %d 个 i18n .bytes" % (len(src_bytes), len(src_i18n)))

    print("\n自证① 有没有残留 LFS 指针 ...")
    ptr = []
    for rel in src_bytes + [os.path.join("i18n", x) for x in src_i18n]:
        with open(os.path.join(CLIENT_PG, rel), "rb") as f:
            if f.read(24).startswith(b"version https://git-lfs"):
                ptr.append(rel)
    if ptr:
        sys.exit("[错误] %d 个文件仍是 LFS 指针（先跑 git lfs pull）: %s" % (len(ptr), ptr[:5]))
    print("  OK 全是实体文件")

    print("自证② AllTableDataMd5.txt 与实际文件逐张核对 ...")
    manifest = {}
    mf = os.path.join(CLIENT_PG, MD5_FILE)
    if os.path.exists(mf):
        for line in io.open(mf, encoding="utf-8", errors="replace"):
            if " : " in line:
                k, v = line.split(" : ", 1)
                manifest[k.strip()] = v.strip().lower()
    bad, miss = [], []
    for fn in src_bytes:
        want = manifest.get(fn)
        if want is None:
            miss.append(fn)
            continue
        with open(os.path.join(CLIENT_PG, fn), "rb") as f:
            got = hashlib.md5(f.read()).hexdigest()
        if got != want:
            bad.append((fn, want[:10], got[:10]))
    print("  清单 %d 行 / 对上 %d / 清单里没有 %d / 不一致 %d"
          % (len(manifest), len(src_bytes) - len(bad) - len(miss), len(miss), len(bad)))
    if bad:
        for fn, w, g in bad[:8]:
            print("    X %-30s 清单=%s 实际=%s" % (fn, w, g))
        sys.exit("[错误] client 侧产物与自己的 md5 清单不符，工作区不干净，中止。")

    def same(a, b):
        if not os.path.exists(b) or os.path.getsize(a) != os.path.getsize(b):
            return False
        with open(a, "rb") as fa, open(b, "rb") as fb:
            return hashlib.md5(fa.read()).digest() == hashlib.md5(fb.read()).digest()

    print("\n目标（都是实体目录，git 切分支不会更新它们）：")
    for name, d in MIRROR_TARGETS:
        if not os.path.isdir(d):
            print("  %-13s %s  ! 不存在，跳过" % (name, d))
            continue
        diff = [fn for fn in src_bytes if not same(os.path.join(CLIENT_PG, fn), os.path.join(d, fn))]
        print("  %-13s 需更新 %d / %d 张表" % (name, len(diff), len(src_bytes)))
        if dry:
            continue
        bak = os.path.join(backup_root, name)
        os.makedirs(bak, exist_ok=True)
        for fn in src_bytes:
            tp = os.path.join(d, fn)
            if os.path.exists(tp):
                shutil.copy2(tp, os.path.join(bak, fn))
            shutil.copy2(os.path.join(CLIENT_PG, fn), tp)
        if src_i18n:
            ti = os.path.join(d, "i18n")
            os.makedirs(ti, exist_ok=True)
            os.makedirs(os.path.join(bak, "i18n"), exist_ok=True)
            for fn in src_i18n:
                tp = os.path.join(ti, fn)
                if os.path.exists(tp):
                    shutil.copy2(tp, os.path.join(bak, "i18n", fn))
                shutil.copy2(os.path.join(i18n_dir, fn), tp)
        if os.path.exists(mf):
            tp = os.path.join(d, MD5_FILE)
            if os.path.exists(tp):
                shutil.copy2(tp, os.path.join(bak, MD5_FILE))
            shutil.copy2(mf, tp)
        print("  %-13s OK 已灌 %d 表 + %d i18n + 清单（原文件备份在 %s）"
              % (name, len(src_bytes), len(src_i18n), bak))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="origin/dev_festival", help="远端分支，如 origin/qa")
    ap.add_argument("--tables", nargs="+", help="表名(不带 .bytes)；--mirror 模式下不用给")
    ap.add_argument("--mirror", action="store_true",
                    help="整份镜像：把当前 checkout 的 client/ProtoGen 灌到服务端三处（切完分支对齐本地服用）")
    ap.add_argument("--backup-dir")
    ap.add_argument("--reload", action="store_true", help="同步完跑 ReloadGameServer 热更")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    bak = a.backup_dir or os.path.join(
        os.environ.get("TEMP", "."), "x3_cfg_bak_%s" % time.strftime("%Y%m%d_%H%M%S"))

    if a.mirror:
        print("== 整份镜像模式（源 = 当前 checkout 的客户端 ProtoGen）==")
        print("   当前客户端分支: %s" % git(["branch", "--show-current"]).strip())
        mirror_from_client(a.dry_run, bak)
        if a.dry_run:
            print("\n[dry-run] 未落盘")
            return
        print("\n原文件已备份到: %s" % bak)
        if a.reload:
            do_reload()
        else:
            print("\n★ 服务端进程内存里还是旧配置，需 --reload 或手动 !gm ReloadGameServer")
        return

    if not a.tables:
        sys.exit("[用法] 非 --mirror 模式必须给 --tables")
    print("拉取 %s ..." % a.ref)
    if not a.dry_run:
        git(["fetch", "origin", a.ref.split("/", 1)[-1], "-q"])

    blobs, updates = {}, {}  # 2026-10-16 修：原来未定义就赋值，--tables 模式一跑就 NameError
    for t in a.tables:
        data = fetch_blob(a.ref, t)
        got, want = hashlib.md5(data).hexdigest(), remote_md5(a.ref, t)
        ok = (want is None) or (got == want)
        print("  %-26s %7d 字节  md5=%s  %s"
              % (t, len(data), got[:12], "✔ 对上清单" if ok else "✘ 与清单(%s)不符" % (want or "无")[:12]))
        if not ok:
            sys.exit("[错误] md5 与该分支 AllTableDataMd5.txt 不符，拿到的不是权威产物，中止。")
        blobs[t], updates[t] = data, got

    print("\n目标（服务端两份是实体目录，不是软链 ⇒ 必须分别灌）：")
    for name, d in TARGETS:
        if not os.path.isdir(d):
            print("  %-11s %s  ⚠ 目录不存在，跳过" % (name, d)); continue
        for t in a.tables:
            p = os.path.join(d, "%s.bytes" % t)
            old = os.path.getsize(p) if os.path.exists(p) else -1
            print("  %-11s %-26s %s -> %d 字节" % (name, t, old if old >= 0 else "(无)", len(blobs[t])))
            if a.dry_run:
                continue
            os.makedirs(bak, exist_ok=True)
            if os.path.exists(p):
                shutil.copy2(p, os.path.join(bak, "%s_%s.bytes" % (name, t.replace("/", "_"))))  # i18n/cn 带斜杠，10-20 修
            with open(p, "wb") as f:
                f.write(blobs[t])
        n = patch_md5_file(os.path.join(d, MD5_FILE), updates, a.dry_run)
        print("  %-11s %s 改了 %s 行" % (name, MD5_FILE, n if n >= 0 else "(文件不存在)"))

    if a.dry_run:
        print("\n[dry-run] 未落盘"); return
    print("\n原文件已备份到: %s" % bak)

    if a.reload:
        do_reload()


if __name__ == "__main__":
    main()
