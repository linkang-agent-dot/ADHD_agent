# -*- coding: utf-8 -*-
r"""x3_local_sync_config.py — 把 gdconfig 某分支的导表产物同步到本地服的三份 ProtoGen。

两种源模式：
    python x3_local_sync_config.py                 # 【推荐】源 = client 侧 git 管的 bytes
    python x3_local_sync_config.py --from-export [<导出目录>]
                                                   # 源 = gdconfig 某分支的导表产物

**默认（client 源）适用于绝大多数场景** —— 要验的改动已经合进客户端仓目标分支时。
三个好处：①`.bytes` 与 `CfgProtos/*.cs` 同分支配套，**不需要「跳过结构变了的表」那套排除规则**
②不怕 `git checkout` 把手工同步冲掉（它本来就是 git 里的版本）③省一次导表。
⚠️ 只有「改动还没合进客户端仓」时才用 `--from-export`（那时源与本地 .cs 可能不配套，
排除规则才生效）。

## 为什么要这个脚本
「客户端看到了」≠「服务端吃到了」——本地服有 **三份互不相干的 ProtoGen**，
`dotnet run --project GameServer` 起的服，服务端那两份是**实体目录不是软链**，
只拷 client 那份服务端永远吃不到。三份时间戳能差十几小时（实测 MapServer 落后 15h）。

## 同步完必须做的两步（脚本管不了）
1. 热更服务端：`python ~/x3_gm.py "!gm ReloadGameServer"` → 期望 `errCode=0` + `reload game server finished`
2. 客户端**退出 Play 再进**（Play 中不会重载 bytes）

## 安全边界（脚本已内建，2026-09-09 实测定的）
- **跳过 CfgProtos .cs 与目标分支不同的表**（当时是 `ConstCfg`）——
  表结构变了而本地代码是旧的，拷新 bytes 配旧 .cs 会解析错。
  怎么查：`git ls-tree -r --name-only origin/qa client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/`
  逐个比 `git rev-parse HEAD:<f>` vs `origin/qa:<f>`，不同的填进 SKIP。
- **跳过目标分支新增、本地 client 没有的表**（当时是 `MechaDriver*` 5 张）——本地代码不认。
- **`AllTableDataMd5.txt` 只改同步到的那几行**，不整份替换（客户端仓常有别人在改这文件）。
  ☠ 格式是 `<表名>.bytes : <md5>`（空格-冒号-空格分隔、CRLF 换行），
  i18n 行的 key 带反斜杠前缀：`i18n` + 反斜杠 + `cn.bytes : <md5>` —— 两种 key 都要处理，
  我第一版按 tab/空白 split 且 key 不带 `.bytes`，静默改了 0 行。
- 覆盖前备份到 `_protogen_backup_<时间戳>/`，可回滚。

## ☠ 用 --from-export 时：手工同步会被 `git checkout` 静默冲掉
`client/.../ProtoGen/*.bytes` 是 **git 跟踪文件**。2026-09-09 实测：我从 gdconfig 导表拷进三份后，
并发会话在 x3-project 切了分支 ⇒ **client 那份被 git 恢复成该分支的版本**，
服务端两份（不受 git 管）还是拷进去的 ⇒ 客户端与服务端脱节，五张关键表全不一致、**零报错**。
⇒ 这就是默认改用 client 源的原因。用 `--from-export` 后若有人切了分支，**必须重跑**（默认模式即可修）。

## 不要动客户端 git 分支
本地 x3-project 常有大量在途改动（实测 229 个：女仆俱乐部代码、UI prefab、DK asset、视频），
切分支会毁掉别人的工作。**先判断要验的功能其代码是否已在本地**：
    git ls-tree -r --name-only HEAD | grep -i <功能> | grep '\.cs$'
    # 再逐个比 blob：git rev-parse HEAD:<f> vs origin/qa:<f>
代码一致就只同步配置，完全不碰 git。2026-09-09 验抢购即如此（12 个 .cs + prefab/anim/mat 全同）。


安全边界（2026-09-09 实测定的）：
  - 跳过 ConstCfg —— 它的 CfgProtos .cs 在 qa 上结构变了，本地代码是旧的，
    拷新 bytes 配旧 .cs 会解析错
  - 跳过 MechaDriver* 5 张 —— qa 新增表，本地代码不认（client 本来就缺）
  - AllTableDataMd5.txt 只改同步到的那几行，不整份替换（客户端仓常有别人在改这文件）
  - 动手前把被覆盖的文件备份到带时间戳的目录，可回滚
"""
import os, shutil, hashlib, io, sys, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

