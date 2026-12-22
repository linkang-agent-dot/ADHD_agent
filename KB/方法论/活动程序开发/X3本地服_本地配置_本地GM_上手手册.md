---
aliases: [X3本地服上手, X3本地配置导入, X3本地GM, 本地服搭建手册]
tags: [kind/方法论, proj/X3, type/本地环境, year/2026-09]
created: 2026-09-18
updated: 2026-09-18
verified: 2026-09-18 过独立命令体检（4 阻塞 + 7 warn 已修），命令行参数已回 argparse 源码核对；同日去硬编码服号，全文改 $SID/$CSID 参数化（GM 客户端另出通用版 tools/x3_gm.py，已与旧版对同一活服跑通对齐）；同日过第二轮独立验收（2 block + 4 warn 全修：字面 \n 续行 / §3.3 的 $T 被日期戳覆盖 / 速查卡旧参数注释 / 号快照刷新到 75 个 / 三处作者私有脚本路径补标注），修完逐条复跑命令验过
note: 「本地服 / 本地配置 / 本地GM」唯一入口。给已经拉好 X3 客户端仓 + 配置仓的人自助起服、灌配置、测功能。
---

# X3 本地服 · 本地配置 · 本地 GM 上手手册

> **读者**：已经把 X3 代码仓（`C:\x3-project`，含 `client/` + `server/`）和配置仓（gdconfig）拉到本机的人。
> **目标**：自己起一套本地服 → 把本地改的配置灌进去 → 用 GM 把功能开出来测。
> **本文只讲本地环境**。测试服/beta 部署走 `test-env-prepare-x3`，配置合并走 `gdconfig/scripts/x3_skill_merge.md`。
>
> 🔴 **服号（sid/centerid）必须换成你自己的，不能照抄本文的示例号。**
> 服号在**共享 etcd 里全局唯一**，你起一个别人正在用的号 = 抢占他的服（他起不来、你也可能起不来）。
> 本文命令一律用 `$SID` / `$CSID` 变量写，真值由 `server/Tools/local_conf.ini` 提供 —— **先读 §1.0 通用服设计把号定下来**，再往下走。
>
> ⚠️ 除服号外，本文的路径/端口/时间戳也都是**我这台机器 2026-09-18 的实测值**，照抄判定方法、别照抄数字。

---

## 0. 前提清单（开工前 10 分钟过一遍）

| 项 | 要求 | 怎么验 |
|---|---|---|
| .NET SDK | 8.0 | `dotnet --version` |
| Python | 3.6+，装 `openpyxl requests pandas`，另外 `pymongo`（清库用）、`psutil`（停服用） | `python -c "import openpyxl,requests,pandas,pymongo,psutil"` |
| Unity | **2022.3.61f1c1**（工程名 TavernLegend），版本不对会强制重导资源 | Unity Hub 里看 |
| 网络 | 必须在**公司网/VPN 内**，能通 `172.20.90.x` | `Test-NetConnection 172.20.90.151 -Port 27017` |
| Git LFS | **必装**（`.bytes` / PNG 都走 LFS，没装会拿到 130 字节指针文本且不报错，见 §2.5②） | `git lfs version`（本机 3.7.1） |
| 磁盘 | ≥ 10 GB 余量（worktree + 构建产物很吃盘） | — |

### 0.1 ☠ 本地服不是「全本地」的

`server/Resource/config/env/env.local.json` 里的 etcd / nats / mongo / redis / Gate **全指向 `172.20.90.x` 的共享基础设施**。你的本地服是**注册进共享 etcd、经共享 Gate 路由**的（所以服号全公司共享，见 §1.0）。所以：

- 断了公司网 = 本地服起不来（客户端卡在 75% 左右加载不动）。
- 那台机器上的 etcd/mongo 挂了，你本地服也跟着挂，**跟你的代码没关系**。
- `env.local.json` 里含 TGS/BI 的凭据字段，**别往外拷、别贴群里、别提交**。

### 0.2 两种 gdconfig 布局，行为不一样（第一个坑）

| 布局 | 路径 | `.git` 形态 | 特点 |
|---|---|---|---|
| **独立 clone**（推荐新人用） | `C:\x3\gdconfig` | 目录 | 正常仓，hooks 自己装，正常提交/推分支 |
| **submodule 布局 worktree** | `C:\x3-project\gdconfig` | **文件**，内容是 `gitdir: ../.git/modules/gdconfig` | 挂在代码仓里；hooks **拒绝在 baseline 分支（含 `dev`）直接提交**；`git status` 里的 `M gdconfig` **永远别去 commit** |

判布局：`cat <gdconfig>/.git` —— 报「是个目录」= 独立 clone；打出 `gitdir:` 一行 = submodule 布局。
> ⚠️ 2026-09-23 已修正：老仓 `C:\x3\gdconfig`（及 `gdcfg-*`）**09-22 起禁用，连查询都不行**；本文所有 `C:\x3\gdconfig` / `C:/x3/gdconfig` 路径一律换成真源 `C:\x3-project\gdconfig`（submodule 布局，`.git` 是 `gitdir:` 文件；改表在从 x3-project 根开的 sparse worktree 里做），读远端只认 `git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv`；裁定依据=用户 CLAUDE.md X3 默认运维规则 + memory reference_x3_gdconfig_repo（比本手册 09-18 晚）；详见 skill `x3-local-server` references/source-conflicts.md #1

> 我这台机器**两套都有**：`C:\x3\gdconfig`(dev) 用来改配置导表，`C:\x3-project\gdconfig`(qa) 是代码仓自带的。
> 我本机的私有脚本 `~/x3_local_redeploy.ps1`（**你机器上没有这个文件**，提它只为说明这个坑）默认读的是**后者**，很容易导致「我在 C:\x3\gdconfig 改的，脚本却去看 C:\x3-project\gdconfig」。**你自己写任何自动化脚本前，先确认它读哪个仓。**

### 0.3 首次配置（每个仓各做一次）

代码仓：

    cd C:/x3-project
    python scripts/setup-git-hooks.py

配置仓（Windows 直接跑 `setup.bat`，它会注册 tsv3way 单元格级合并驱动）：

    cd C:/x3/gdconfig
    setup.bat

🔴 **`tsv3way` 合并驱动必须装上**，否则 tsv 合并会**静默降级成行合并、丢行且不报冲突**。自检（必须非空）：

    git config --get merge.tsv3way.driver
    # 空 = 没装 → python scripts/install_hooks.py

导表还要一个本机私有文件（**仓里是空的，你必须自己写；且在 never-commit 名单里**）：`C:\x3\gdconfig\Tools\table_exporter\local.json`

    { "client_path": "C:/x3-project/client" }

**never-commit 名单**（gdconfig）：`.env`、`credentials.json`、`token.json`、`*service-account*.json`、`Tools/table_exporter/local.json`。

---

## 1. 起本地服

### 1.0 通用服设计：服号怎么来、为什么绝不能用别人的号

**本地服不是「你机器上的私有服」，它是注册进共享 etcd 的一个正式节点**（见 §0.1）。所以服号是**全公司共享的命名空间**，跟测试服/线上服的号挤在同一个池子里。

**一号一主：** 你起 `-sid 3080` 就是宣告「3080 归我」。别人正在跑 3080 的话，后起的那个会拿到 `NodeID 3080 already used` → `InitDiscovery Failed` → `Server Start Failed`；更糟的情况是先起的那个被顶掉、或者两边都半死不活。**所以：本文出现过的号（包括我的 3080 / 65）你一个都别用。**

#### 号是怎么组合出来的（三个数、两条公式）

| 参数 | 含义 | 取值 |
|---|---|---|
| `sid` | 你的 GameServer 服号，也是 MongoDB 库名 `gs_game_<sid>` | 自己挑一个空号 |
| `nid` | 节点号。**Game 的 nid = sid；Map 的 nid = sid + 1** | 由 sid 推出，不用单独挑 |
| `csid` | 你连哪个 CenterServer。要测跨服活动就自己起一个 Center，`csid` = 那个 Center 的号 | 自己挑一个空号（Center 号池和 sid 同一个池） |

