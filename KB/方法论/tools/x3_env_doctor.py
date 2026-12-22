# -*- coding: utf-8 -*-
r"""X3 本地环境体检：一条命令回答「现在这套环境到底是哪条分支的、能不能拿来验收」。

2026-09-08 沉淀。起因=用户问「环境有什么问题、配置分支和客户端分支的差异」，
现写了 8 组诊断命令才拼出结论；本脚本把那 8 组固化下来。

查 8 项：
  1) 两仓分支 + **血统**（qa 系还是 dev_festival 系）+ 落后/领先量  <- 头号坑：配置仓和客户端仓
     可能挂在**不同血统**上，环境成了拼接体，验收任何一侧的结论都不可信
  2) 三层配置一致性：gdconfig/temp_dev -> client/ProtoGen -> server/Resource/.../ProtoGen（md5 抽查）
     ☠ 服务端读配置的真路径是 **server\Resource\...**（进程 cwd 就是它），而且它是个
     **Junction 指向客户端那份** => 客户端仓 pull 到最新 = 本地服配置也到最新，**不用拷 bytes**。
     `server\GameServer\bin\Debug\net8.0\Assets\...` 是 KB 明确列的「踩过的错路径」，
     我据它报出过「服务端配置比进程旧」的错结论；本项会顺带校验那条链接还在不在。
  3) 客户端 ProtoGen 的 **manifest 自洽性**（AllTableDataMd5.txt）
     坑：格式是 `Name.bytes : <md5>`（空格-冒号-空格），按空白裸切会把 ":" 当 md5 -> 假报「全不符」
  4) 客户端 bytes **溯源**：md5 横比所有 gdconfig worktree 的 temp_dev，定位它是谁导的
     （本地 cp 的产物常常不属于任何分支）
  5) 服务端进程启动时间 vs 它真正读的那份配置（server/Resource/.../ProtoGen）的 mtime
     坑：配置只在进程启动时一次性读入内存 => 配置文件比进程新 = **内存里那份更旧**，必须重启。
     ☠ 但「内存里到底是哪份」只有脚本控制台 `!dump` 能坐实，文件时间只是间接推断。
  6) 脚本控制台 26080 活性（TCP 通 != 能用：挂了的表现是只回显不响应）
  7) 磁盘余量（< 10GB 就该预警：worktree 会 No space left on device）
  8) worktree 数量（并发高时你建的 worktree 会被别的会话清掉、分支会被接过去继续提交）

用法: python x3_env_doctor.py [--gdconfig C:/x3-project/gdconfig] [--client C:/x3-project]

☠ 2026-09-23 默认已切 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许），
  --gdconfig 指过去会直接拒绝。--gdconfig 只用来找磁盘上的 temp_dev；**git 类检查（分支/血统/worktree）
  一律在它的仓根跑**——C:/x3-project/gdconfig 本身是老仓的嵌套 checkout，在它里面跑 git 读到的是老仓。
  配置已并入 x3-project 后「配置仓 vs 客户端仓」通常是同一个仓，第 1 项两行相同属正常。
"""
from __future__ import annotations
import argparse, hashlib, os, socket, subprocess, sys, time
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

TABLES = ["ActvOnline", "Pack", "Reward", "Item", "ActvMarble", "HeroClubInteract", "Emoticons"]
BASES = ["origin/qa", "origin/dev_festival", "origin/dev", "origin/master"]


def sh(cwd, *args):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=180)
        return r.stdout.strip()
    except Exception as e:
        return "<err %s>" % e


def md5f(p, n=8):
    try:
        return hashlib.md5(open(p, "rb").read()).hexdigest()[:n]
    except Exception:
        return "--"


def mtime(p):
    try:
        return datetime.fromtimestamp(os.path.getmtime(p)).strftime("%m-%d %H:%M")
    except Exception:
        return "--"


def newest(d):
    try:
        fs = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".bytes")]
        return mtime(max(fs, key=os.path.getmtime)) if fs else "--"
    except Exception:
        return "--"


