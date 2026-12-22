---
name: x3-local-server
description: >-
  X3 本地服唯一入口，管三件事：①起服/停服/修软链（服号怎么挑、端口、cwd、日志、etcd 租约）；
  ②把本地改的或某分支的配置灌进本地服并验证「改了有没有生效」（本地导表 → 四份 ProtoGen 全喂 → md5 对账 → reload 日志判据 → 10 步排查序）；
  ③本地 GM（telnet：加道具、调服务器时间、开/关/查活动实例、!dump 读内存、批量查活动开没开）。
  触发词：起本地服、本地服起不来、重启本地服、停本地服、修软链、make-links、junction、服号、挑服号、NodeID already used、
  本地灌配置、喂配置、更新本地服到某分支、拉了最新本地服没变化、改了配置没变化、0 tables reloaded、ProtoGen、ReloadGameServer、
  本地 GM、x3_gm、加道具、调服务器时间、跳天、本地开活动、查活动实例开没开、活动重复实例、Hotfix 推 dll。
  不管：beta/dev 远端环境、kadmin、Jenkins 出包（走 test-env-prepare-x3）；端到端功能测试编排（走 x3-feature-test，它调本 skill 起服灌配置）；
  查表内容（走 x3-repo-config-query）；改 tsv + push + jolt 导表（走 x3-config-export）；Unity Editor 侧操作（DebugUtils 桥 / UnityMCP）。
---

# X3 本地服：起服 · 灌配置 · 本地 GM