两条公式：

    telnet/控制台端口 = 23000 + nid        （出自 TelnetModule.cs: var port = 23 * 1000 + Config.NodeID;）
    MapServer 的 nid  = sid + 1

⇒ 你的三个端口分别是 `23000+sid`（Game）、`23001+sid`（Map）、`23000+csid`（Center）。
☠ **`nid` 上限 42535**（端口最大 65535），sid 别挑超过这个数的。
☠ **sid 和 sid+1 是一对，别把两个人的号排成连号** —— A 用 3080，B 用 3081，B 的 Game 就会跟 A 的 Map 撞端口。**挑号一律隔开 ≥10**。

#### 怎么挑一个没被占的号

已被占用的号是可以查的 —— Center 启动时会把共享 etcd 里所有活着的服 discover 一遍并写进日志：

    cd /c/x3-project/server
    grep -o 'OnServiceUp, ServerID: [0-9]*' CenterServer/bin/Debug/net8.0/logs/center*.log | grep -o '[0-9]*$' | sort -n -u

我这台 2026-09-18 查到 **75 个号在用**：`100 102 200 202 220 222 230 240 250 260 270 272 274 280 290 292 300 345 350 400 410 450 460 462 470 480 498 500 520 529 530 900 920 950 951 952 953 954 955 956 959 962 966 970 998 1400 1560 1906 1907 1949 1960 1970 1980 1990 2020 2076 2080 2200 2300 2310 2520 2600 2640 3001 3010 3080 3090 3500 3540 3550 3700 3800 3949 9520 9998`。（同一台机器上，这个数只隔几小时就从 42 涨到 75 —— 它取决于你的 Center 日志攒了多久，**只能当「这些肯定别用」的黑名单，不能当「其余都安全」的白名单**。）
（这个列表**只是那一刻的快照**，不是权威台账；别人的服没起的时候查不到。**定号前找服务器/QA 那边确认一句**才稳。）

已知有语义的号段：

| 号段 | 用途 |
|---|---|
| **950-999** | **本地 KVK 地图服专用段**（`local_conf.ini` 的 `dkvk`，见 §1.9）—— 别拿来当 Game 的 sid |
| 3010 | TGS 新账号的默认落点。**本地别用这个号**，否则会跟「随机新建账号」的坑纠缠不清（见 §3.2） |
| 3080 / 65 | **我的**，本文示例值，你别用 |

#### 号定下来写在哪：`local_conf.ini` 是唯一参数源

仓里给了模板 `server/Tools/local_conf_template.ini`（`sid=200 / sname=hustg4 / centerid=61` —— **那是模板作者的号，同样别照抄**）。拷一份改成你自己的：

    cd C:/x3-project/server/Tools
    cp local_conf_template.ini local_conf.ini     # 已存在就直接改
    # 编辑成你自己的号：
    #   [server]
    #   sid=<你的号>
    #   centerid=<你的Center号>
    #   sname=<你的名字，便于别人认出这服是谁的>
    #   dkvk=                （不测 KVK 就留空）

⚠️ **`local_conf.ini` 是被 git 跟踪的**（不像 gdconfig 的 `local.json` 那样在 never-commit 名单里），所以**改完别 commit**，否则会把你的号推给全组。`git status` 里看到它变更就 `git checkout -- Tools/local_conf.ini` 或者干脆 `git update-index --assume-unchanged Tools/local_conf.ini`。
☠ 反过来也成立：**别人 pull 下来的 `local_conf.ini` 里是别人的号**，直接跑 `start_local_server.bat` 就等于去抢那个号。我这台上它的现值是 `sid=3001 / centerid=71`（既不是模板的 200/61、也不是我实际在跑的 3080/65）—— **三个数三处不同，这就是 §1.2「服号真源」那个坑的来源。**

#### 官方启动脚本本来就是「通用服」设计，用它别硬写号

`start_local_server.bat` / `start_local_center.bat` **不含任何硬编码服号**，它们从 `local_conf.ini` 读 `sid`/`centerid` 再拼命令行（Map 的 nid 是 `set /a nid=vsid+1` 算出来的）。也就是说：**号只在一个地方定义，脚本、日志名、端口全跟着走**。你要做的只是把 `local_conf.ini` 填对，然后：

    cd C:/x3-project/server/Tools
    start_local_center.bat skip-link     # 只在要测跨服活动时起
    start_local_server.bat  skip-link    # Game + Map

（`skip-link` = 跳过 `make-links.bat`，第一次装环境时**不要**跳，见 §1.3。两个 bat 结尾都有 `pause`，无头/脚本环境里会看起来像卡死 —— 服其实早起完了，见 §1.7。）
本文后面的命令一律写成 `$SID` / `$CSID`（Map 的 nid 写成 `$MapNid`），复制粘贴前先在你的 shell 里赋值，别照抄我的数字：

    # bash / git bash
    SID=<你的号>; CSID=<你的Center号>; MapNid=$((SID+1))
    # PowerShell
    $SID = <你的号>; $CSID = <你的Center号>; $MapNid = $SID + 1

（GM 客户端还支持 `export X3_SID=<你的号>` 省掉每次敲 `--sid`，见 §3.1。）

### 1.1 拓扑：三个进程，端口 = `23000 + NodeID`

端口公式出自 `TelnetModule.cs`：`var port = 23 * 1000 + Config.NodeID;`

| 进程 | sid | nid | csid | telnet/控制台端口 | 起不起 |
|---|---|---|---|---|---|
| CenterServer | `$CSID` | `$CSID` | —（自己不带 `-csid`） | `23000+$CSID` | 要测**跨服活动**就必须起；否则可以不起 |
| GameServer | `$SID` | `$SID` | `$CSID` | `23000+$SID` | 必须 |
| MapServer | `$SID` | **`$SID`+1** | `$CSID` | `23001+$SID` | 必须 |

命令行长这样（`$SID`/`$CSID` 换成 §1.0 定下来的你自己的号）：

    dotnet run --project CenterServer --no-build -- -sid $CSID -nid $CSID                -e local -ll debug -lf logs/center-$CSID.log
    dotnet run --project GameServer   --no-build -- -sid $SID  -nid $SID      -csid $CSID -e local -ll debug -lf logs/game-$SID.log
    dotnet run --project MapServer    --no-build -- -sid $SID  -nid <$SID+1>  -csid $CSID -e local -ll debug -lf logs/map-$SID.log

> 我这台机器实际在跑 `sid=3080 / csid=65`（`Get-CimInstance Win32_Process` 查得）。下文的命令一律用 `$SID` / `$CSID` 写，**只有贴出来的日志样例、报错样例还留着 3080/65** —— 那是我的号，看的时候心里换成你自己的。

**cwd 一律是 `C:\x3-project\server`**（不是 `Tools/`）。cwd 错了配置和 Hotfix 全找不到，见 §2.1。

### 1.2 ☠ 服号真源：四个地方写着四个数，全都可能是错的

下表是**我这台机器 2026-09-18 的实况**，举出来是让你知道这几处会各说各话 —— 你的机器上数字不同、但打架的结构一样。

| 来源 | sid | centerid |
|---|---|---|
| `server/Tools/local_conf.ini` | **3001** | **71** |
| `server/Tools/local_conf_template.ini` | 200 | 61 |
| `~/x3_local_redeploy.ps1` 默认值 | 3080 | **61** |
| `~/x3_redeploy.ps1` 默认值 | 3080 | 65 ✅ |
| **实际在跑的** | **3080** | **65** |

`local_conf.ini` 会被还原成 `sid=3001`（**别人提交进仓的号**，见 §1.0 末段），**直接跑 `start_local_server.bat` 会给你起一个 3001 服（端口 26001）**，日志显示「起服成功」，但客户端和 GM 全连不上 —— 排查时极易误判成「起服失败」。

你的机器上这张表同样会四处打架（模板号 / 别人提交的号 / 脚本默认值 / 你实际起的号）。**一律以「跑着的进程命令行」为准。**

**判真源，只认这两条**：

1. 跑着的进程命令行：`Get-CimInstance Win32_Process -Filter "Name='dotnet.exe'" | Select CommandLine`
2. Center 的日志文件名 + 行首进程标签：`CenterServer/bin/Debug/net8.0/logs/center*.log` 里行首那个 `[<csid>-<csid>-1]`（我这台是 `center-65.*.log` + `[65-65-1]` → Center = 65）。