def hdr(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


def ps(cmd, timeout=90):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
        return r.stdout
    except Exception:
        return ""


def check_branches(gd, cl):
    hdr("1) 分支血统 —— 配置仓与客户端仓必须同一条线")
    rows = []
    for name, repo in (("gdconfig", gd), ("x3-project", cl)):
        br = sh(repo, "branch", "--show-current") or "(detached)"
        lin = []
        for b in BASES:
            lag = sh(repo, "rev-list", "--left-right", "--count", b + "...HEAD")
            if lag and "\t" in lag:
                behind, ahead = lag.split("\t")[:2]
                try:
                    lin.append((b, int(behind), int(ahead)))
                except ValueError:
                    pass
        rows.append((name, br, lin))
        print("\n  %s  [%s]" % (name, br))
        for b, behind, ahead in lin:
            flag = "  <!> 严重落后" if behind > 100 else ""
            print("      vs %-22s 落后 %-5d 领先 %d%s" % (b, behind, ahead, flag))

    # 血统判定：别用「落后数最小」（qa 与 df 共享绝大部分历史，距离远近说明不了出身），
    # 也别拿 commit message 里的 into 'qa' 当凭据（那种提交常是两条分支的共同祖先）。
    # 2026-09-08 我两个错判据都踩过，正解 = 比 merge-base：
    #   MB(qa) == MB(df)  -> 分叉点在共同祖先上，血统本就不可区分（别硬报错配）
    #   MB(qa) 是 MB(df) 的后代 -> qa 血统；反之 df 血统
    print()
    verdict = []
    for name, repo in (("gdconfig", gd), ("x3-project", cl)):
        mq = sh(repo, "merge-base", "HEAD", "origin/qa")
        md = sh(repo, "merge-base", "HEAD", "origin/dev_festival")
        if not mq or not md or mq.startswith("<err"):
            v = "?"
        elif mq == md:
            v = "共同祖先"
        elif subprocess.run(["git", "merge-base", "--is-ancestor", md, mq],
                            cwd=repo).returncode == 0:
            v = "qa 系"
        elif subprocess.run(["git", "merge-base", "--is-ancestor", mq, md],
                            cwd=repo).returncode == 0:
            v = "dev_festival 系"
        else:
            v = "互不为祖先"
        verdict.append(v)
        fp = sh(repo, "log", "-1", "--format=%h %ad", "--date=short", mq) if mq else "?"
        print("  %-11s 分叉点 %-24s 血统判定: %s" % (name, fp, v))

    print()
    if verdict[0] == verdict[1] == "共同祖先":
        print("  [!] 两仓都从 qa/dev_festival 的**共同祖先**分出 => 血统不可区分，")
        print("      但结合第 1 项的落后量：对两条分支都严重落后 => **环境不对应任何一条分支**")
    elif verdict[0] != verdict[1]:
        print("  [X] 血统错配：gdconfig=%s，x3-project=%s" % (verdict[0], verdict[1]))
        print("      => 环境是拼接体，验收任一侧的结论都不可信")
    else:
        print("  [OK] 两仓同血统（%s）" % verdict[0])
    print("      修法都一样：两仓统一切到目标分支 + pull，再重跑导表铺三层")
    return verdict


def check_layers(gd, cl):
    hdr("2) 三层配置一致性（gdconfig temp_dev -> 客户端 -> 服务端 Resource）")
    TD = os.path.join(gd, "temp_dev", "ProtoGen")
    CL = os.path.join(cl, "client", "Assets", "Res", "Config", "ProtoGen")
    # ☠ 2026-09-08 修正：服务端读配置的真路径是 **server\Resource\...**（cwd=server\Resource），
    # 而且它是个 **Junction 指向客户端那份** ⇒ 客户端仓 pull 到最新 = 本地服配置也到最新，不用拷。
    # 我原先查的 server\GameServer\bin\Debug\net8.0\Assets\... 是 KB 明确列的「踩过的错路径」，
    # 据它报出过「服务端配置比进程旧」的错结论。
    SV = os.path.join(cl, "server", "Resource", "Assets", "Res", "Config", "ProtoGen")
    BIN = os.path.join(cl, "server", "GameServer", "bin", "Debug", "net8.0",
                       "Assets", "Res", "Config", "ProtoGen")
    print("\n  %-20s%-11s%-11s%-11s%s" % ("表", "gdcfg临时", "客户端", "服务端Res", "判定"))
    nbad = 0
    for t in TABLES:
        a, b, c = (md5f(os.path.join(d, t + ".bytes")) for d in (TD, CL, SV))
        if a == b == c and a != "--":
            j = "[OK] 三层一致"
        elif a == b:
            j = "[!] 服务端落后"
        elif b == c:
            j = "[!] 客户端/服务端一致但 != 导表产物"
        else:
            j = "[X] 三层各不相同"
            nbad += 1
        print("  %-20s%-11s%-11s%-11s%s" % (t, a, b, c, j))
    print("\n  目录时间戳：gdcfg临时 %s / 客户端 %s / 服务端Resource %s"
          % (newest(TD), newest(CL), newest(SV)))
    if nbad:
        print("  [X] %d/%d 张表三层全不同 => 这套环境的配置来源是混的" % (nbad, len(TABLES)))

    # server/Resource/.../ProtoGen 应当是 Junction -> 客户端那份；不是就是真问题
    link = ps("$i = Get-Item '%s' -EA SilentlyContinue; "
              "if ($i) { \"$($i.LinkType)|$($i.Target)\" }" % SV.replace("/", "\\"))
    link = link.strip()
    print()
    if "Junction" in link or "SymbolicLink" in link:
        tgt = link.split("|", 1)[1].strip() if "|" in link else "?"
        same = os.path.normcase(os.path.abspath(tgt)) == os.path.normcase(os.path.abspath(CL))
        print("  [OK] server/Resource/.../ProtoGen 是链接 -> %s%s"
              % (tgt, "" if same else "  [!] 目标不是客户端那份"))
        print("       => 客户端仓 pull 到最新 = 本地服配置也到最新，**不用拷 bytes**")
    else:
        print("  [X] server/Resource/.../ProtoGen 不是链接（LinkType=%r）" % link)
        print("      => 本该是 Junction 指向客户端那份；断了就得手工同步，或用 relink_server_junctions.ps1 修")
    print("  (参考) bin 下那份 %s —— **不是真源**，服务端 cwd=server\\Resource，别据它判断"
          % newest(BIN))
    return CL, SV


def check_manifest(CL):
    hdr("3) 客户端 ProtoGen manifest 自洽性（AllTableDataMd5.txt）")
    man = os.path.join(CL, "AllTableDataMd5.txt")
    if not os.path.exists(man):
        print("  [?] manifest 不存在")
        return
    rows = {}
    for ln in open(man, encoding="utf-8", errors="replace"):
        if " : " not in ln:          # 坑：必须按 " : " 切，不是裸空白
            continue
        k, v = ln.strip().split(" : ", 1)
        rows[k.strip()] = v.strip().lower()
    ok = bad = miss = 0
    badnames = []
    for name, m in rows.items():
        p = os.path.join(CL, name)
        if not os.path.exists(p):
            p2 = os.path.join(CL, "i18n", os.path.basename(name))
            if os.path.exists(p2):
                p = p2
            else:
                miss += 1
                continue
        if hashlib.md5(open(p, "rb").read()).hexdigest() == m:
            ok += 1
        else:
            bad += 1
            badnames.append(name)
    print("  记录 %d 项 -> [OK]一致 %d  [X]不符 %d  [?]缺失 %d" % (len(rows), ok, bad, miss))
    if bad:
        print("  不符:", ", ".join(badnames[:12]))
        print("  => 客户端 ProtoGen 不是一次完整导表的产物（有人手工只 cp 了部分表）")
    elif ok:
        print("  [OK] 来自一次完整导表（但仍需第 4 项确认是哪条分支导的）")


def check_provenance(gd, CL):
    hdr("4) 客户端 bytes 溯源 —— 到底是哪个 worktree 导的")
    target = md5f(os.path.join(CL, "ActvOnline.bytes"))
    print("\n  客户端 ActvOnline.bytes md5 = %s\n" % target)
    wts = [l.split()[0] for l in sh(gd, "worktree", "list").splitlines() if l.strip()]
    hit = None
    for w in wts:
        # x3-project 布局：worktree 根下 gdconfig/temp_dev（老仓布局 <wt>/temp_dev 已禁用，不再扫）
        f = os.path.join(w, "gdconfig", "temp_dev", "ProtoGen", "ActvOnline.bytes")
        if not os.path.exists(f):
            continue
        m = md5f(f)
        br = sh(w, "branch", "--show-current")
        mark = ""
        if m == target:
            hit = (w, br)
            mark = "  <== 就是这个"
        print("  %-44s%-10s%-13s[%s]%s" % (os.path.basename(w), m, mtime(f), br[:32], mark))
    print()
    if hit:
        print("  => 客户端配置来自 %s 分支 [%s]" % (os.path.basename(hit[0]), hit[1]))
        print("     若它不是你要验收的那条分支，客户端吃的就是别的配置")
    else:
        print("  [!] 没有任何 worktree 的 temp_dev 与客户端匹配")
        print("     => 客户端 bytes 来自已被清掉的 worktree、或 CI 回写、或更早的导表")


def check_server(SV):
    hdr("5) 服务端：进程启动时间 vs 它真正读的那份配置的 mtime")
    out = ps("Get-Process | Where-Object {$_.ProcessName -match "
             "'GameServer|CenterServer|MapServer|LoginServer|GateServer'} | "
             "ForEach-Object { \"$($_.ProcessName)|\" + $_.StartTime.ToString('MM-dd HH:mm') }")
    procs = [l.strip().split("|") for l in out.splitlines() if "|" in l]
    cfg_mt = newest(SV)
    print()
    if not procs:
        print("  [?] 没有本地服进程在跑")
    for name, st in procs:
        stale = ""
        if cfg_mt != "--" and st < cfg_mt:
            stale = "  [X] bin 配置比进程新 => 内存里那份更旧，必须重启"
        print("  %-14s启动 %s%s" % (name, st, stale))
    print("\n  server/Resource 配置 mtime = %s（真源，Junction->客户端那份）" % cfg_mt)
    print("  （配置只在进程启动时一次性读入内存；拷了文件不重启 = 没生效）")
    if procs and len(procs) < 3:
        print("  [!] 只有 %d 个服进程，X3 本地服是三服起法（Center/Game/Map）" % len(procs))


def check_console(host="127.0.0.1", port=26080):
    hdr("6) 脚本控制台 / GM 通道活性")
    print()
    try:
        s = socket.create_connection((host, port), timeout=5)
    except Exception as e:
        print("  [X] %d 连不上：%s" % (port, e))
        return
    s.settimeout(3.0)
    t0 = time.time()
    while time.time() - t0 < 6:                       # banner + script init
        try:
            if not s.recv(65536):
                break
        except socket.timeout:
            break
    # 服务端只在 recv 包以 CR 开头时才派发整行，所以正文和 CRLF 要分两次发
    s.sendall(b"!dump 1+1")
    time.sleep(0.4)
    try:
        s.recv(65536)
    except Exception:
        pass
    s.sendall(b"\r\n")
    resp = b""
    t0 = time.time()
    while time.time() - t0 < 12:
        try:
            d = s.recv(65536)
            if not d:
                break
            resp += d
            if resp.rstrip().endswith(b">"):
                break
        except socket.timeout:
            continue
    s.close()
    txt = resp.decode("utf-8", "replace").strip()
    if "2" in txt:
        print("  [OK] 控制台可用（!dump 1+1 回 %r）" % txt[:60])
    else:
        print("  [X] TCP 通但**不响应**：!dump 1+1 只回 %r" % txt[:80])
        print("      => GM 指令和「内存里配置是哪份」的取证手段都不可用（TCP 通 != 能用）")


def check_disk_and_worktrees(gd, cl):
    hdr("7) 磁盘余量  /  8) worktree 数量")
    out = ps("Get-PSDrive -PSProvider FileSystem | Where-Object {$_.Free -ne $null} | "
             "ForEach-Object { \"$($_.Name)|\" + [math]::Round($_.Free/1GB,1) }")
    print()
    for l in out.splitlines():
        if "|" not in l:
            continue
        n, free = l.strip().split("|")
        try:
            f = float(free)
        except ValueError:
            continue
        flag = "  [X] 建 worktree 会 No space left on device" if f < 10 else ""
        print("  %s: 剩余 %s GB%s" % (n, free, flag))
    print()
    for name, repo in (("gdconfig", gd), ("x3-project", cl)):
        n = len([l for l in sh(repo, "worktree", "list").splitlines() if l.strip()])
        flag = ("  [!] 并发高：你建的 worktree 可能被别的会话清掉、分支被接过去继续提交"
                if n > 6 else "")
        print("  %s: %d 个 worktree%s" % (name, n, flag))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gdconfig", default=os.path.join(RR.DEFAULT_REPO, "gdconfig"),
                    help="x3-project（或其 worktree）下的 gdconfig 目录，默认 C:/x3-project/gdconfig；老仓一律拒绝")
    ap.add_argument("--client", default=RR.DEFAULT_REPO)
    a = ap.parse_args()
    gd_dir = RR.gdconfig_dir(a.gdconfig)      # 磁盘：temp_dev 在这下面
    gd_git = RR.resolve(gd_dir)               # git：回退到仓根（避开嵌套老仓 checkout）
    print("X3 环境体检  %s" % datetime.now().strftime("%Y-%m-%d %H:%M"))
    print("  gdconfig = %s（git 在仓根 %s 跑）\n  client   = %s" % (gd_dir, gd_git, a.client))
    check_branches(gd_git, a.client)
    CL, SV = check_layers(gd_dir, a.client)
    check_manifest(CL)
    check_provenance(gd_git, CL)
    check_server(SV)
    check_console()
    check_disk_and_worktrees(gd_git, a.client)
    print("\n" + "=" * 78)
    print("要回到「能验收某条分支」：(1)腾磁盘 -> (2)两仓统一切该分支+pull（先清已冗余脏文件）")
    print("-> (3)重跑导表(产物落客户端即可,server/Resource 是 Junction 指过去的,**不用另拷**) -> (4)重启三个服进程")
    print("=" * 78)


if __name__ == "__main__":
    main()