**骨架真源 = 上手手册**（命令细节、例子、为什么都在里面，本文不复制）：
`C:\ADHD_agent\KB\方法论\活动程序开发\X3本地服_本地配置_本地GM_上手手册.md`（下称「手册 §x」）。
踩坑全量明细（深水区，按节标题 grep）在 memory 目录 `C:\Users\linkang\.claude\projects\C--Users-linkang\memory\`：
`reference_x3_local_server_truth.md`（下称 GM）/ `reference_x3_local_server_truth.md`（verify_chain）/
`reference_x3_local_server_truth.md`（launch_repair）/ `reference_x3_local_server_truth.md`（cwd）/ `reference_x3_tsv_export_migration.md`（tsv_migration）。
**手册、memory、官方 start-server 之间有 17 处矛盾，已裁决在 `references/source-conflicts.md`，照裁决执行。**

工具目录简写 `T=C:/ADHD_agent/KB/方法论/tools`（用前扫一眼 memory `reference_x3_kb_tools_catalog.md` 该条目）。

## 适用 / 不适用
| 适用 | 不适用（转去哪） |
|---|---|
| 本机 `C:\x3-project\server` 起/停/重启 Center·Game·Map·KVK | beta/dev 服部署、改远端服时间、Jenkins → `test-env-prepare-x3` |
| 本地导表产物 / client 侧 git 版 bytes 灌进本地服并验生效 | 改 tsv 提交 + jolt 导表 → `x3-config-export` |
| telnet GM、`!dump` 读服务端内存 | 查表字段/行 → `x3-repo-config-query` |
| Hotfix dll 推到运行目录 | 一个功能从改动验到真弹出的全流程 → `x3-feature-test` |

## 开工三问（每次都做，别信记忆里的号）
1. **现在跑着的是哪套？** `Get-CimInstance Win32_Process -Filter "Name='GameServer.exe' or Name='MapServer.exe' or Name='CenterServer.exe' or Name='dotnet.exe'" | Select ProcessId,CommandLine` —— 服号/路径/cwd **只认进程命令行**（手册 §1.2）。`local_conf.ini` 里常躺着别人提交的号，别照它起。
2. **cwd 在哪？** 看日志落在 `server\<Srv>\bin\Debug\net8.0\logs\` 还是 `server\Resource\logs\`；它决定进程读哪份 ProtoGen、哪份 Hotfix（见 B0）。
3. **本机 Center 有没有别人在用？** Center 常被多套服共用，杀它会连坐别人（launch_repair「清一下服」节）。

---

## A. 起服 / 停服 / 修

**A1 定号（第一次或换号时）** —— 手册 §1.0
- 三个数：`sid`（Game，也是 Mongo 库 `gs_game_<sid>`）、Map 的 `nid = sid+1`、`csid`（连哪个 Center）。端口 `= 23000 + nid` ⇒ Game `23000+sid` / Map `23001+sid` / Center `23000+csid`；nid 上限 42535。
- ☠ 服号是**全公司共享 etcd 命名空间，一号一主**；和别人的号**隔开 ≥10**（sid 与 sid+1 成对）。
- 查已占号（只是黑名单快照，不是白名单）：`grep -o 'OnServiceUp, ServerID: [0-9]*' /c/x3-project/server/CenterServer/bin/Debug/net8.0/logs/center*.log | grep -o '[0-9]*$' | sort -n -u`；950-999 是 KVK 段、3010 是 TGS 新号落点，别占。定号前找服务器/QA 确认一句。
- 号写进 `server\Tools\local_conf.ini`（`sid` / `centerid` / `dkvk`）。☠ 该文件被 git 跟踪，**改完不许 commit**。

**A2 起服** —— 手册 §1.4 / 官方 `C:\x3-project\.claude\skills\start-server\SKILL.md`
- 首选官方：`server\Tools\start_local_center.bat skip-link`（只测跨服才起）→ `start_local_server.bat skip-link`（Game+Map）。官方还有 `server\Makefile` 的 `start_server / start_center / start_kvk / stop_gs / stop_center / stop_kvk / clean_gs / cgs` target —— **本机没装 make**，要用先 `make --version` 验。
- 从 Claude Code 调 bat **用 PowerShell 工具**（Bash 会把 `cmd /c` 的 `/c` 改写成路径）；bat 结尾有 `pause`、不带 `skip-link` 会弹 UAC ⇒ 非交互看着像卡死。卡在 make-links 的判据：`logs` 目录没被清。
- 手动版（bat 卡住或只想动一个进程时）：照抄**原进程命令行**重起，参数形如 `-sid <sid> -nid <nid> -csid <csid> -e local -ll debug -lf logs/game-<sid>.log`，`-WorkingDirectory` 设成原进程那个 cwd，必带 `-RedirectStandardError <err.log>`。完整 Start-Process 写法见手册 §1.4、GM「重启完整流程」节。
- 顺序：Center →（等就绪）→ Game →（~5-8s）→ Map；**清过库**则 Game 起来后先 `python Tools/wait_server_info.py <sid> 600` 再起 Map（手册 §1.7④）。
- 导表后 / schema 变 / 换了代码：先 `dotnet build GameServer.Hotfix/GameServer.Hotfix.csproj`、`MapServer.Hotfix/MapServer.Hotfix.csproj`（跨服再加 CenterServer.Hotfix）**再**起，裸 `--no-build` 起旧二进制会崩在 preload（手册 §1.7⑤）。编译前必须先停服（MSB3021/3026/3027 是文件锁不是代码错，判代码只认 `CS` 开头）。☠ cwd=bin 手动起服时，build 只把 Hotfix 部署到 `Resource\Hotfix\Debug`，**不更新** `bin\Hotfix\Debug` ⇒ 要把 `Resource\Hotfix\Debug\*.Hotfix.{dll,pdb,md5.json}` 拷进三个 bin 的 `Hotfix\Debug` 并核 md5（判据：日志 `LoadHotfixAssembly:` 的路径和 md5），不然就是新主程序配旧 Hotfix；☠ build 还会把 client 的 git 版 ProtoGen 拷进 bin，盖掉刚喂的表 ⇒ **先 build、再喂 ProtoGen**（11-18 共享主仓升级实撞，memory reference_x3_local_server_truth 第 53 行、第 311 行）。

**A3 验收（三层 + 一刀，缺一不可）** —— 手册 §1.6
1. 日志 `Server Start Success` 且**时间戳晚于本次启动时刻**（官方口径：bat 清不清 logs 不一致，别只数条数）；日志名一律通配 `game-<sid>.*.log`（log4net 追加日期，裸名不存在）。
2. 零 `ReflectionTypeLoadException|Could not load type`；无 `InvalidProtocolBufferException` / `Server Start Failed`。
3. 端口 LISTENING **且 banner 非 0 字节**；跨服时 Center 日志有 `OnServiceUp, ServerID: <sid>`。
4. `python "$T/x3_gm.py" --sid <sid> "!gm @<uid> GMGetServerTime"` 后，日志里出现 `TELNET MESSAGE` + 对应业务行。起服后 ~20s 内回 `ScriptEngine is not ready` 属正常。

**A4 停服**：`python C:/x3-project/server/Tools/stop_gs.py --server_id <sid> --grace 10`（Game+Map；Center 加 `--center`）。强杀后**等 45~90s** 再起，否则 `NodeID <sid> already used` → `InitDiscovery Failed`。按进程名清残留子进程，别只杀端口 PID（`dotnet run` 外壳 + 真 exe 是两个进程）。

**A5 修软链** —— 手册 §1.3 / launch_repair「★事故」节
- 症状：build 爆 ~295 个 `CS0246`（`IResponse/IEntity/...` 找不到）= make-links 被中途 kill，20 条软链全删了。
- 修（免管理员）：`pwsh "C:\ADHD_agent\KB\方法论\活动程序开发\tools\relink_server_junctions.ps1"`（幂等），再 `dotnet build` 验 0 错误。
- `server\Resource\Assets\Res\Config\ProtoGen` junction 悬空（指向已删 worktree）：`(Get-Item <路径> -Force).Target` + `Test-Path` 判；修法 `cmd /c rmdir` 删链接本身再 `mklink /J` 指回 `client\Assets\Res\Config\ProtoGen`（**禁 `rm -rf`**）。旁边的 `ProtoGen.broken-junction-*` / `ProtoGen.pre_*` 是诱饵，别拷错。

---

## B. 灌配置 + 验证「改了有没有生效」

**B0 地形（先看清）** —— 手册 §2.1、verify_chain「结案」「4 份 ProtoGen 到底是哪 4 份」
| # | 路径 | 形态 |
|---|---|---|
| 1 | `client\Assets\Res\Config\ProtoGen` | 真目录，git 跟踪（Unity 读；全机唯一共享写入点，谁后拷谁赢） |
| 2 | `server\Resource\Assets\Res\Config\ProtoGen` | junction → #1 |
| 3-5 | `server\{GameServer,MapServer,CenterServer}\bin\Debug\net8.0\Assets\Res\Config\ProtoGen` | **真目录**，git pull / 切分支都不动它 |

cwd=`server\Resource` 读 #2(=#1)；cwd=bin 读 #3-5。**别赌，四份全喂 + md5 对账。**

**B1 选源**（verify_chain「重要修正」节）
- 改动**已进目标分支**（多数情况）/ 刚 `git pull`：源 = client 侧 git 版 bytes，不用导表。
- 改动**只在本地 tsv**：本地导表。gdconfig 一律用 `C:\x3-project\gdconfig`（☠ 老仓 `C:\x3\gdconfig` 已禁用，手册仍写老仓，见 conflicts #1）。改 tsv 前 `git branch --show-current`。
  - `cd C:/x3-project/gdconfig/Tools/table_exporter && python ExportTable.py`（☠ cwd 必须是这里，否则静默 exit 0 什么都没导；☠ 它没有 `--help`，传了也会开跑全量，超时给 ≥120s）。
  - 成功 = 日志三签名齐（`protoc 编译成功` / `generate localization bytes success` / `MD5 values generated`）且无 ERROR/Traceback/Exception；产物在 `gdconfig\temp_dev\ProtoGen\`。☠ 判成败**禁用 `... | tail; echo $?`**（拿到的是 tail 的退出码）；输出重定向到文件，再 grep 三签名。
  - schema 变了还要 `python GenCSharp.py`（把产物拷进 client + 生成 CfgProtos）→ 重编服务端。跑完 `git -C C:/x3-project status --porcelain -- client | grep ProtoGen`，看有没有改脏共享 client 目录。
  - repeated 字段 packed 自检：手册 §2.3 那行 `count(b'*')`，0 = UNPACKED，别灌。

**B2 喂**（按量选一种）
- 全量对齐（切完分支 / pull 完）：`python "$T/x3_protogen_feed_check.py" --export <源> --feed`（不给 `--target` 时默认 = client + 三个 bin，自动跳过 junction，自动备份到 `%TEMP%\x3_protogen_bak\`）。源为 client 侧时 `--export C:/x3-project/client/Assets/Res/Config/ProtoGen`。或 `python "$T/x3_local_cfg_sync.py" --mirror [--dry-run] [--reload]`（client → 三个 bin）。
- 只验一两张表：**别用 `--feed`**（它喂全部不一致的表，会冲掉别人在途的 client 改动）。手动三件套：①各目标备份（含 `AllTableDataMd5.txt`）②cp 目标 `.bytes` ③`AllTableDataMd5.txt` **只替换那几行**（格式 `名.bytes : md5`，空格-冒号-空格，CRLF，i18n 行带 `i18n\` 前缀）。或 `python "$T/x3_sync_bytes_to_local.py" --src <gdconfig>/temp_dev/ProtoGen [--dry-run]`（☠ 只覆盖 client+Game+Map，**不含 Center**，要补 Center 另拷）。
- 远端分支挑表：`python "$T/x3_local_cfg_sync.py" --ref origin/<分支> --tables <表> ... [--reload]`（内建 LFS smudge + md5 自证）。
- 按**功能**整组喂：清单从代码里 `git grep -nE "C[A-Z]\w+\.I\(" -- <功能目录>` 反推，别按模块名猜（verify_chain「2026-09-21 补两条」④）。

**B3 对账**：`python "$T/x3_protogen_feed_check.py" --export <源>`（退出码 0 = 全一致；`--trace` 反查被哪条会话的 temp_dev 盖了）。环境总体检：`python "$T/x3_env_doctor.py" --gdconfig C:/x3-project/gdconfig`（☠ `--gdconfig` 默认值是老仓 `C:/x3/gdconfig`，必须显式传；另有 `--client`，默认 `C:/x3-project`）。

**B4 进内存**
- Game：`python "$T/x3_gm.py" --sid <sid> "!gm ReloadGameServer"`。**判据只认日志**：`ReloadAllLoadedCfgByFilenames:` 后面**点名了你的表** + `N tables reloaded`。☠ `0 tables reloaded` = bin 那几份漏喂（或 manifest 没改行），先查喂没喂，别查代码；N 很大也可能全是别人的表。新表 reload 能载进，不用重启。
- Map / Center：没有 reload GM（回 errCode=6），只能重启进程。
- schema 变（加列/改类型）：重编 + 重启，reload 救不了。
- 硬判据：`!dump GameCommon.Cfg.C<表>.Instance.Configs[<id>]`（全限定名；`!dump` 可能整个不回包，就退回日志 + 字节证据）。
- 客户端：退出 Play 再进；或 DebugUtils 桥 `ImportAsset` + `C<表>.Reload` 就地热更（verify_chain「推翻旧说法」节）。

**B5 「改了没变化」10 步排查序** = 手册 §5，按序走：env_doctor → feed_check `--trace` → manifest 改没改 → reload 日志 → schema → `!dump` → 客户端重进 Play → Hotfix dll 推没推 → 服号对不对 → 代码/bytes 被别的会话冲掉（喂完隔一阵再 md5 一次）。

---

## C. 本地 GM

- **客户端用 KB 通用版** `$T/x3_gm.py`：`--sid <sid>` / `--sid <sid> --map` / `--csid <csid>` / `--port N` / `--wait S`，或设环境变量 `X3_SID`、`X3_CSID`。☠ 选项必须写在命令**前面**（遇到第一个非 `--` 就停止解析，后面全当命令发出去）；它没有 `--help`，不给目标服会报错退出。一次连接可串多条命令（建议 3~5 条、`--wait 20`）。
  ☠ `~/x3_gm.py` 是另一份，端口写死作者的服（`--game/--map/--center` 固定端口），别给别的服号用。
- **作用域**（手册 §3.1；发错回 errCode 6 / 21）：server-scope `!gm <cmd>`；player-scope `!gm @<uid> <cmd>`；CenterService 级（`GMDeployAsArkByCfgId` / `GMAddCrossServerActivityByCfgId` / `GMRemoveCrossServerActivityByCfgId` / `GMForceRemoveGlobalActivity`）必须 `--csid` 直连 Center。
- **命令名/参数别猜**：`grep -o '"gm[a-z]*":"[^"]*"' <GameServer日志> | sort -u | grep -i <关键词>`（日志里有全量命令表 + 参数签名）。
- **回包不可信，回执只认日志**：发完 grep `TELNET MESSAGE`（送达）+ 业务行（执行）。只有连 `TELNET MESSAGE` 都没有才考虑重启该进程（会踢在线玩家，先问用户）。

| 要做 | 命令（`<uid>` 用被测号本人；清库后先让客户端登一次建号） |
|---|---|
| 查时间 | `!gm @<uid> GMGetServerTime` |
| 调时间 | `!gm @<uid> GMSetServerTimeOffset yyyy-MM-dd/HH:mm:ss`（持久化，重启保留）；`GMSetServerTime` / `GMSetServerTimeByDHM` 不持久。按游戏时钟（服务端日志方括号时间）算 |
| 升级 / 跳引导 | `!gm @<uid> GMAddLevel <n>`（新号 1 级，很多活动门槛 ≥5，先升级）/ `GMSkipAllGuide` |
| 加货币 / 道具 | `GMAddInnerCurrency`（不抬 TotalPayMoney）；`GMAddItem` 参数签名先按上面 grep 命令表确认（手册未收录） |
| 开活动前先查 | `!gm @<uid> GMPrintServerActivityByCfgId <cfg>`（报 `count=N` + 全部实例 ID；`1017012` = 没开、可开） |
| 开活动 | `!gm @<uid> GMAddServerActivityByCfgId <cfg> <分钟>`（TC=0 / 竞猜类必须给显式分钟；不查重）；模拟 iGame 部署走 `--csid` 的 `GMDeployAsArkByCfgId` |
| 下活动 | `!gm @<uid> GMRemoveServerActivityByCfgId <cfg>`，看回显：`server` / `forwarded to center` = 删干净；`player activities` = 只删了副本，再 `!gm GMForceRemoveServerActivity <实例ID>` 逐个删 |
| 整套节日 | 按 `ActvGroup` 找组 → `ActvOnline` 过滤该组（手册 §3.6）；`python "$T/x3_actv_deploy_plan.py" --keyword <节日> --groups <组号> --server <sid> --uid <uid>`（不带 `--deploy` 只出计划） |
| 跨服榜活动重开 | `python "$T/x3_reopen_cross_activity.py" --sid <sid> --csid <csid> --player <uid> --actv <cfg> --days N`（`--print-only` 只看；重开 = 进度清零，先问） |
| 批量查开没开 | `X3_SID=<sid> python "$T/x3_local_actv_status.py" --gm "$T/x3_gm.py" <cfg1> <cfg2> ...`（或 `--file`）。☠ 默认 `--gm` 指 `~/x3_gm.py`（作者端口）必须改；它依赖回包，控制台静默时全假阴性；只报第一个实例，排重复用 GMPrint |

报错码速查、BaseActvID 互斥破法、`errCode=10 ... OpenServerList` 撒谎：手册 §3.1/§3.6 + GM「CreateNewServerActivity returned null」节。
改服务端代码生效 = 手册 §3.3 Hotfix 四步 + dll 字符串指纹法；运行目录 = `<cwd>\Hotfix\Debug\`（cwd 决定，见 conflicts #5）；官方口径是改代码一律走启服脚本，别自己拼 `dotnet build`。

---

## ☠ 坑清单（一行一条 → 出处）
- 中途 kill make-links = 20 条软链全删 → 用 junction 修，别重跑提权版 —— launch_repair「★事故」
- 服号是全公司共享 etcd 命名空间，一号一主，挑号隔 ≥10 —— 手册 §1.0 / launch_repair「服号是全公司共享命名空间」
- `local_conf.ini` 是 git 跟踪的，里面常是别人的号：起服照进程命令行，改了别 commit —— 手册 §1.2 / GM「重启完整流程」
- 强杀后立刻重起 → `NodeID already used`，等 45~90s —— GM「强杀进程后立刻重启」
- cwd 决定读哪份 ProtoGen/Hotfix、日志落哪 —— cwd「修正（2026-09-03 实测）」/ GM「cwd 到底设哪」
- ProtoGen 共 4 份（+junction），bin 下是真目录，pull/切分支不跟 → 四份全喂 + md5 —— verify_chain「结案」
- `0 tables reloaded` = 漏喂 / manifest 没改，别查代码 —— verify_chain「4 份 ProtoGen 到底是哪 4 份」
- 只拷 bytes 不改 `AllTableDataMd5.txt` 那行 ⇒ reload 静默跳过；整份替换会冲别人 —— verify_chain「只拷 .bytes 不改」
- telnet `errCode=0` / 零回包都不代表结果，一律看日志 —— GM「2026-09-22 订正」
- 禁切 client 分支验配置（共享工作区有大量在途改动）；验远端配置用 client 侧 bytes 或 `x3_local_cfg_sync.py` —— verify_chain「别切客户端 git 分支」
- 禁 `| tail; echo $?` 判导表成败；`ExportTable.py` cwd 不对静默 exit 0 —— tsv_migration「必须 cd 到脚本目录跑」
- 导表后裸 `--no-build` 起 → preload 崩，端口照起、GM 只回显 —— 手册 §1.7⑤
- 时间只能前进：rewind 被拒（`ErrorCodePlayerDisallowRewindTime`），回退要 `GMClearServerTimeOffset`（下次重启生效）或清库 —— GM「设到 D30 的算法」
- 跳时间越过活动 end 不一定触发结算（很多挂在跨天 tick）—— GM 同节
- 重启 = GM 开的活动实例全没（配置不用重喂，重开即可）—— GM「本地服一重启」
- `drop_db.py` / 重启 Center 都清不掉旧活动实例，只能 GM 逐个删 —— GM「更正上面清库清不掉」
- 改了 `ActvOnline.GroupId`，存量实例不跟随（RealGroupID 固化在实例上）—— GM「分组改了，存量实例不跟随」
- 别人一次导表会静默冲掉你拷进 client 的 bytes；本地热更只是验证手段，不是落地 —— verify_chain「会被别人的一次导表静默冲掉」
- 服务端代码改完编过立刻 commit（多会话共用工作区，切分支会无声还原）—— 手册 §3.3 末

## 收工（回报必带）
1. 服号：`sid=<> / map nid=<> / csid=<>`（出自进程命令行）+ cwd。
2. 配置来源：`<仓>@<分支>@<短sha>`（gdconfig 或 client），喂了哪几份、feed_check 退出码。
3. reload 日志原文一行：`ReloadAllLoadedCfgByFilenames: ...` + `N tables reloaded`（或重启后 `Server Start Success` 的时间戳）。
4. GM 操作清单 + 各自的日志回执行；有没有动 `local_conf.ini` / 共享 client ProtoGen（动了就说怎么还原）。
5. 新坑 → 追加进上面对应 memory 的对应节；命令性结论同步回手册（手册维护约定：参数回 argparse 核）。

## 关联
- 手册：`C:\ADHD_agent\KB\方法论\活动程序开发\X3本地服_本地配置_本地GM_上手手册.md`
- 官方起服：`C:\x3-project\.claude\skills\start-server\SKILL.md`；日志命名：`C:\x3-project\server\CLAUDE.md`「本地运行日志目录」
- 客户端桥：`C:\x3-project\.claude\skills\DebugUtils\`；直连 Unity：memory `reference_x3_unity_bridge_direct.md`
- 边界 skill：`x3-feature-test` / `test-env-prepare-x3` / `x3-config-export` / `x3-repo-config-query`
- 矛盾裁决：`references/source-conflicts.md`