### 1.3 make-links：20 条软链，一步走错烧一小时

`server/make-links.bat` → `MakeLink.py`，建 20 条 server↔client 的共享代码/资源软链，例如：

    "GameServer/cspb/Protos":               "../client/Assets/Scripts/Protos",
    "GameServer/CSSharedCommon":            "../client/Assets/Scripts/CSShared/Common",
    "GameServer.Hotfix/CSSharedGameHotfix": "../client/Assets/Scripts/CSSharedHotfix/Game",
    "Resource/Assets/Res/MapCommon":        "../client/Assets/Res/MapCommon",
    "Resource/Assets/Res/Config/ProtoGen":  "../client/Assets/Res/Config/ProtoGen",

三个坑：

- **要 UAC 提权**（建 symlink 需要管理员），且脚本结尾有 `pause` → 非交互跑会卡住。
- **它先 `DelLink()` 再 `MakeLink()`** ⇒ **中途 kill 掉 = 20 条链全没了**，接着 build 会爆 ~295 个 `CS0246`（类型找不到）。
- 已经建好就不用重建：起服脚本传 `skip-link` 参数跳过。

**链断了但不想提权**：用 junction 修（junction 不需要管理员）：

    pwsh "C:\ADHD_agent\KB\方法论\活动程序开发\tools\relink_server_junctions.ps1"

### 1.4 起服

**首选官方 bat**（号从 `local_conf.ini` 读，见 §1.0）：

    cd C:/x3-project/server/Tools
    start_local_center.bat skip-link     # 只在要测跨服活动时起
    start_local_server.bat  skip-link    # Game + Map

