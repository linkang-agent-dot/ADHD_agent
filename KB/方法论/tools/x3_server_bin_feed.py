# -*- coding: utf-8 -*-
r"""把某远端分支的几张表(.bytes)只灌进本地服三个 bin 目录（Game/Map/Center），不碰共享 client ProtoGen；可一键还原。

为什么不用 x3_local_cfg_sync.py --ref：它同时写 client ProtoGen（主仓挂着别人在途分支时会改脏），
且 --reload 用的是 ~/x3_gm.py（作者端口）。本工具只动服务端，自带备份/还原、md5 自证、manifest 只改对应行。

用法:
  python x3_server_bin_feed.py feed    --ref origin/dev_festival --tables ActvOnline Pack Reward --bak <备份目录>
  python x3_server_bin_feed.py restore --bak <备份目录>
  之后各自跑:  python x3_gm.py --sid <sid> --wait 30 "!gm ReloadGameServer"   判据=日志 "N tables reloaded" 点名你的表
前置（2026-10-13 万圣门头验证总结）：
  1. 先比 client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/<表>.cs 在 HEAD 与 --ref 是否一致（字段结构兼容才灌）
  2. 先看 game-<sid>.*.log 最近有没有别的会话在发 GM（bin 是同机共用，会冲掉对方的表）；验完务必 restore + reload
  3. ☠ --tables 按 tsv 文件名「__」后半段列（每个页签一份 .bytes）：ActvVisitPack__ActvVisitPackReward.tsv → ActvVisitPackReward，
     漏了它拜访阶段节点不出、进度条停在 prefab 默认、文字显示原始 {0}（10-13 实撞）；补表后活动实例要下掉重开
"""
import argparse, hashlib, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = r"C:\x3-project"
BINS = {n: os.path.join(REPO, "server", n, r"bin\Debug\net8.0\Assets\Res\Config\ProtoGen") for n in ("GameServer", "MapServer", "CenterServer")}
MF = "AllTableDataMd5.txt"

def git_bytes(ref, path):
    blob = subprocess.run(["git", "-C", REPO, "cat-file", "-p", f"{ref}:{path}"], capture_output=True, check=True).stdout
    if blob.startswith(b"version https://git-lfs"):
        blob = subprocess.run(["git", "-C", REPO, "lfs", "smudge"], input=blob, capture_output=True, check=True).stdout
    return blob

def feed(a):
    man = {}
    for l in git_bytes(a.ref, f"client/Assets/Res/Config/ProtoGen/{MF}").decode("utf-8").splitlines():
        if " : " in l: k, v = l.split(" : ", 1); man[k.strip()] = v.strip()
    data = {}
    for t in a.tables:
        b = git_bytes(a.ref, f"client/Assets/Res/Config/ProtoGen/{t}.bytes"); m = hashlib.md5(b).hexdigest()
        if man.get(t + ".bytes") != m: sys.exit(f"[FAIL] {t} md5 与 {a.ref} 清单不符（拿到的不是权威产物）")
        data[t] = (b, m)
    os.makedirs(a.bak, exist_ok=False)
    for n, d in BINS.items():
        if os.path.islink(d): print(f"  skip {n}: junction"); continue
        os.makedirs(os.path.join(a.bak, n)); shutil.copy2(os.path.join(d, MF), os.path.join(a.bak, n))
        for t, (b, m) in data.items():
            p = os.path.join(d, t + ".bytes")
            if os.path.exists(p): shutil.copy2(p, os.path.join(a.bak, n))
            open(p, "wb").write(b)
        raw = open(os.path.join(d, MF), "rb").read().decode("utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"; L = raw.split(nl); hit = 0
        for i, l in enumerate(L):
            k = l.split(" : ")[0].strip()
            if k.endswith(".bytes") and k[:-6] in data: L[i] = f"{k} : {data[k[:-6]][1]}"; hit += 1
        open(os.path.join(d, MF), "wb").write(nl.join(L).encode("utf-8"))
        print(f"  {n}: 写入 {len(data)} 表, manifest 改 {hit} 行")
    print(f"[DONE] 备份在 {a.bak}；验完跑 restore --bak 同一目录")

def restore(a):
    for n, d in BINS.items():
        src = os.path.join(a.bak, n)
        if not os.path.isdir(src): continue
        for f in os.listdir(src): shutil.copy2(os.path.join(src, f), os.path.join(d, f))
        ok = all(open(os.path.join(src, f), "rb").read() == open(os.path.join(d, f), "rb").read() for f in os.listdir(src))
        print(f"  {n}: 还原 {len(os.listdir(src))} 个文件, 逐字节一致={ok}")

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
f = sp.add_parser("feed"); f.add_argument("--ref", required=True); f.add_argument("--tables", nargs="+", required=True); f.add_argument("--bak", required=True)
r = sp.add_parser("restore"); r.add_argument("--bak", required=True)
a = ap.parse_args(); feed(a) if a.cmd == "feed" else restore(a)
