# 真源之间的矛盾与裁决（2026-09-23 建 skill 时逐条核）

读法：「A 说 / B 说 / 以谁为准 / 依据」。依据是源码或 argparse 的，优先级最高；其次是日期更晚的实测；手册与 memory 冲突而没有新证据时，以手册为准（手册是定案版）。
简写：手册 = `C:\ADHD_agent\KB\方法论\活动程序开发\X3本地服_本地配置_本地GM_上手手册.md`；官方 = `C:\x3-project\.claude\skills\start-server\SKILL.md`；memory 文件名同 SKILL.md。

| # | 矛盾 | 以谁为准 | 依据 |
|---|---|---|---|
| 1 | **gdconfig 路径**：手册 §0.2/§2.2~2.4/§4 全用老仓 `C:\x3\gdconfig`；用户 CLAUDE.md + memory `reference_x3_gdconfig_truth` 规定 09-22 起老仓禁用（查询也不行），真源是 `C:\x3-project\gdconfig\tsv` | **CLAUDE.md**：本地导表/对账一律 `C:\x3-project\gdconfig`（submodule 布局，`.git` 是 `gitdir:` 文件）。手册待改 | 用户铁律，比手册（09-18）晚 |
| 2 | **cwd**：`reference_x3_local_server_truth` 说必须 `server\Resource`；手册 §1.1 说「cwd 一律 `C:\x3-project\server`」；本机进程实测 cwd = `<Srv>\bin\Debug\net8.0` | **看进程实况**：`dotnet run --project X`（WorkingDirectory=server）经 csproj `RunWorkingDirectory` 实际落 `server\Resource`；直接跑 exe 则是你给的目录。重启照原进程的 cwd | GM「cwd 到底设哪」节；同文件「修正 2026-09-03」 |
| 3 | **服务端读哪份 ProtoGen**：verify_chain 09-08 节说 bin 那份「不是真源」、喂 client 就够；09-09 节说 bin 是实体目录必须喂 | **四份全喂 + md5 对账**（手册 §2.1、verify_chain 09-18「结案」、09-22「4 份」） | 两种说法各对一种 cwd；09-22 实测 `0 tables reloaded` 坐实 bin 要喂 |
| 4 | **`ReloadGameServer` 重不重载配置表**：launch_repair 09-09 事故复盘说「不重载配置表，只能重启」 | **能重载**（按 `AllTableDataMd5.txt` md5 变化挑表；新表也能载进）。schema 变才必须重启 | verify_chain 09-10「好消息」、09-21「只拷 .bytes 不改 md5」、手册 §2.6 |
| 5 | **Hotfix dll 运行目录**：手册 §3.3 = `GameServer\bin\Debug\net8.0\Hotfix\Debug\`；launch_repair 09-01 = `server\Resource\Hotfix\Debug\`（且称 bin 那个无效）；官方 = `Resource/Hotfix/Debug/` | **`<进程cwd>\Hotfix\Debug\`**，两个目录本机都存在；推之前先判 cwd，再用 dll 字符串指纹法验 | 源码 `ServerCommon/GameService.Reload.cs:35` `Path.Combine(Directory.GetCurrentDirectory(), "Hotfix", "Debug")` |
| 6 | **怎么起 / 怎么编**：官方要求编服务端一律走 `make start_*` / bat，禁止自己拼 `dotnet build`；手册 §1.4 与多条 memory 给的是手动 `dotnet build *.Hotfix.csproj` + `Start-Process` | **默认走官方 bat**（`start_local_*.bat skip-link`）；只有 bat 在无头环境卡住（UAC/pause）或只动单进程时才走手动，且只照抄脚本等价步骤。`make` 本机未装 | 官方 skill「编服务端一律走启服脚本」；手册 §1.4 自己也标「首选官方 bat」 |
| 7 | **停服后多久能起**：官方 Step 1 `Stop-Process -Force` 后 sleep 3s 就进 build/起；我们实测强杀后立刻起会 `NodeID already used` | **优先 `stop_gs.py` 优雅停**；强杀了就等 45~90s 再起 | GM「强杀进程后立刻重启」09-10 实测；官方那 3s 只为释放 dll 锁，没覆盖 etcd 租约 |
| 8 | **起服就绪判据**：手册 §1.6 / §4 用 `grep -c 'Server Start Success'`；官方说直接 grep 必然误判（bat 清不清 logs 不一致） | **官方**：取启动前时刻 T0，要求最后一条 Success 时间戳 > T0，再加进程在 + banner 非 0 | 官方「ready / stopped 判据」08-14 实证 |
| 9 | **Center 日志名**：手册 §1.5 = Windows bat 起的叫 `center.<日期>.log`，手动命令叫 `center-<csid>.*`；`server\CLAUDE.md` = Linux 下叫 `server.*` | 本机 Windows 按手册；grep 一律通配 `center*.log`，找不到再试 `server*.log` | 两者平台不同，不算冲突，但照抄会零命中 |
| 10 | **「一条命令喂四份」**：手册 §2.4 推荐 `x3_sync_bytes_to_local.py` 当一条命令版，同时 §2.4 表格要求四个消费方都喂 | **`x3_protogen_feed_check.py --feed`**（默认目标含 CenterServer bin）；`x3_sync_bytes_to_local.py` 只覆盖 client+Game+Map，要补 Center | 源码：sync_bytes 第 54-55 行只有 GameServer/MapServer；feed_check 第 137 行遍历 Game/Map/Center |
| 11 | **`clean_gs.py` 参数**：手册 §1.8 写 `python Tools/clean_gs.py --env local --sid $SID` | **argparse**：`--server_id`（required）+ `--env`（required）。手册这条照抄会报错，待改 | `server/Tools/clean_gs.py:316-318` |
| 12 | **客户端配置热更**：手册 §2.6/§3.7 说 Refresh 不重载，必须退出 Play 再进 | 两条都对：手点必须退 Play；用 DebugUtils 桥 `AssetDatabase.ImportAsset` + `GameCommon.Cfg.C<表>.Reload` 可不退（已打开的界面要关掉重开） | verify_chain「推翻旧说法」09-21 实证 |
| 13 | **telnet 零回包怎么办**：GM 09-21 节 / verify_chain 09-22 早段说控制台哑了就重启 | **09-22 订正**：零回包时 `!gm` 照样执行，判据看日志 `TELNET MESSAGE` + 业务行；只有连 `TELNET MESSAGE` 都没有才重启（先问用户） | GM「2026-09-22 订正」 |
| 14 | **一次连接能不能发多条**：GM 早期与 `x3_local_actv_status.py` 头注说「一次只能一条」 | **能**：一次连接 3~5 条、`--wait 20` 实测 12/12 正常 | GM「修正一次只发一条命令」09-22 |
| 15 | **用哪个 GM 客户端**：memory 大量示例用 `~/x3_gm.py`；手册用 KB `tools\x3_gm.py` | **KB 通用版**。`~/x3_gm.py` 端口写死作者的服（`PORTS` 固定 26080/26081/23065，只认 `--port/--wait/--game/--map/--center`），两文件内容不同 | `diff` 两文件不同；源码对照  → **2026-09-23 已修**：`x3_local_actv_status.py` 默认改用 KB 版 `x3_gm.py`，不给 `--sid/--port` 或 `X3_SID` 直接 exit2 |
| 16 | **Center 号 / sid 是多少**：memory 各段写过 61 / 71 / 65 / 3001 / 3080 | 都不抄，**只认跑着的进程命令行**（或 Center 日志行首 `[<csid>-<csid>-1]`） | 手册 §1.2 |
| 17 | **本地能不能跑 `ExportTable.py`、它碰不碰 client**：tsv_migration 顶部说「本地别跑（orphan gate abort）」；同文件 09-22 节说在 worktree 跑会往主工作区 client 灌产物；`reference_x3_gdconfig_truth` 说 ExportTable 完全不碰 client、GenCSharp 才拷 | **能跑**（源码第 31 行注释：旧的 verify_xlsx_tsv 已移除）。碰不碰 client 未定，**跑完必 `git -C C:/x3-project status --porcelain -- client` 核一次** | `C:\x3-project\gdconfig\Tools\table_exporter\ExportTable.py:31`；后半条两份 memory 都是实测、互相矛盾，未裁决 |

## 手册待修（不在本 skill 范围，给维护人）
- #1 全文老仓路径 → `C:\x3-project\gdconfig`
- #10 §2.4「一条命令版」补一句「不含 CenterServer」或改推 feed_check
- #11 §1.8 `clean_gs.py --sid` → `--server_id`
- #8 §1.6/§4 就绪判据改成时间戳版