**手动版**（想显式控制参数、或者 bat 的 `start /wait make-links.bat` 要提权 / 结尾 `pause` 卡住了非交互环境时用）。PowerShell，先把你的号定义成变量：

    $SID    = <你的号>          # 例：2610
    $CSID   = <你的Center号>    # 例：2650；不起 Center 就用不到
    $MapNid = $SID + 1
    $srv = 'C:\x3-project\server'

    # ① 先编两个 Hotfix（bat 起服时也会强制编，任一失败就中断）
    cd $srv
    dotnet build GameServer.Hotfix/GameServer.Hotfix.csproj -v q --nologo   # 判据: 结尾「0 个错误」
    dotnet build MapServer.Hotfix/MapServer.Hotfix.csproj  -v q --nologo

    # ② Center（只有要测跨服活动才需要；长期不跑的话必须先 dotnet build CenterServer.Hotfix，
    #    否则 --no-build 起会在 preload 崩 InvalidProtocolBuffer）
    Start-Process dotnet -WorkingDirectory $srv -WindowStyle Minimized -ArgumentList `
      'run','--project','CenterServer','--no-build','--','-sid',"$CSID",'-nid',"$CSID",'-e','local','-ll','debug','-lf',"logs/center-$CSID.log"

    # ③ GameServer
    Start-Process dotnet -WorkingDirectory $srv -WindowStyle Minimized -ArgumentList `
      'run','--project','GameServer','--no-build','--','-sid',"$SID",'-nid',"$SID",'-csid',"$CSID",'-e','local','-ll','debug','-lf',"logs/game-$SID.log"

    # ④ MapServer（nid = sid + 1）—— 普通重启可以隔 ~5s 背靠背起；清过库必须先等 ServerInfo，见 §1.7④
    Start-Process dotnet -WorkingDirectory $srv -WindowStyle Minimized -ArgumentList `
      'run','--project','MapServer','--no-build','--','-sid',"$SID",'-nid',"$MapNid",'-csid',"$CSID",'-e','local','-ll','debug','-lf',"logs/map-$SID.log"

节奏：**~6s 端口起来，~20s telnet 里的 Roslyn 脚本引擎才编译完**。GM 发早了回 `ScriptEngine is not ready`，等一会儿重发即可。

（我本机还有个 `~/x3_redeploy.ps1` 一键重部署脚本，**它的默认参数是我的号**；你要用必须 `-Sid <你的号> -CenterId <你的Center号>` 显式传参，不传 = 抢我的服。）

### 1.5 日志在哪 + 一个必知的命名规则

日志路径由 `Resource/config/log4net.xml` 的 `<file value="logs/" />` 决定 —— **相对进程 cwd**，所以落在：

    server/GameServer/bin/Debug/net8.0/logs/game-$SID.<YYYYMMDD>.log
    server/MapServer/bin/Debug/net8.0/logs/map-$SID.<YYYYMMDD>.log
    server/CenterServer/bin/Debug/net8.0/logs/center-$CSID.<YYYYMMDD>.log

⚠️ **文件名取决于你用哪个启动器**：官方 `start_local_center.bat` 传的是 `-lf logs/center.log`（**不带号**），所以官方起的 Center 日志叫 `center.<YYYYMMDD>.log`；上面 `center-$CSID.*` 这个名字来自本文 §1.4 的手动命令行。Game/Map 两个 bat 传的是 `logs/game-<sid>.log` / `logs/map-<sid>.log`，和上面一致。

☠ **`-lf` 给的是「基名」，log4net 一定会追加日期后缀**（`logs/game-$SID.log` → `game-<SID>.20260918.log`）。**裸名那个文件永远不存在** ⇒ grep 一律带通配：`grep ... logs/game-$SID.*.log`。

行首格式 `[%serverID-%nodeID-%thread]`，所以（拿我的 3080/65 举例）`[3080-3080-1]` = GameServer、`[3080-3081-*]` = MapServer、`[65-65-1]` = Center；你的行首则是 `[<你的sid>-<你的sid>-1]` 这种。

### 1.6 验收三层（缺一不可）
> ⚠️ 2026-09-23 已修正：`grep -c` 数 Server Start Success 会误判（bat 清不清 logs 不一致，旧日志里的 Success 也算）。就绪判据改为：取启动前时刻 T0，要求**最后一条 Success 的时间戳 > T0**，再加进程在 + telnet banner 非 0 字节；裁定依据=官方 `C:\x3-project\.claude\skills\start-server\SKILL.md`「ready / stopped 判据」08-14 实证；详见 skill `x3-local-server` references/source-conflicts.md #8

（下面是 bash/git bash；`$SID` 没赋值的话先 `SID=<你的号>`。）

    cd /c/x3-project/server
    # 1) 起服成功
    grep -c 'Server Start Success' GameServer/bin/Debug/net8.0/logs/game-$SID.*.log
    # 2) 零 Hotfix 版本不匹配（有这两个词 = Hotfix 与主程序集对不上）
    grep -c -E 'ReflectionTypeLoadException|Could not load type' GameServer/bin/Debug/net8.0/logs/game-$SID.*.log   # 要 0
    # 3) 端口通 + GM 能应答（端口 = 23000+SID，见 §3.1）
    python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid $SID "!gm GMGetServerTime"       # errCode=0

外加一条查 Hotfix 是否落到运行目录（见 §3.3）：

    Get-ChildItem C:\x3-project\server\Resource\Hotfix\Debug\*.dll | Select Name,LastWriteTime

### 1.7 起服/停服的五个坑

**① etcd 租约没释放 → 起不来，而且只有日志会说**

`Stop-Process -Force` 后立刻重启 → 日志 `NodeID <sid> already used` → `InitDiscovery Failed` → `Server Start Failed`。**现象极迷惑**：进程在、端口空着，什么都不报。解法：等 **20~60s** 再起；或者优雅停（等日志出 `Server Stop Success`）。

**② 停服**

    python C:/x3-project/server/Tools/stop_gs.py --server_id $SID --grace 10

按 `-sid` 精确匹配（进程名 + `--root` 仓路径都校验），优雅 CTRL_BREAK → 超时强杀，连整个进程树一起。依赖 `psutil`。应急可以 `taskkill /F /IM GameServer.exe` + `taskkill /F /IM MapServer.exe`（本地测试服可接受）。

**③ 运行中构建会撞文件锁**

服还在跑时 build 主工程 → `MSB3026` / `MSB3021` / `MSB3027`。**这些是构建流程错误、不是代码错误** —— 判代码只认 `CS` 开头的。只想验编译能不能过：

    dotnet msbuild GameServer/GameServer.csproj -t:"ResolveReferences;CoreCompile" -p:BuildProjectReferences=false

**④ 清库后起 Map 必须先等 ServerInfo**

`drop_db.py` 把 `gs_game_<你的sid>` 整库删了 ⇒ **`ServerInfo` 记录也没了**。MapServer 启动时 `ServerInfoMgr.OnInit` 查 `ServerInfo._id==sid` 查不到 → `ServerInfo not found! <你的sid>` → `Server Start Failed`。ServerInfo 由 GameServer 在空库上自己写，但**要等几分钟**（实测 ~5min）。所以清库后时序是：

    起 Game → python Tools/wait_server_info.py <你的sid> 600 → 再起 Map

（不清库的普通重启 ServerInfo 已存在，Game/Map 背靠背起没问题。）Map 失败**不影响 Game**，补等 ServerInfo 后单独起 Map 就行，不用重起 Game。

**⑤ 导表后裸 `--no-build` 重启会崩**

配置 .bytes 换了新 schema、服务端二进制没跟着重编 ⇒ 启动期预载抛 `InvalidProtocolBufferException`（栈 `CfgHelper.StartPreloadData`）→ `Server Start Failed`。**现象很迷惑**：telnet 端口照常起（崩在端口之后）、连得上、脚本引擎 ready，但所有 `!gm` / `!dump` 只回显不返结果。

⚠️ **reload 不崩 ≠ fresh 启动不崩** —— reload 只载改动的表，fresh 启动 preload 全表，某张没 reload 过的表 schema 不匹配才暴露。

### 1.8 清库全服重启（要清玩家数据时）

`Tools/reset_local_server.bat` 是官方版（停→drop_db→重编→起），但有 `pause` + `dotnet test` 卡非交互；它认 `skip-test`（跳 `dotnet test`）和 `with-link`（顺带跑 make-links）两个参数，而且**重编的是主 csproj、不含 `GameServer.Hotfix.csproj`** ⇒ 只改了 Hotfix 代码跑它没用，走 §3.3 四步。手动版：

    cd /c/x3-project/server
    python Tools/stop_gs.py --server_id $SID --grace 10
    python Tools/drop_db.py --server_id $SID          # ⚠️必须用 --server_id 旗标，位置参数会 usage error；无交互确认直接删
    dotnet build GameServer.Hotfix/GameServer.Hotfix.csproj -c Debug
    dotnet build MapServer.Hotfix/MapServer.Hotfix.csproj  -c Debug
    # 起 Game → wait_server_info → 起 Map（见 §1.7④）

`drop_db.py` 干什么：删 MongoDB `gs_game_<你的sid>`（`172.20.90.151:27017`）整库 + 清 `Common.CrossServerActivity` 里该 sid 的记录。`sid<100`（Center）才额外清 `PrefsInfo` 时间偏移。**不碰 Center。**

清库的连带后果（都踩过）：

- **服务器时间回真实当天**（`GMSetServerTimeOffset` 的偏移随玩家库一起没了）。
- **一个玩家都没有** ⇒ 所有 `@<uid>` 的 GM 报 `errCode=1001005 ErrCodeLoadPlayerFail`（不是配置错）。**必须先让客户端登一次**把号在新库重建出来。
- **号的海域会重置**（实测某号清库前海域 8、重登后变海域 1）⇒ 一律用**被测号自己**当 `@uid` 开活动。

另有 `clean_gs.py`：删角色 + drop `gs_game_{sid}` + 删 `Common.PrefsInfo._id={sid}` + 删该 sid 的 `Common.CrossServerActivity`。TGS 参数从 `env.{env}.json` 读，**`--env` 必填**（`clean_gs.py:295`，本地填 `local`），`--env-dir` 只改去哪个目录找这个 json：

    python Tools/clean_gs.py --env local --server_id $SID   # （2026-09-23 修正，原写 --sid；argparse 见 server/Tools/clean_gs.py，--server_id 与 --env 均必填）

比 `drop_db.py` 干净些。

### 1.9 跨服 KVK 地图服（要测 GVG/KVK/ZVZ 才用）

`local_conf_template.ini` 里的 `dkvk` = 本地 KVK 地图服 id，建议取 **950-999**。起法（`Tools/start_local_kvk.bat` 的等价手动版）：

    dotnet run --project MapServer --no-build -- -sid <dkvk> -nid <dkvk> -csid $CSID -e local -ll debug -lf logs/kvk-<dkvk>.log

---

## 2. 导入本地配置

这一节是全篇最容易翻车的地方。**核心认知：配置有 4 份拷贝，谁读哪份取决于启动方式，只能靠 md5 对账。**

### 2.1 配置真源地形（先看清再动手）
> ⚠️ 2026-09-23 已修正：老仓 `C:\x3\gdconfig`（及 `gdcfg-*`）**09-22 起禁用，连查询都不行**；本文所有 `C:\x3\gdconfig` / `C:/x3/gdconfig` 路径一律换成真源 `C:\x3-project\gdconfig`（submodule 布局，`.git` 是 `gitdir:` 文件；改表在从 x3-project 根开的 sparse worktree 里做），读远端只认 `git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv`；裁定依据=用户 CLAUDE.md X3 默认运维规则 + memory reference_x3_gdconfig_repo（比本手册 09-18 晚）；详见 skill `x3-local-server` references/source-conflicts.md #1

服务端读配置的路径写在 `ServerCommon/GameService.Reload.cs`，**是相对 cwd 的**：

    private const string TABLE_DATA_MD5_FILE = "Assets/Res/Config/ProtoGen/AllTableDataMd5.txt";
    #if DEBUG
            sHotfixFolderPath = Path.Combine(Directory.GetCurrentDirectory(), "Hotfix", "Debug");
    #endif

而 `common.targets` 有两条决定性配置：`<RunWorkingDirectory>../Resource</RunWorkingDirectory>`，以及 `Target Name="CopyResourceFiles" AfterTargets="Build"` —— 把 `Resource/**` 整个拷进 `$(TargetDir)`。

⇒ 于是本机上同时存在这些 ProtoGen（2026-09-18 实测）：

| 路径 | 形态 | .bytes 数 | manifest mtime |
|---|---|---|---|
| `client/Assets/Res/Config/ProtoGen/` | **实体目录（权威源）** | 491 | 09-18 15:41 |
| `server/Resource/Assets/Res/Config/ProtoGen/` | **软链 → client 那份** | = client | = client |
| `server/GameServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen/` | **实体拷贝**（build 时 CopyResourceFiles 生成） | 492 | 09-18 16:07 |
| `server/MapServer/bin/.../ProtoGen/` | 实体拷贝 | 492 | 09-17 20:05 |
| `server/CenterServer/bin/.../ProtoGen/` | 实体拷贝 | 485 | **09-09 21:00** |

⚠️ bin 侧那三份的 mtime/md5 **每次 `dotnet build` 都会被刷新**，上表时间戳只是「本机某一刻的快照」——你要判的是**四份之间一致不一致**，不是对上我这些数字。

`server/Resource/.../` 下还躺着两个**诱饵软链**，别踩：`ProtoGen.broken-junction-20260828`、`ProtoGen.pre_marina_card91`。

🔴 **所以「只拷 client 那份」这句话在两种启动方式下结论相反**：

- 若进程 cwd 落在 `server/Resource`（`RunWorkingDirectory`）→ 读的是那条软链 = client 那份 ⇒ **喂一次两边生效**。
- 若进程从 `bin/Debug/net8.0` 起（`dotnet run --project GameServer` 这套实测就是这样）→ 读的是 **bin 下那份实体拷贝**，只拷 client **服务端永远吃不到**。现象＝**界面看着对，活动实例/绑定/旁挂全不生效**。

**别凭印象判，一条命令对账**：

    python "C:/ADHD_agent/KB/方法论/tools/x3_protogen_feed_check.py" --export C:/x3/gdconfig
    # 退出码 0=全一致 / 1=有不一致（会逐个打出 md5 和 mtime）
    # 加 --trace 反查是哪条会话把文件盖掉的；加 --feed 重喂（自动备份）

> 本机现状就是活的例子（09-18 实测 `ActvOnline.bytes`）：client `e568ba93…` 与 GameServer bin `e568ba93…` 一致（刚 build 过），但 **MapServer bin 是 `3cf77a1c…`（09-17）、CenterServer bin 是 `2a3e1b12…`（09-09）** —— 三份 bin 各自落后到不同天。只喂 client 那份，Map/Center 永远读旧配置。

**结论（照做就不会错）**：**四份全喂 + md5 复验**，别赌哪份生效。

### 2.2 改配置：直接改 tsv，别碰 xlsx

2026-05-29 已迁 TSV 缓存：**非翻译配置改动直接改 `<gdconfig>/tsv/`**。

☠ **绝不要对已经手改过的表跑 `xlsx_to_tsv.py` 重生成** —— 会把你的改动覆盖回旧值。

tsv 格式：**第 1-6 行是表头，数据从第 7 行开始**。

查表用现成 CLI，别手写解析：

    cd C:/x3/gdconfig
    python Tools/query_table.py list                       # 列所有表
    python Tools/query_table.py schema <表名>               # 看字段
    python Tools/query_table.py query  <表名> ID=101108          # 过滤是位置参数 field=value，没有 --where
    python Tools/query_table.py query  <表名> ID=101108 --limit 5 --json
    python Tools/query_table.py search <关键字>

改之前 **`git branch --show-current` 确认分支**（gdconfig 分支模型 `master ← qa ← dev`）。

### 2.3 导表

    cd C:/x3/gdconfig
    Tools/table_exporter/export_table.bat        # 它会先 pull_if_behind.py，再跑 ExportTable.py

☠ **手动跑 `ExportTable.py` 必须 cwd = `Tools/table_exporter`**，否则**静默 exit 0 什么都不干**。

成功判据（三个都要看到，且**无 Exception**）：`protoc 成功` / `generate localization bytes success` / `MD5`（写 manifest）。

产物落在 **`<gdconfig>/temp_dev/ProtoGen/`**（不是直接落客户端）。

☠ `repeated` 字段必须导成 **packed**，unpacked C# 读不了会崩。这道闸我是内建在自己的私有脚本 `~/x3_local_redeploy.ps1` 里的（**你机器上没有**，要就自己加一句）—— 读 `ServerSegment.bytes` 数 `0x2a` 出现次数，为 0 就中止并报「★导出的 repeated 字段是 UNPACKED — C# 读不了会崩!」。手查一行也够：

    python -c "d=open(r'<gdconfig>/temp_dev/ProtoGen/ServerSegment.bytes','rb').read(); print(d.count(b'*'))"   # 0 = UNPACKED，别灌

### 2.4 灌到本地服（4 个消费方）

一条命令版（推荐）：

    python "C:/ADHD_agent/KB/方法论/tools/x3_sync_bytes_to_local.py" --src C:/x3/gdconfig/temp_dev/ProtoGen
    #   加 --dry-run 先看会改什么

它只同步 md5 真的不一样的表（含 `i18n/*.bytes`），并且 **只改 `AllTableDataMd5.txt` 里动过的那几行**。
> ⚠️ 2026-09-23 已修正：`x3_sync_bytes_to_local.py` **只覆盖 client + GameServer + MapServer，不含 CenterServer**（源码第 54-55 行），不算「一条命令喂四份」；一条命令版改用 `python "C:/ADHD_agent/KB/方法论/tools/x3_protogen_feed_check.py" --feed`（默认目标含 CenterServer bin，第 137 行遍历 Game/Map/Center），或 sync_bytes 后手补 Center；详见 skill `x3-local-server` references/source-conflicts.md #10

或者半自动的官方链路 `<gdconfig>/local_reload.bat`：`pull_if_behind.py`（自己+client）→ `export_table.bat` → `GenCSharp.py` → `copy_numeric_files.py` → `xcopy temp_dev\ProtoGen` 到 `<client>/Assets/Res/Config/ProtoGen`。**注意它只喂 client 那一份**，服务端 bin 下那三份要另外补（§2.1）。

四个消费方，一个都不能漏：

| 消费方 | 路径 | 漏了的现象 |
|---|---|---|
| Unity Editor | `client/Assets/Res/Config/ProtoGen/` | 界面上看不到新配置 |
| GameServer | `server/GameServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen/` | 活动开不出来/奖励空 |
| MapServer | `server/MapServer/bin/.../ProtoGen/` | 地图侧逻辑用旧值 |
| CenterServer | `server/CenterServer/bin/.../ProtoGen/` | 跨服活动用旧值 |
| 附带 | `tableResInfo.txt`（`copy_numeric_files.py` 管）+ **16 个 i18n 语言包** | 文案空白 / DK 显示成上一张图 |

### 2.5 三条铁律

**① `AllTableDataMd5.txt` 只改你动过的那几行**

格式是 `Name.bytes : <md5>`（**空格-冒号-空格**）。按空白裸切会把 `:` 当成 md5 → 假报「全不符」。整份替换会冲掉别人在途的改动（这文件多人同时改）。**不改 manifest 的后果**：服务端认为该表没变，**直接跳过，你的配置不生效**。

**② `.bytes` 走 Git LFS**

`git show <ref>:<path>` 只给你一个 **~130 字节的指针文本**，直接拷过去 = 灌了一坨垃圾**且不报错**。必须 `git cat-file -p ... | git lfs smudge`，或者 `git lfs pull --include="Assets/Res/Config/ProtoGen/**"`（**用 `**` 不是 `*`，`*` 会漏 `i18n/` 子目录**）。

**③ 想验「我的改动到底进没进 bytes」—— 数字节**

proto3 不写默认值 ⇒ **把 N 个字段设成 0，bytes 正好缩小 2N 字节**。字节数差是最快的「落地了没」判据。

手工解 protobuf：`int32 field N` 的 tag = `(N<<3)|0`。例：`RechargeAmount` 是 field 11 → tag `0x58`，`99` = `58 63`，`499` = `58 f3 03`；`id 101108` = `08 f4 95 06`。

### 2.6 热更 vs 必须重启

| 改了什么 | 够不够热更 |
|---|---|
| 只改配置**值**（schema 不变） | ✅ `!gm ReloadGameServer` |
| 配置**加列/改字段类型**（schema 变） | ❌ 必须重编服务端 + 重启，否则 `Server Start Failed` |
| `server/GameServer.Hotfix/**` 代码 | ✅ 可运行中编译，然后走 §3.3 的 Hotfix 四步 |
| `client/Assets/Scripts/CSSharedHotfix/**` 代码 | ❌ **必须停服**（GameServer 主工程也编这批源码 → 主工程重编 → 运行中的服锁着 `ServerCommon.dll` → `MSB3021`）。`--no-dependencies` 救不了，会爆 35 个 `CS0246` |
| 主工程 `GameServer/**` 代码 | ❌ 停服重启 |

热更：`python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid $SID "!gm ReloadGameServer"`

☠☠ **telnet 回 `errCode=0` 不代表 reload 成功** —— 异常只在服务端日志里。**每次 reload 必查日志**：

- 成功 = `OnReload finished` + `reload[N] success`，且**无 `Reload error`**
- 失败 = `ERROR TFW.D - Reload error: ... InvalidProtocolBufferException`

☠ **reload 遍历到哪炸到哪、不回滚**：日志按序 `Load Table Data: X.bytes`，**炸点之前的表已经进内存生效了**。

`InvalidProtocolBufferException` / `ConstCfg invalid UTF-8` 有两个根因，**先用 md5 分诊**：

- 本地 .bytes md5 **≠** manifest 里该表 md5 → **LFS blob 陈旧** → `git lfs pull`。
- 本地 .bytes md5 **==** manifest → **不是 LFS 问题**，是 **bytes 的 schema 比服务端二进制新**（整目录 `git checkout origin/<br> -- ProtoGen/` 时把别人改的表一起拉进来了）→ **只能重编服务端**。

**最小侵入法**（工作区有在途改动时必须这么做，别整目录 checkout）：

1. `git checkout HEAD -- <ProtoGen目录>` → `git lfs pull --include="<ProtoGen>/**"`
2. 还原你备份的本地改动文件（= 精确复原「服务端启动时的状态」）
3. **只** checkout 你改的那几张 `.bytes` + 单独 lfs pull 它们
4. **手改 manifest 里这几行的 md5**
5. reload —— 此时清单只含目标表，碰不到别人的新 schema

> 🪤 备份 ProtoGen 本地改动时**别平铺 cp**：`i18n/` 下有 `cn/en/jp/kr.bytes`，平铺后和顶层文件名空间混在一起。还原时判归属：先试顶层 `$P/$name`，否则 `$P/i18n/$name`。

**客户端侧**：配置在 Play 启动时一次性预载，**Refresh 不重载** ⇒ 必须**退出 Play 再进**。

### 2.7 环境体检（「改了没变化」先跑这个）

    python "C:/ADHD_agent/KB/方法论/tools/x3_env_doctor.py"

查 8 项：两仓分支**血统**（配置仓和客户端仓挂在不同血统上 = 环境是拼接体，任何一侧的验收结论都不可信）、三层配置 md5 一致性、manifest 自洽性、bytes 溯源（横比全机 worktree 的 temp_dev，定位是谁盖的）、进程启动时间 vs 配置 mtime、GameServer telnet 端口活性、磁盘、worktree 数量。

⚠️ 本机同时开多个 gdconfig worktree 时，**client 那份 ProtoGen 是全局唯一共享写入点，谁后拷谁赢** ⇒ 会出现「`ActvOnline.bytes` 是你的、`Reward.bytes` 是别人的」这种半新半旧状态，表现成「活动开出来了但奖励格子空」的**假 BUG**。

定位是谁盖的用 **`x3_protogen_feed_check.py --export <你的gdconfig> --trace`**（`--trace` 是这个工具的参数；`x3_env_doctor.py` 只吃 `--gdconfig` / `--client`，没有 `--trace`）。

---

## 3. 本地 GM 与测试

### 3.1 两个 GM 通道（分不清会白折腾半天）

| 通道 | 走哪 | 形式 | 管什么 |
|---|---|---|---|
| **server-scope** | telnet 到 `23000+SID` | `!gm <cmd>` | 服务器级：重载、服务器时间、部署服务器活动 |
| **player-scope** | 也是 telnet，但**必须带 `@uid`** | `!gm @<uid> <cmd>` | 玩家级：加等级、发道具、按 cfgID 开活动 |
| **客户端 player-scope** | Unity 里调 | `Logic.G.Player.GetMeta("basic").SendGmCmd(cmdName, rawCmd, 0)` | 少数只在客户端派发的 GM |

telnet 客户端 —— 用 KB 里那份**通用版**（服号靠参数，不写死任何人的服；一个默认端口都不给，逼你显式说自己是哪个服）：

    T='C:/ADHD_agent/KB/方法论/tools/x3_gm.py'
    python "$T" --sid $SID           "!gm GMGetServerTime"   # Game  （端口 23000+sid）
    python "$T" --sid $SID --map     "!gm ..."               # Map   （端口 23001+sid）
    python "$T" --csid $CSID         "!gm ..."               # Center（端口 23000+csid）
    python "$T" --port <端口>         "!gm ..."               # 直接给端口
    python "$T" --sid $SID --wait 15 "!gm ..."               # 刚重启/日志刷屏时回包慢，调大到 12-20

嫌每次敲 `--sid` 烦就设环境变量：`export X3_SID=<你的号>`（cmd: `set X3_SID=<你的号>`）。

（它把命令体和 CRLF 分成两个包发 —— 服务端只有在包以 CR 开头时才派发，见 `TelnetServer/Server.cs`。）

`SendGmCmd` 的 `cmdName` 规则：**服务端 `[GMHandler]` 方法名去掉 `GM` 前缀、转小写**。例：`GMAddLevel` → `gmaddlevel`。

**报错含义速查**：

| errCode | 含义 |
|---|---|
| `0` | 成功 |
| `21` `entity is not existed` | player-scope 的 GM 没带 `@uid` |
| `1001005` `ErrCodeLoadPlayerFail` | `@uid` 这个号在库里不存在（清库后最常见）→ 先让客户端登一次 |
| `1017001` `activity config not found` | 那个 AO 的 `IsOn=0`，或该表没导进 .bytes |
| `1017011` `ErrCodeActivityCreateFailedServerNotSupported` | **消息误导**，多半是 **BaseActvID 互斥** → 去日志 grep `BaseActvID` |
| `1017012` `no server activity found` | 玩家存在，只是还没这个活动（可开） |
| `10` `already exist N activities` | 已经开着了，不用再开 |
| `10 cross-server... type=50` | 跨服活动（许愿池等）**本地单服开不了**，硬限制 |

### 3.2 建号 / 常用 GM / 时间旅行

**☠ 别用 GMDebug 的「随机新建账号」**：它会转 UDID，新 TGS 账号默认落到 **server 3010**（本地不存在）→ 掉线循环；机器人号会被 `ErrCodeRobotLoginForbidden(1001017)` 拒。中招后：清 PlayerPrefs 的 `universal_udid_key` / `udid_suffix_key` / `LoginFlag`。

**正确建号**（客户端侧）：构造 `UICreateRoleServerData{ServerId=<你的sid>}` → `WndMgr.Show(typeof(UI.UICreateRoleTips), ...)` → 点 `Root/btn_confirm`。

已验证可用的 GM：

- `gmaddlevel` — ☠ **新号是 1 级，很多活动门槛是 ≥5 级**。**先升级再去碰阈值**，顺序错了白测。
- `gmskipallguide` — 跳新手引导
- `GMAddInnerCurrency` — 加内部货币（×100）。**不会抬 `TotalPayMoney`**
- `ReloadGameServer` — 热更配置 + Hotfix。**不重新编译源码**
- `GMGetServerTime` / `GMSetServerTimeOffset` — 时间旅行。**偏移是持久化的**，重启后直接从偏移后的时间起（也 set 不回去，rewind 会被拒）；**清库会把偏移一起清掉**
- `DeployServerActivity <cfgId> <start> <end>` / `ForceRemoveServerActivity <activityId>` — **只对服务器级活动**
- `GMAddServerActivityByCfgId <AO> <分钟>` / `GMPrintServerActivityByCfgId <cfgId>` — player-scope，**开任何活动前先 Print 查**（同 cfgID 已存在会被拒）

☠ **没有任何 GM 能模拟真实充值** ⇒ `TotalPayMoney` 只能靠真流程涨，而且**没有重置的 GM**。

### 3.3 改服务端代码怎么让本地服生效：Hotfix 四步

☠ **头号坑：编译成功 ≠ 运行时加载到**。两个目录**没有任何自动同步**：

    编译输出 → server/GameServer.Hotfix/bin/Debug/net8.0/GameServer.Hotfix.dll
    运行加载 → server/GameServer/bin/Debug/net8.0/Hotfix/Debug/GameServer.Hotfix.dll   ← 大写 H

（运行路径来自 `GameService.Reload.cs` 的 `<cwd>/Hotfix/Debug`。）

    cd /c/x3-project/server
    # ① 编（判据：结尾「0 个错误」；那 1200+ 个 IDE0004/IDE0007 警告是仓里存量，与你无关）
    dotnet build GameServer.Hotfix/GameServer.Hotfix.csproj -v q --nologo
    # ② 备份 + 推 dll/pdb
    #    ⚠️ 运行目录里的既有惯例是**同目录后缀文件**（GameServer.Hotfix.dll.bak_20260901/0902/0910），
    #       不是 bak_日期 子目录 —— 那个目录不存在，别往里 cp。
    D=GameServer/bin/Debug/net8.0/Hotfix/Debug
    STAMP=$(date +%Y%m%d)      # ☠ 别写成 T= —— §3.1 的 $T 是 GM 客户端路径，会被覆盖
    cp $D/GameServer.Hotfix.dll      $D/GameServer.Hotfix.dll.bak_$STAMP
    cp $D/GameServer.Hotfix.pdb      $D/GameServer.Hotfix.pdb.bak_$STAMP
    cp $D/GameServer.Hotfix.md5.json $D/GameServer.Hotfix.md5.json.bak_$STAMP
    cp GameServer.Hotfix/bin/Debug/net8.0/GameServer.Hotfix.dll GameServer.Hotfix/bin/Debug/net8.0/GameServer.Hotfix.pdb $D/
    # ③ 更新同目录 *.Hotfix.md5.json 的 dll_md5 / pdb_md5
    # ④ python "$T" --sid $SID "!gm ReloadGameServer"   → errCode=0 + reload game server finished

`script_md5` 算法未知，手工推 dll 只能更新 `dll_md5`/`pdb_md5`。裸 `!gm ReloadGameServer` **不传 scriptMd5 ⇒ 跳过校验直接加载**，所以本地能用；**正式发版别用这套手工流程**（正式链路是 `Tools/BuildTools/hotfix_project_build_helper.py` 的 `gen_md5_info`，它写 `<Target>.md5.json` 并把 dll+pdb 拷进 `server/Resource/Hotfix/{Debug|Release}/`）。

**✅ 怎么确认「运行的真是新代码」—— dll 字符串指纹法**

别信时间戳，别信 `errCode=0`。在改动里留一个可搜的字符串（改日志文本最省事），然后：

    raw = open(dll, "rb").read()
    raw.count("你留的那句话".encode("utf-16-le"))   # .NET 字符串是 UTF-16LE

新 dll 命中 1 / 旧 dll 命中 0，**反过来查旧文本也要对上**，两边都对才算推对了。

（`ℛ*<guid>#10-0 reason=noLocation` 这类 telnet 警告只说明走了可卸载 AssemblyLoadContext，**不能当「新代码已加载」的证据**。）

🔴 **铁律：服务端代码改完、编译过了就立刻 `git commit`**（哪怕不 push）。`C:\x3-project` 是**多会话共用的同一个工作区**，不是你独占的 worktree —— 别的会话一 `git checkout` 切分支，你**未提交的 tracked 改动会被无声恢复成分支版本**，`git status` 干净、看不出任何异常。dll 字符串指纹法也能发现这种「源码被冲掉」。

> 🆕 **Center 例外（2026-09-30 实测）**：Center 热更读的是 `server/Resource/Hotfix/Debug/CenterServer.Hotfix.dll`，编译时会自动拷过去。流程只要两步：`dotnet build CenterServer.Hotfix/CenterServer.Hotfix.csproj -p:BuildProjectReferences=false`，再 `python "$T/x3_gm.py" --csid <csid> "!gm ReloadCenterServer"`。
> 不带 `-p:BuildProjectReferences=false` 的话，Center 本体的 bin 被锁（MSB3021/3027），Hotfix 那一步会被跳过、不产出新 dll。Center 的配置同样走 `server/Resource/.../ProtoGen`（Junction → client）。
> **热更不会装载新增的 Module 类**，新逻辑要挂在已有 Module 的 partial 上。

### 3.4 读服务端内存：唯一的硬判据

文件时间戳只是间接推断，**「内存里到底是哪份配置」只有脚本控制台能坐实**：

    python "$T" --sid $SID "!dump GameCommon.Cfg.CPack.I(208517)"
    python "$T" --sid $SID "!dump GameCommon.Cfg.CActvOnline.Instance.Configs[108501]"

- 非 `!gm` 开头的输入被当 **C# 代码**执行（Roslyn REPL），`!dump <expr>` 读内存。
- **必须写全限定名**（`GameCommon.Cfg.CXxx`）。
- ☠ **telnet 编译器解析不了 Hotfix 程序集里的类型** —— 那部分只能靠日志。

### 3.5 客户端侧验证：DebugUtils 桥

Unity Editor 里的功能验证走 `C:\x3-project\.claude\skills\DebugUtils\`（**Editor 调试的强制路径**，feval/9999 只留给真机或授权兜底）：

    cd C:/x3-project/client
    python ../.claude/skills/DebugUtils/scripts/client.py editors      # 端口唯一真源：默认 21891，被占则自动后移（开两个 Editor 实测 21891→21893）
    python ../.claude/skills/DebugUtils/scripts/client.py --port 21891 eval --code "Logic.G.PlayerID"
    python ../.claude/skills/DebugUtils/scripts/client.py describe --type <类型全名>   # 先查表达式能不能编译
    python ../.claude/skills/DebugUtils/scripts/client.py invoke --type UnityEngine.ScreenCapture --member CaptureScreenshot --kind call --args "C:/tmp/a.png"

☠ **Editor 侧的 `eval` 是受限表达式解析器，不是 C# 编译器** —— 连 `--code "1+1"` 都会 `System.FormatException: 无法识别字符 +`。它只够读字段/属性链；带运算、带语句的一律改走 `invoke` / `invoke-chain`。多开 Editor 时用 `--project <dataPath 里的一段>` 指定打哪个。

eval 的语法限制：**不能用泛型 / `typeof` / `new` / lambda**。常用读法：`Logic.G.PlayerID`、`Logic.G.ServerID`、`GetMeta("pay").TotalPayMoney`（**单位是分**）、`GetMeta("activity").GetActivityIdsByCfgID(cfgId)`、`GameCommon.Cfg.C{表名}.I(id)`、`GamePlayerPrefs.GetIntByRole`、`UI.UIHelper.OpenActivityPanel(<activityId>L, false)`。

⛔ **gold 环境对 telnet / server_reload 是硬禁的**（脚本层面拦死）。

**切环境/切号**：`Framework/…` 的 FastLoginEditor —— `AppInfos.SaveTrickConfig(env)`（`dev`/`beta`/`gold`），提示「下次登录将使用 [env] 环境（**重启 Play 模式后生效**）」；`Framework/Account/ClearAllCache` = `PlayerPrefs.DeleteAll()`。

### 3.6 开一整套节日活动

**别按行名搜** —— `ActvOnline` 备注名多是历史复用残留（例：夏日恋语的活动行名全叫「26情人节-xxx」）。**靠 `ActvGroup` 枚举**：

1. `ActvOnline__ActvGroup.tsv` 找节日组 id（col0=id, col2=节日名）。
2. `ActvOnline__ActvOnline.tsv` 过滤 `col38 == <组id>` = 该节日整套活动。**用 `csv.reader(delimiter='\t')` 解析，别 awk 按物理行 —— 有多行 cell。** 每行取 col0=AO id / col5=ActvType / col7=TimeController。
3. 逐个 `!gm @<uid> GMAddServerActivityByCfgId <AO> <分钟>`。

时长参数规则：

- 竞猜类（`TriggerType=5` 的 TC）**必须给显式 `durationMinutes`**（30 天 = 43200），给 `0` 反查会 `errCode=10`。
- 绝对/开服相对 TC（累充/签到/BP/开箱）给 `0` 反查周期即可。

两条容易误判的：

- **起服时会按配置自动建一批常驻活动**（清库后实测 Mongo `ServerActivity` 里有 29 行）⇒ 手动部署前先减掉这批。
- **BaseActvID 互斥**：共用同一个 BaseActvID 的宿主只能开一期。**破法 = `BaseActvID=0` 的子活动可以直接部署**（7/7 验证过）。子活动也可能随宿主自动开（例：拼图 101828 随大富翁 102802 开，单开会报 `already exist`）。

### 3.7 配置生效闭环（7 步，改一次配置就走一遍）

1. 改 `<gdconfig>/tsv/`
2. 导表（cwd = `Tools/table_exporter`，看三个成功标记）
3. 灌 4 份 ProtoGen + 只改 manifest 那几行（`x3_sync_bytes_to_local.py`）
> ⚠️ 2026-09-23 已修正：`x3_sync_bytes_to_local.py` **只覆盖 client + GameServer + MapServer，不含 CenterServer**（源码第 54-55 行），不算「一条命令喂四份」；一条命令版改用 `python "C:/ADHD_agent/KB/方法论/tools/x3_protogen_feed_check.py" --feed`（默认目标含 CenterServer bin，第 137 行遍历 Game/Map/Center），或 sync_bytes 后手补 Center；详见 skill `x3-local-server` references/source-conflicts.md #10
4. 手工解 bytes 验字节 / 或 md5 对账（`x3_protogen_feed_check.py`）
5. `!gm ReloadGameServer` → **去日志确认** `reload[N] success` 且无 `Reload error`
6. 服务端侧 `!dump` 读内存 + 客户端侧退出 Play 再进 → 两侧都验
7. 要推远端的话：push 后跑 `x3-config-export` skill 里的 `scripts/jolt_verify.py <分支名>` 触发 jolt 导表并验构建结果（⚠️ 这个 skill 装在各人自己的用户目录下，我这台的路径是 `C:\Users\linkang\.claude\skills\x3-config-export\`，**你换成你自己的**；纯本地测不用做这步）

---

## 4. 速查卡

下面 `$SID` / `$CSID` = 你自己的服号（§1.0）；bash 里先 `SID=<你的号>; CSID=<你的Center号>`，`T='C:/ADHD_agent/KB/方法论/tools/x3_gm.py'`。
> ⚠️ 2026-09-23 已修正：老仓 `C:\x3\gdconfig`（及 `gdcfg-*`）**09-22 起禁用，连查询都不行**；本文所有 `C:\x3\gdconfig` / `C:/x3/gdconfig` 路径一律换成真源 `C:\x3-project\gdconfig`（submodule 布局，`.git` 是 `gitdir:` 文件；改表在从 x3-project 根开的 sparse worktree 里做），读远端只认 `git -C C:\x3-project show origin/<b>:gdconfig/tsv/<表>.tsv`；裁定依据=用户 CLAUDE.md X3 默认运维规则 + memory reference_x3_gdconfig_repo（比本手册 09-18 晚）；详见 skill `x3-local-server` references/source-conflicts.md #1
> ⚠️ 2026-09-23 已修正：`grep -c` 数 Server Start Success 会误判（bat 清不清 logs 不一致，旧日志里的 Success 也算）。就绪判据改为：取启动前时刻 T0，要求**最后一条 Success 的时间戳 > T0**，再加进程在 + telnet banner 非 0 字节；裁定依据=官方 `C:\x3-project\.claude\skills\start-server\SKILL.md`「ready / stopped 判据」08-14 实证；详见 skill `x3-local-server` references/source-conflicts.md #8
> ⚠️ 2026-09-23 已修正：`x3_sync_bytes_to_local.py` **只覆盖 client + GameServer + MapServer，不含 CenterServer**（源码第 54-55 行），不算「一条命令喂四份」；一条命令版改用 `python "C:/ADHD_agent/KB/方法论/tools/x3_protogen_feed_check.py" --feed`（默认目标含 CenterServer bin，第 137 行遍历 Game/Map/Center），或 sync_bytes 后手补 Center；详见 skill `x3-local-server` references/source-conflicts.md #10

    # 起服（号从 local_conf.ini 读；手动 dotnet run 时 cwd 必须 C:\x3-project\server）
    cd C:/x3-project/server/Tools && start_local_server.bat skip-link

    # 停服
    python C:/x3-project/server/Tools/stop_gs.py --server_id $SID --grace 10

    # 看起没起来（注意日志名一定带日期后缀，用通配）
    grep -c 'Server Start Success' /c/x3-project/server/GameServer/bin/Debug/net8.0/logs/game-$SID.*.log

    # GM（服号靠 --sid/--csid，不给就报错退出；不确定端口时 --port 直接指定）
    python "$T" --sid $SID "!gm GMGetServerTime"
    python "$T" --sid $SID "!dump GameCommon.Cfg.CPack.I(208517)"

    # 配置：导 → 灌 → 验
    cd C:/x3/gdconfig && Tools/table_exporter/export_table.bat
    python "C:/ADHD_agent/KB/方法论/tools/x3_sync_bytes_to_local.py" --src C:/x3/gdconfig/temp_dev/ProtoGen
    python "C:/ADHD_agent/KB/方法论/tools/x3_protogen_feed_check.py" --export C:/x3/gdconfig
    python "$T" --sid $SID "!gm ReloadGameServer"

    # 环境体检（「改了没变化」先跑这个）
    python "C:/ADHD_agent/KB/方法论/tools/x3_env_doctor.py"

**端口**：公式 `23000 + nid` ⇒ Game `23000+SID` / Map `23001+SID` / Center `23000+CSID`（nid 上限 42535）· Unity DebugUtils 默认 21891、冲突自动后移（实测过 21893）——**端口一律以 `client.py editors` 输出为准，别硬记**

---

## 5. 「改了没变化」排查顺序

按这个顺序走，90% 的问题在前三步就定位了：

1. **`x3_env_doctor.py`** — 两仓血统对不对？三层配置 md5 一致吗？进程比配置新还是旧？
2. **`x3_protogen_feed_check.py --export <你的gdconfig> --trace`**（`--export` 必填） — 4 份 ProtoGen 谁没喂到？被哪条会话盖了？
3. **manifest 改了吗** — 没改 md5 = 服务端认为没变直接跳过。
4. **reload 日志** — `errCode=0` 不算数，要 `reload[N] success` 且无 `Reload error`。
5. **schema 变了吗** — 加过列/改过类型 ⇒ 热更救不了，必须重编 + 重启。
6. **`!dump`** — 直接读服务端内存里那份值，这是唯一硬判据。
7. **客户端退出 Play 再进** — Refresh 不重载 bytes。
8. **Hotfix dll 推了吗** — 编译目录 ≠ 运行目录，用字符串指纹法验。
9. **服号对吗** — 你连的 `23000+SID` 真是你起的那个服？（`local_conf.ini` 里可能躺着别人提交的号，见 §1.0 末段 / §1.2）
10. **代码被冲掉了吗** — 多会话共用工作区，未提交的改动会被别的会话切分支恢复掉。

---

## 相关

- memory：`reference_x3_local_server_launch_repair`（起服修复）· `workflow_x3_local_server_gm_telnet`（GM/telnet 全量踩坑）· `reference_x3_local_config_verify_chain`（验配置链）· `reference_x3_tsv_export_migration`（导表迁 TSV）· `reference_x3_kadmin_deploy`（测试服，非本地）
- skill：`DebugUtils`（客户端桥）· `x3-feature-test`（GM/配方参考）· `x3-config-export`（导表 + jolt 验证）· `test-env-prepare-x3`（测试服部署）
- 本文配套工具：`KB\方法论\tools\x3_gm.py`（GM telnet 客户端**通用版**，服号靠 `--sid`/`--csid` 参数，不写死任何人的服）
- 工具目录：`KB\方法论\tools\_工具索引.md`（用前先读条目）

---

## 维护约定（改这份文档的人必读）

本文的验收标准不是「读起来对」而是**「照抄能跑」**——读者会盲抄。所以每次增改命令行都要：

1. 参数名 / 是否 required / 位置参数还是 flag，**回脚本的 `add_argument` 核**，别凭印象（2026-09-18 首版就因此错了 4 条，详见 memory `feedback_handbook_commands_verify_argparse`）。
2. 命令里的目录要 `ls` 验存在，**尤其大小写**（`Hotfix/Debug` 不是 `hotfix/Debug`；本机不区分、别人机器区分）。
3. 端口 / 版本 / 区间 / md5 / mtime 这类数字，**没实测过就写「以 `<某命令>` 输出为准」**，别编看起来合理的值。
4. 改完派独立 `task-checker` 二扫，checker 报回的每条**仍要自己回源码复验**再改。



## 2026-11-02补充：先核实际Resource读取根

本轮3080实测：进程cwd为`C:/x3-project/server/Resource`，日志`Load Table Data: Assets/Res/Config/ProtoGen/...`，实际根是Resource/Assets而非三个独立bin/Assets。只喂常见四目录并改其MD5，GM仍errCode=0，但ReloadTable=0且dump仍旧值。先以进程cwd/加载日志和具体表字节确定实际根，再对该根行级叠加+对应MD5行，reload后dump新值才录业务。此次三张表五行：MechaSkin两皮、ActvScoreGroup两阶段、RankCfg2099；其余行保留，误喂的bin镜像恢复备份。不要把此案例扩大成所有环境都读Resource，也不要无差别全量覆盖。证据：`E:/X3SirenLegendAcceptance_20261102/resource_runtime_feed_receipt.json`。