CLIENT   = "C:/x3-project/client/Assets/Res/Config/ProtoGen"
GAMESRV  = "C:/x3-project/server/GameServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen"
MAPSRV   = "C:/x3-project/server/MapServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen"
# 2026-09-23：原默认是老仓 worktree（已禁用），改为 x3-project 主仓的导表产物
EXPORT_DEFAULT = "C:/x3-project/gdconfig/temp_dev/ProtoGen"

_ap = argparse.ArgumentParser(description='把 ProtoGen 同步到本地服三份（⚠ 不带 --help 直接运行会真的写文件）')
_ap.add_argument('--from-export', nargs='?', const=EXPORT_DEFAULT, default=None, metavar='导出目录',
                 help='源=gdconfig 导表产物（x3-project 或其 worktree 的 gdconfig/temp_dev/ProtoGen；缺省值 %s）' % EXPORT_DEFAULT)
_ap.add_argument('export_pos', nargs='?', default=None, help=argparse.SUPPRESS)   # 兼容旧写法 --from-export <目录>
_args = _ap.parse_args()
FROM_EXPORT = _args.from_export is not None
if FROM_EXPORT:
    Q = _args.export_pos or _args.from_export
    if RR.is_banned(Q) or 'gdcfg-' in Q.replace(chr(92), '/').lower():
        sys.exit('[x3_repo_root] 拒绝：%s 在已禁用的老仓/gdcfg-* worktree 下' % Q)
    DSTS = [("client", CLIENT), ("GameServer", GAMESRV), ("MapServer", MAPSRV)]
    # 源是 gdconfig 导表产物 ⇒ 与本地 .cs 可能不配套，需要排除规则
    SKIP = {"ConstCfg"}                # 结构变了，本地 .cs 旧（跑前按文档核一遍当前是哪些表）
    SKIP_PREFIX = ("MechaDriver",)     # 目标分支新增表，本地代码不认
else:
    # 【推荐】client 侧 git 管的 bytes 当源 → 只同步服务端两份
    Q = CLIENT
    DSTS = [("GameServer", GAMESRV), ("MapServer", MAPSRV)]
    SKIP = set()                       # 同分支配套，无需排除
    SKIP_PREFIX = ()
print("源 = %s" % Q)
print("模式 = %s" % ("gdconfig 导表产物（有排除规则）" if FROM_EXPORT else "client 侧 git 版本（推荐）"))
if not os.path.isdir(Q):
    print("[X] 源目录不存在: %s" % Q)
    print("    --from-export 要先在目标分支 worktree 里跑 Tools/table_exporter/ExportTable.py，")
    print("    产物在 <worktree>/temp_dev/ProtoGen/；worktree 清掉了产物也就没了。")
    print("    多数场景不需要它 —— 直接不带参数跑，用 client 侧 git 版本当源。")
    sys.exit(1)
for _tag, _dir in DSTS:
    if not os.path.isdir(_dir):
        print("  [!] 目标不存在，将跳过: %s -> %s" % (_tag, _dir))
STAMP = time.strftime("%Y%m%d_%H%M%S")
BAK = "C:/x3-project/_protogen_backup_" + STAMP

def md5(p):
    h=hashlib.md5()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

# ---------- 1) 算出要同步的表 ----------
todo=[]
for fn in sorted(os.listdir(Q)):
    if not fn.endswith(".bytes"): continue
    name=fn[:-6]
    if name in SKIP or name.startswith(SKIP_PREFIX): continue
    src=os.path.join(Q,fn)
    ref=os.path.join(DSTS[0][1],fn)
    if not os.path.exists(ref): continue          # 目标缺的新表不引入
    if md5(src)!=md5(ref): todo.append(fn)
i18n=[]
qi=os.path.join(Q,"i18n")
if os.path.isdir(qi):
    for fn in sorted(os.listdir(qi)):
        if not fn.endswith(".bytes"): continue
        ref=os.path.join(DSTS[0][1],"i18n",fn)
        if os.path.exists(ref) and md5(os.path.join(qi,fn))!=md5(ref): i18n.append(fn)
print("要同步: %d 张表 + %d 个 i18n 语言" % (len(todo), len(i18n)))
print("  表: %s" % ", ".join(f[:-6] for f in todo))
if SKIP or SKIP_PREFIX:
    print("  排除规则: %s %s" % (
        ("表=" + ",".join(sorted(SKIP))) if SKIP else "",
        ("前缀=" + ",".join(SKIP_PREFIX) + "*") if SKIP_PREFIX else ""))
else:
    print("  排除规则: 无（源与本地代码同分支配套）")

# ---------- 2) 备份 + 拷 ----------
os.makedirs(BAK, exist_ok=True)
stat={}
for tag,d in DSTS:
    if not os.path.isdir(d):
        print("  [!] %s 目录不存在，跳过: %s"%(tag,d)); continue
    bd=os.path.join(BAK,tag); os.makedirs(bd,exist_ok=True)
    n=0
    for fn in todo:
        dst=os.path.join(d,fn)
        if os.path.exists(dst): shutil.copy2(dst, os.path.join(bd,fn))
        shutil.copy2(os.path.join(Q,fn), dst); n+=1
    ni=0
    if i18n:
        di=os.path.join(d,"i18n")
        if os.path.isdir(di):
            bdi=os.path.join(bd,"i18n"); os.makedirs(bdi,exist_ok=True)
            for fn in i18n:
                dst=os.path.join(di,fn)
                if os.path.exists(dst): shutil.copy2(dst, os.path.join(bdi,fn))
                shutil.copy2(os.path.join(qi,fn), dst); ni+=1
    stat[tag]=(n,ni)
    print("  %-11s 表 %d 个 / i18n %d 个" % (tag,n,ni))

# ---------- 3) AllTableDataMd5.txt 只改对应行 ----------
qmd5=os.path.join(Q,"AllTableDataMd5.txt")
if os.path.exists(qmd5):
    qlines={}
    for l in io.open(qmd5,encoding="utf-8",errors="replace"):
        p=l.strip().split("\t") if "\t" in l else l.strip().split()
        if len(p)>=2: qlines[p[0]]=l.rstrip("\n")
    keys={f[:-6] for f in todo} | {f[:-6] for f in i18n} | {"i18n/"+f[:-6] for f in i18n}
    for tag,d in DSTS:
        p=os.path.join(d,"AllTableDataMd5.txt")
        if not os.path.exists(p): continue
        shutil.copy2(p, os.path.join(BAK,tag,"AllTableDataMd5.txt"))
        out=[]; ch=0
        for l in io.open(p,encoding="utf-8",errors="replace"):
            k=(l.strip().split("\t") if "\t" in l else l.strip().split())
            k=k[0] if k else ""
            if k in keys and k in qlines and qlines[k]!=l.rstrip("\n"):
                out.append(qlines[k]+"\n"); ch+=1
            else:
                out.append(l)
        io.open(p,"w",encoding="utf-8",newline="").write("".join(out))
        print("  %-11s AllTableDataMd5.txt 改了 %d 行" % (tag,ch))
print("\n备份在: %s" % BAK)
print("回滚: 把该目录下 client/GameServer/MapServer 各自拷回原位")
