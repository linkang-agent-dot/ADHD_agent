# 部署闭环:部署前分析 → 部署前通知 → 部署 → 部署后监控 → 结果通知

> 何时读:跑 `analyze` / `auto` / 看到通知、监控结论或切导量暂停拿不准 / 改 `analyze.py`、`notice.py`、`observe.py`、`record.py`、`auto.py` 时。
> 门禁真相源是工具输出(`state` 的「改动分析 / 线上版本 / 部署后监控 / 钉钉通知」块),本文只讲依据与判据。
> 改这些模块后必跑 `python scripts/test_closed_loop.py`、`python scripts/test_auto.py` 和 `python scripts/test_gate.py`。
>
> **兼容**:闭环功能(分析门禁、通知、监控、Sheets、auto)只对 `round start` 时打了 `closed_loop` 标记的轮次生效;
> 升级前就开着的轮次沿用原行为,不在一轮中途改变(2026-10-29 gold 轮次 20261029-1447 进行中升级时定)。单张 run 不受此限。

## 流程与落点

```text
build freeze(冻结,确认 C_new)
  → analyze            C_prev..C_new 逐 MR 判需停服 / 可热更;gold master 发单门禁要求分析的就是 C_new
  → run(dry-run)        打印时刻表 + payload + 部署前通知草稿,交人确认
  → run --apply         提交成功即发「停服部署即将开始」(首批停服在 --stop-in 分钟后,通知仍在停服前)
       盯盘 / 逐批验活 / 收尾验活(原有)
       中止(_halt)     → 发「部署中止,需人工处理」
  → 部署完成(单张 run 收尾 / 六步 done)  observe.finish:
       ① 先取冻结确认的 commit(恢复构建会清掉冻结记录)→ ② 恢复构建自动触发
       → ③ 记 state.deployed(六步 done 才标 full,作为下次 analyze 的默认 base)
       → ④ 发「部署完成,已放服」→ ⑤ 第 5/15/30 分钟监控 → ⑥ 发「部署后监控」结论
```

`run --apply` 是人确认的唯一卡点(铁律 2),同时授权本次部署的全部通知:预览后直接发,不再另问(同 x3-svr-hotfix 铁律 1)。
通知失败不影响部署,`state` 显示待补,`notice --env <env> --resend --apply` 补发。

## 部署前分析(analyze.py)

**为什么能机器判**:`client/Assets/Res/Config/Proto/<表>.proto` 是每张配置表的列定义,明文入 git(bytes 才走 LFS)。
它变了就是增删列 / 改类型 = 热更不支持(hotfix 铁律 4),配套的 `CSShared/Common/Cfg/CfgProtos/<表>.cs` 也是主工程。
2026-10-28 `9be691b` 给 ShipSkin 加 `UnlockTime` 列即两者同改。hotfix 至今要人去 gdconfig 确认的这一项,部署前分析能直接点名到表。

**判定单元** = master 的 first-parent 节点(MR 合并 / 直接提交 / 导表机器人推送),与 GitLab 上看到的粒度一致;
单元内取所有改动路径,按下表取最高级:

| 判定 | 路径 | 说明 |
|---|---|---|
| 需停服 | `Config/Proto/*.proto`、`CSShared/Common/Cfg/CfgProtos/` | 表结构变更,原因里点名表 |
| 需停服 | `server/{GameServer,MapServer,CenterServer,ServerCommon,Libs}/`、`client/Assets/Scripts/CSShared/` | 主工程(同 hotfix `MAINLINE_DIRS`) |
| 需停服 | `server/{docker,AllBuild,LocalPackages}/` | 镜像构建 / 运行时 |
| 需人工判定 | `client/Assets/TFWConfig/Protobuf/` | 协议:生成代码在 CSSharedHotfix(热更可带),但新旧客户端能否互通、要不要 `--force-update` 只有人能判 |
| 需停服 | `server/Resource/` | env 配置 / log4net / 寻路网格 / 兼容数据,只在启动时加载。热更 reload 的 `CopyFiles` 只拷 reload 目录的 `Assets`、`Hotfix`(`server/ServerCommon/GameService.Reload.cs`),`ReloadTable` 只重载 `AllTableDataMd5` 有差异的配置表。例:hero-ai-chat 改 gold BI 地址(`env.gold.json`)只能随部署生效 |
| 需人工判定 | 其余 `server/` 子目录(如 `server/scripts`) | 进不进运行时未核实 |
| 可热更 | `Config/ProtoGen/*.bytes`、Hotfix 目录 | 同 hotfix `CONFIG_PREFIX` / `HOTFIX_DIRS` |
| 导表伴随 | `VersionControl.cs`、`AllTableDataMd5.txt` | 每次导表 merge 的固定伴随改动,不算主工程 |
| 不进服务端 | `*.md`、`server/` 根目录文件、`server/Tests*`、`server/Tools/`、其余 client / gdconfig | — |

`.meta` 跟随本体。导表机器人(`c6robot`)的单元如果是「需停服」(导表重生成了 proto,如 ConstCfg 新增 key)照列,是「可热更」则不进通知(它是所属 MR 的导出产物)。

**分支同步合并**(`Merge branch 'qa' into dev`、`Merge remote-tracking branch 'origin/dev' into dev`、`X3NEW-20: merge qa into dev`、
`Merge branch 'master' into qa` 等,`analyze.SYNC_RE`):本身说明不了改了什么,但带进来的改动是真的。
- **判定照算**:同步合并本身(相对第一父的 diff,含合并里直接解决的冲突)参与结论与停服原因,不会因展开而漏判。
- **列表展开**:「更新内容」与计数不列合并本身,沿第二父的 first-parent 链取主线还没有的提交,同一提交只列一次。广度优先:先收外层链,嵌套同步合并(最多 3 层)排队最后展开;每个同步合并最多 300 条,超了在 analyze 输出与通知里显式标出没展开的条数(review 发现深度优先时嵌套先吃掉 100 条预算,gold 范围静默丢了一条需停服回退 MR)。
- 2026-10-29 用当天 gold 部署范围 `334acc9..24886da` 实测:结论与停服原因不变;清单里 4 条「merge qa into dev / origin/qa:…」换成它们带进来的 MR
  (如 `fix-ac-errors`、`codex/meal-order-help-20261025-qa`);需停服 25→34 项、可热更 59→159 项(通知按可列口径:可热更 89 项,不含导表机器人产物与已上线项),原先藏在同步合并里的 MR 露出来了。
  227 个 first-parent 单元(17 个同步合并)展开后 516 条;最大的同步合并 `d01ad75bf` 去重后带进 144 条(含重复 178 条),展开约 65 秒。
  回退酒馆地板就绪等待的三个 MR(qa / master / dev)自身只改客户端,判「不进服务端」;旧版深度优先时被丢的是包含它的 `origin/master` 同步合并带进来的其他需停服改动(32→34 即这部分)。
  同一功能分别合进 master 和 dev 的两个 MR 在 analyze 输出里各列一条(是两个不同提交);通知 / Sheets 的「更新内容」按清洗后的标题去重只列一次(见下)。
  qa 分支 2026-11-03 已下线;部署范围跨过那天时仍会有合进 qa 的老 MR 和 qa 同步合并,识别与清洗规则里的 qa 为此保留。

**更新内容(给群里的 QA / 运营 / 策划看,`analyze.digest`)**:2026-11-05 gold 复盘(轮次 20261105-1414)前,通知条目是
「分支名:MR 里最新一条提交」截到 60 字,常是「合并 dev 与 dev_festival_11 后重新导表」这类收尾提交,同一改动 master / dev / qa 各列一条,
没列出的指向操作人本机的 analyze 输出。现在:

- 标题取 GitLab 合并提交 body 第一行(MR 标题),取不到退回第二父的提交标题。
- 清洗:去单号(`X3NEW-\d+` / `X3-\d+` / `AI-\d+`)、分支名前缀、`-robot-N`、`(master)` / `,dev)` / `合入 dev`、`!N`、`fix(...)` 这类前缀、行尾日期括注。
- 不列:「重新导表 / merge … into / 修冲突」这类收尾同步提交、只剩分支名的单元(导表机器人推送、MR 标题就是分支名);判定照算。
- 按清洗后的标题去重,按关键词规则聚类(`analyze.CATEGORIES`:服务端稳定性 / 海螺通讯 / 退款回收 / 新功能 / 活动 / 实验与数据 / 战斗 / 地图 / 公会 / 引导 / 体验,兜不住的进「其他」)。
- 同日实测:展开后 590 个单元 → 81 条;原通知列 35 条、98 条只写「…未列出的见 analyze 输出」。
- `state.analysis.items` 存全量条目(不截断),通知每类列前 4 条(单条在标点处断开加「…」),Sheets「更新内容」列存完整聚类清单。

**base 怎么取**:

- 默认取 `state.<env>.deployed.commit`,**只认六步 done 写的(full)**。单服 / 单张部署之后多数服还是旧版本,拿它当 base 会把改动漏掉。
- 首次或没有 full 记录:自动跑 `x3-svr-hotfix` 的 `hotfix_cli.py c-prev --env <env>` 取 `MAIN_BASE`(当前部署 commit)作 base(`analyze.cprev_main_base`;c-prev 有 CHECK 时 exit 2 但照样打印 MAIN_BASE;有 `MAIN_BASE_OLDEST` 时提示)。取不到才 exit 1 要人手工 `--base`。2026-11-05 gold 首次 auto 就卡在这里。
  base 必须是部署 commit 而不是 C_prev:主工程 / 表结构只随部署更换,拿 C_prev 当 base 会漏掉已热更时期攒下的主工程改动。
- `--live <C_prev>`:已热更上线的可热更单元标「已热更上线」,不进通知的新增内容(需停服单元不受影响:热更带不上它们)。
- x3-project 是浅克隆:base 不在本地历史时 exit 1,按提示 `git fetch --deepen=500 origin master`。

**结论用法**:整体「需停服」→ 照常部署;只有「可热更」(或加「需人工判定」)→ 输出建议改走 x3-svr-hotfix。
停服对玩家有代价,但要不要仍部署(如顺带重启)由人定,工具不拦。gold master 发单门禁只要求「分析过冻结的那次构建」。

2026-10-29 真实 master 冒烟(`182f337..9f449f1`,165 个单元):需停服 17 / 需人工判定 2 / 可热更 43 / 其余 103,表结构变更 14 张。
冒烟前 `server/CLAUDE.md`、`server/Makefile` 曾被判「需人工判定」,已改为不进服务端。

## 通知(notice.py)

通道复用 `qa/x3-dlc-update/scripts/notify-dlc.js` + `config.json` 的正式发布群,与 x3-svr-hotfix 发布通知同群。
正式群机器人关键词是 `entrance`,正文固定带「本次未操作客户端 entrance。」(不带的话脚本会在标题后补「(entrance已生效)」误导读者)。
`notify-dlc.js` 的闸门要求「同内容先预览才能 --send」,`send` 先预览后发,所以内容就是终端里打印的那份。

| 时点 | 标题 | 内容 |
|---|---|---|
| `auto` 开始(六步) | 服务器停服部署开始 | ━━ 部署概要 ━━(首张单停服时刻与每批时长、跨服 / 中心服 / 游戏服数与验证服 → 全量 → 导量服、版本 base→head 与构建号、操作人)、━━ 为什么要停服 ━━、更新内容(按功能聚类每类 4 条 + Sheets 登记行链接) |
| `run --apply` 提交成功 | 服务器停服部署即将开始 | 同上,概要换成首批停服 / 末批放服时刻、服数 / service 数 / 批数、维护单 |
| `_halt`(盯盘中止) | 服务器部署中止,需人工处理 | 维护单、原因、处置(页面继续 / 重试,中断不回滚) |
| 部署完成 | 服务器停服部署完成,已放服 | 维护单、范围、验活结论、线上版本、监控计划 |
| 监控结束 | 部署后监控通过 / 发现异常 / 查询失败 | 检查点结论;异常列前 5 项 |

- 部署前通知只写群里的人看得到、看得懂的(2026-11-05 复盘):
  停服原因写结论(「新增 / 调整配置表结构 22 张(黑五特惠/海妖挖孔、金海时代 等)」「服务端主程序改动」「协议有调整,本次不强更」),
  不出现 analyze 给操作人的待办(「确认新旧客户端兼容」)和英文表名清单;代表功能取改表最多的 MR 标题,MR 标题只是分支名时借同一功能分支另一个 MR 的
  (分支比较前去目录前缀、分隔符和尾部编号:`dev_festival` / `dev_festival_11` 算同一个)。
  借不到标题的条目不列,但不无声消失:通知尾部写「另有 N 项改动没有功能标题,未列入」(其中有需停服的才追加「(其中 M 项需停服)」),Sheets 列出分支名;
  同一分支(归一后)合进 master / dev 的多个单元只算一项(2026-11-11 review)。
  「强更」指维护单的「所有批次最后统一放服」,工具不知道新旧客户端是否兼容,所以只写强不强更。
  完整清单指向 Sheets 登记行(所以先登记、后发通知),每类条数没超也给;登记没写成时写页签 + 批次号,补写后是同一行。群关键词句放全文末尾。
- 各阶段推送统一格式(`notice.message`):标题 +「━━ 节标题 ━━ / · 行(更新内容条目按类内 1.2.3. 编号)」,处置类按「发生了什么 / 影响 / 谁来处理」;`notify-dlc.js` 插内容标签(默认「更新内容：」;deploy 经 `--content-label` 传「━━ 更新内容 ━━」)那段:开始 / 完成 / 监控结论放本次 Sheets 登记行链接,过程中的切导量 / 暂停 / 卡住 / 中止(以及没有登记行的)只写「更新清单见部署开始通知」,
  这时标签换成「━━ 备注 ━━」(`notice.NOTE_LABEL`;`message()` 连标签一起返回,`send(env, kind, *message(...), mid=…)`),不让「更新内容」节标题下面只有一句指针。
  不传空标签:`notify-dlc.js` 把空串当裸 flag 回落到默认「更新内容：」,而它是 hotfix / DLC 共用通道,不为此改;群关键词句放全文末尾。
  「谁来处理」写给群里的人看的判据(什么问题、大概怎么处理),**不写命令行**(2026-11-05 用户);命令只打在操作人终端。
  暂停原因由 `auto.Pause(原因, todo)` 带出,中止按原因关键词(`notice.HALT_GUIDE`:起服失败 / 盯盘时限 / 被中断 / service 列表 / 验活,按顺序取第一个命中)给影响与处置;
  「取不到 service 列表」的原因里也有「验活」二字,所以排在前面;`test_auto` 核对每个 `_halt` 原因命中的是对应条目,且 `_halt` 原因必须是字面串(f-string / 变量会让核对漏检)。
  `test_auto` 末尾核对全部模拟群消息不含 `--env` / `deploy_cli` 等命令片段。监控异常的报错样例只取首行(原样截 100 字会把 `**StackTrace**` 和半行堆栈带进群);完成通知按跨服 / 中心服 / 游戏服分开计数,与开始通知对得上。
- 开关:`--notify auto`(默认,只 gold 发)/ `on` / `off`。`run --apply` 把选择记进 `state.<env>.notice_pref`,
  收尾、中止、`round verify-phase` 让本轮收尾时沿用。
- 六步轮次每张单都发部署前通知(每张都是独立的停服窗口,停服时刻不同);部署完成与监控结论只在六步 done 时发一次。
- `recover` 不发「即将停服」(拉起的服本来就是下线的),完成 / 中止照发。
- 单测:模块级把 `notice._node` 换成抛错桩,用例各自替换成假 node。**任何测试路径都不能落到真实 node**:
  `send` 先预览后发恰好能过 `notify-dlc.js` 的闸门,漏 mock 就会真的发进正式群。

## 部署后监控(observe.py)

`Server Start Success` 只证明进程起来了。放服后第 5/15/30 分钟(`--observe`,`0` 关闭)各看一次:

| 检查 | 判据 | 依据 |
|---|---|---|
| error 新增 | 停服前 30 分钟基线没有的签名,且 ≥5 条或 ≥2 个 service | 单条偶发不报;线上常驻报错靠基线排除 |
| error 激增 | 基线已有,观察速率 ≥3 倍且 ≥5 条 | 同 hotfix observe-gate |
| 截断 | 拆窗口到 30s 仍触顶 1000 条 | 报错量无法统计,按异常报(hotfix 隐患 #40) |
| 放服后无人登录 | 该服自己停服前 1 小时**去重玩家数**折算到该检查点应 ≥5 个,放服后 0 个;第 15 分钟起查 | 起了但玩家进不来(网关 / 注册问题),起服锚点看不出 |

- 只判 error 级,warn 只打印「新增 warn N 类」不判定:部署是整进程重启,warn 级启动噪声未标定,判了会刷屏。
- 签名归一化:玩家标识 `ID[n]-Name[..]-UID[n]` → `<PLAYER>`,GUID 去掉,数字 → `N`(同 hotfix 收尾核查 ②)。
- 按 service 类型分 module 查(`KvkMapService` 的 Loki module 是 `MapService`,同 hotfix `SVC_LOKI_MODULE`),
  不能只按 serverid:Center / KVK 的服号与 Play 会撞。
- 范围:单张 run = 本单 service;六步 done = 六张单的全部 service,基线锚在最早一张单的首批停服。
- CHECK 后继续跑完剩下的检查点(2026-11-05 gold 第 5 分钟报 CHECK 就退出,15 / 30 分钟没跑,分不清启动期噪声还是持续报错):首次命中先发一条「第 N 分钟检查发现(继续观察到第 30 分钟…)」,跑完再发结论(列各命中检查点)。
- **只报不拦**:部署已完成,没有下一步可拦。CHECK 时把命中项交给人判断(与本次改动相关 → 热更修复或再发版;既有问题 → 记录)。
- Loki 查不了 → `UNKNOWN`,不报 PASS。
- 会话断了 / 关了监控要补跑:`observe --env <env>`(范围取 `state.deployed`,已过的检查点立即判读;`--apply` 才把结论发群)。

## 六步自动推进(auto.py)

启动一次(dry-run 选项表 + 六步计划 + 计划核对;`--apply` 时终端读秒 30 秒可改,非终端直接用参数 / 默认),
之后无异常自行推进;每一步可重入,暂停后重跑同一条命令从断点续,选择存在轮次记录 `auto.choices` 里沿用。

| 步骤 | 自动判据 | 暂停条件 |
|---|---|---|
| 冻结构建 | 未冻结才做;等不等导表用启动选择(不读 stdin) | freeze 非 0 退出 |
| 改动分析 | 门禁要求时才跑(base 用启动选择) | 结论不是「需停服」且启动时没选继续 |
| kvkmap-1/2、center、canary | 同手动 `run`(逐批验活、收尾验活) | 门禁拒绝、起服失败(`_halt`) |
| 验证服放行 | 放服满 5 分钟;canary 单 service 的 error 与停服前 30 分钟基线对比(`observe.diagnose` 同口径)无新增 / 激增 | 有命中 / 截断 / Loki 查不了 |
| full | 同上 | 同上 |
| 切导量 | 见下节;改完回读 | 导量现状与计划不符、接口失败、回读不一致 |
| 沉降 | 切后 30 分钟 | — |
| flow → 恢复导量 | flow 验活通过即改回原权重(在 30 分钟监控之前) | 恢复失败**不暂停**:部署照常收尾,大声告警 + 钉钉请人改回 |

- 开始时发一条总的「服务器停服部署开始」(部署概要、停服原因、按功能聚类的更新内容 + Sheets 链接),各阶段不再逐张发;另发「已切导量」「导量已恢复」。
- 暂停:钉钉「停服部署自动推进已暂停」写明停在哪、原因;阶段内 `_halt` 已发「部署中止」时不重复发。Sheets 写回「执行中 + 暂停原因」。
- auto 只接管自己开的轮次:有手动开的 / 升级前的进行中轮次时拒绝,按原方式推进完或 `round abort` 后再用。

### 启动前自检与失联兜底(参照 DLC 自动验证的环境自检与「失败时触发」)

一轮 1.5~3 小时,中途才发现凭据 / 通道问题会把轮次卡在半路。2026-10-29 真实 gold 自检:6 项通过,Sheets 因本机缺 `credentials.json` 不通过 ——
这正是要在启动前暴露的那类问题。

| 检查 | 不通过时 |
|---|---|
| iGame token:JWT `exp` 撑过 4 小时 + 实调 `/maintain/current` 非 401 | 拒绝启动(gold token 当天剩约 49 天,但服务端会话仍可能提前失效,所以要实调) |
| Loki 查一条 | 拒绝 |
| kadmin token(master:冻结 / 恢复构建) | 拒绝(`build_gate.token_problem`,剩不到 12 小时也算) |
| jolt(未冻结时冻结前要查导表) | 拒绝;有导表在跑不算失败 |
| x3-project 工程(需要改动分析时) | 拒绝 |
| 钉钉通道(node + notify-dlc.js)/ Sheets(只读探测) | 拒绝,或把对应开关设 off(Sheets 设 off 后改由 agent 浏览器写表,见「没有凭据:浏览器写表」) |

续跑时同样自检(不查冻结 / 分析相关项)。`--force --force-reason` 可越过并留痕。

兜底分三层:

- **进程内**:`_drive` 捕获未预期异常 → 发「停服部署自动推进异常退出」、Sheets 写暂停、心跳 `crashed`,再把异常抛出。
- **盯盘取数**:`monitor_auto` 取维护单持续失败 5 分钟(`ERR_ALERT_SECONDS`)发一次「部署盯盘取不到进度」,401 时写明更新哪两个 `.env` 键;恢复取数后重置。
- **盯盘卡住**:进程活着但盯盘主循环不转(2026-10-29 1956:16:23 后卡在 Loki 查询 1 小时无输出)—— 主循环每轮 `WD.tick()`,
  心跳带上最近一次 tick;`watchdog` 发现盯盘中超过 15 分钟没 tick 即报「部署盯盘卡住」(一次)。盯盘外(沉降、监控)不判。
- **进程外**:`auto` 每 60 秒写 `<仓库根>/.x3_deploy_heartbeat_<env>.json`(独立文件,不和状态文件抢写);启动选项 `watchdog_task` 为真时
  注册 Windows 计划任务 `x3-deploy-watchdog-<env>`,每 5 分钟跑 `watchdog --env <env> --apply`:状态仍是 running 且心跳超过 5 分钟没更新 → 发「停服部署自动推进失联」
  (同一次失联只发一次)。完成 / 暂停 / 异常退出时写状态并删任务。机器关机 / 休眠时计划任务也不跑,这层兜不住。
  注册计划任务是在执行机上建持久化任务,所以做成启动选项,由人在启动时决定(2026-10-29 agent 未经授权注册被权限拦下)。
  2026-10-29 经用户授权在本机实测:`watchdog install --env beta` 注册成功,任务命令行为
  `"<python.exe>" "<...>\scripts\deploy_cli.py" watchdog --env beta --apply`(引号与路径正确);`schtasks /Run` 触发后 Last Result = 0,
  无心跳时判「不需要盯」,未建心跳文件、未发通知;`watchdog uninstall` 删除成功。换执行机时按这三步再验一次。

## 切导量(iGame 导量)

2026-10-29 查 gate 源码 + iGame 前端 bundle + iGame 导量操作日志确认:

- **新用户分给谁**:gate `/ark/recommend`(`cmd/door/internal/igame/internal/receiver/handler/ctl_ark_recommend.go`)跳过维护中的服,
  在「导量中」(gate `Status=Fill`)的服里**只取权重最高的**(并列随机),不按比例分。gold 当天 24 个服同时导量中,权重各不相同。
- **iGame 接口**(网关 `<gateway>/ark` + 路径,与 `/maintain/*` 同一套凭据):
  `GET /flow/servers?pageIndex=1&pageSize=1000`(列表:`gameServerId`、`id` = 导量记录 id、`flowRate` = 权重、`status` 5 导量中 / 6 停止导量)、
  `GET /flow/server/{id}`(详情,`logList` = 操作日志,`type 11` = 改权重)、`PUT /flow/server/{id}/serverRate {"serverRate": N}`(改权重)。
  前端另有 `start` / `stop` / `restart` / `rate`(语言 / 国家规则)/ `flowMaintain`,切导量用不到。
- **运营历来的做法**(导量日志):full 后把次新服权重抬到最高,约 35 分钟后部署导量服,部署完改回:
  10-22 3000 6710→9710(15:50)/ 部署 3010 / 16:29 改回;10-26 3020 6910→9910 / 部署 3030 / 19:22 改回;10-29 3030 7010→9010。
  另外每两天 08:01 自动开新服时,新服权重 = 当时最高 + 100,所以平时最大服号就是权重最高的服。
- **auto 的做法**:目标默认次新服(导量中、除导量服外服号最大),权重默认最高 + 1000(封顶 9999)。切前核对导量服仍是权重最高、
  目标在导量中、新权重高于其余所有导量中服;先把原权重记进轮次再改,改完回读。已切过(含改完没来得及记)重入时识别为已切。
- 2026-10-29 真实 gold 数据只读 dry-run:默认计划与当天人工轮次一致(验证服 2660、kvkmap 3+2、center 61、全量 113 服、导量服 3040、切到 3030)。
  切导量不做真实测试(用户要求,避免真实损失)。2026-11-05 首次 gold `auto`(轮次 20261105-1414,维护单 1963~1968)真实执行:
  15:19 把 3070 权重 7410 → 8510,导量服 3080 部署验活后 15:56 改回 7410,两次都回读一致、发了「已切导量」「导量已恢复」。

## Google Sheets 登记(record.py)

- 同 hotfix 的发布文档、同 A~L 列,页签 `X3_服务器部署`;直接加载 `x3-svr-hotfix/scripts/record-release.py`(按批次号 append / 更新同一行、回读一致才算完成),只换页签。
- 批次号:轮次 = `<env>-<轮次开始时刻>`,单张 run = `<env>-<提交时刻>`。提交 / auto 开始写「执行中」,暂停写「执行中 + 暂停原因」,
  收尾写「成功」(验证结论含验活与监控结论),`round abort` 写「已中止」。开关 `--record auto|on|off`,auto = 只 gold。
- 「更新内容」列 = 停服原因 + 按功能聚类的完整清单(通知只列摘要,链到本行);「证据」列只写别人查得到的:iGame 维护单号、钉钉发布群通知、Loki(不写操作人本机的状态文件)。
- 写失败不影响部署,`state` 记待补,`record --env <env> --resend --apply` 补写。本机需要 DLC 的 Google OAuth
  (`qa/x3-dlc-update` 的 `reauth_gsheet.py` / `X3_DLC_GSHEET_SERVER_CWD`)。本机一直没有 `credentials.json`(`gsheet-oauth/` 下只有一个 3 字节的 `token.json`),
  这时**不能停在「记待补」**,按下面「没有凭据:浏览器写表」补上。11-13 两个批次在 `record --env gold` 里显示「✗ 待补」,表里其实已有(第 5、6 行),就是这样补写的。
- 单测:`put()` 吞所有异常,抛错桩拦不住真实写入,测试一律把 `record._write` 换成收集型假实现。

### 没有凭据:浏览器写表

启动加 `--record off`(否则每个收口点都写失败告警),由 agent 在已登录 Google 的浏览器(wmux)里写这一行。
写入步骤、定位下一行、回读、写错恢复全按 `x3-svr-hotfix/references/release-trace.md`「备用路径」,这里只写部署特有的:

- 页签 `X3_服务器部署`,gid=`934505789`;SSID 与热更同一张表(`1ikrNEwVxbpFa8kPJSOI04LavMUB4kgT-lmGKybPKxfg`)。回读用 `gviz/tq?tqx=out:csv&gid=934505789`。
- 行内容用 `record.py` 自己的组行逻辑生成,不手拼(列顺序、「更新内容」聚类、强更说明、证据列口径都在里面)。
  把下面内容填好存成 scratchpad 里的 `deploy_row.py`(存文件而不是 `python -c`,bash / pwsh 都能跑、不用管引号转义),
  在 `scripts/` 下跑 `python <scratchpad>/deploy_row.py <scratchpad>/deploy_row_<status>.json`,输出 JSON 留档并打印可直接粘贴的 TSV:

  ```python
  import os, sys, json, argparse
  sys.path.insert(0, os.getcwd())   # python 文件.py 只把脚本所在目录放进 sys.path,要从 scripts/ 导入
  import deploy_cli as D, record as REC, notice as N
  env, mid, status, verification = 'gold', <本轮任一阶段的维护单号>, '<执行中|成功>', '<验证结论>'
  build = None   # auto 轮次可留 None;单张 run / 手动轮次收尾时给 {'hid': <构建号>, 'commit': '<完整 commit>'},见下方「收尾的 build」
  bid, scope, mids, build, op = REC._context(env, mid, build)
  force = (((REC._round_of(env, mid) or {}).get('auto') or {}).get('choices') or {}).get('force_update')
  row = REC.make_row(env, bid, status, scope, build, D.state_get(env, 'analysis'), mids,
                     op or N._operator(argparse.Namespace()), verification, REC.evidence_text(env, status, mids), force)
  if status == '成功':
      assert row['head'] != 'UNKNOWN', '目标版本取不到:收尾时 build 必须显式给'
  cells = REC._module().load_row(row)   # 同 API 写入的字段校验,顺序即 A~L
  json.dump(row, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
  q = lambda s: '"' + s.replace('"', '""') + '"' if any(c in s for c in '\t\n"') else s
  print('\t'.join(q(c) for c in cells))
  ```

  - `mid` 必须是**本轮**的单号:`_context` 按它反查轮次,给错就组出别的轮次的批次号和范围。
  - `force` 照 `record.on_event` 的取法:漏传时「更新内容」的停服原因写成「强更与否见部署前通知」,与自动登记不一致。
  - 粘贴用打印出的 TSV 原样放进 `DataTransfer`:「更新内容」带换行,必须用双引号包住整格(内部引号成对写),否则一格会拆成多行。
    2026-11-19 gold 第 8 行按此粘贴,回读逐列一致。
- **开始**(auto 发首张单后):`status='执行中'`、`verification='未执行'`,按「定位下一行」找空行写入,记下行号。
- **收尾**(轮次 done、部署后监控结束后):用同一批次号在**同一行**覆盖成 `status='成功'`。验证结论沿用 `observe.py` 的措辞:
  `起服验活 <N> 个 service 通过;部署后监控 5/15/30 分钟通过`(N 取收尾验活的 service 数;监控有异常 / 未开启时照 `observe.finish` 里对应的句子写)。
- **收尾的 `build`**:收尾时恢复构建已清掉冻结记录。`_context` 取构建的顺序是显式给的 → 轮次计划 → 冻结记录,
  `auto` 轮次开轮时把确认的构建记进了轮次计划(`auto.py` 里 `r["auto"] = {..., "build": ...}`),所以留 `None` 也取得到;
  单张 `run` 和手动轮次没有这份计划,不显式给时 H 列构建号成「-」、G 列退到改动分析的 head(没分析才是 `UNKNOWN`),
  与开始那行对不上。拿不准就照开始时那行抄(H 列「构建#」、G 列)显式给;片段在 `status='成功'` 时会拦下 `UNKNOWN`。
- 中途暂停 / `round abort`:同一行写「执行中 + 暂停原因」/「已中止」,口径同上方自动登记。
- **格式待补**:浏览器只写进了值,没有批次底色和自动换行。最终汇报写明「格式待补」,保留最后一份 JSON。之后有凭据的人在 `scripts/` 下用它补格式:
  `python -c "import json, deploy_cli, record as REC; print(REC._write(json.load(open(r'<JSON>', encoding='utf-8'))))"`
  (按批次号更新同一行,C/F/G 三列须与表里一致,所以 JSON 要和粘贴的是同一份)。
  **不要**用 `record-release.py --file <JSON> --apply`:它的页签是 `X3_服务器热更`,会把部署行写进热更页签。
  `record --resend` 也补不了:`--record off` 时 `state` 里没有这一轮的登记记录。

## 参考:DLC 自动验证(x3-gold-dlc-regression)的机制

调研时(2026-10-29)确认的 Jenkins 实现,本闭环的「先报 + 汇总 + 兜底」和「事件驱动」取自它:

- 位置:110.29 Jenkins `x3-gold-dlc-regression`(安卓)/ `x3-gold-dlc-ios-check`(iOS 只做 CDN 完整性静态检查)。
  脚本源在 x3-project `Tools/gold-dlc-regression/`,`create-job.py` 以 base64 内嵌进 job,勿在 Jenkins 上直接改。
- 触发:上游打包 job 成功后 `ReverseBuildTrigger` 自动拉起;78.75 机的打包经 `x3-75-gold-dlc-callback.sh` 走 Generic Webhook 回调。
  只放行 `env_build=gold` 且开了 DLC 同步的构建,其余直接跳过。
- 验证:环境自检 → 从 OTA 取最近 2 个 gold 老包转 APK → 模拟器装包,经 beta TGS entrance 指向新 DLC → 验 DLC 是否阻断、收集未捕获异常;
  Claude Code CLI(OneHub)看截图与日志给建议,**不改自动判定**。
- 通知:`x3-gold-dlc-regression-notify` 发到 X3导配置 同群(导表工具 `dingding_warn`)。
  第一个老包出结论就「先报」(整轮 45 分钟等不及)→ 跑完发「汇总」→ 脚本中途崩了由构建后动作「失败时触发」兜底
  (主任务发了汇总就删 `notify.properties`,兜底不再重复)。
- 本闭环没有照搬事件驱动:停服部署由人发起、在 agent 会话里跑,收尾钩子挂在工具自己的完成点上;
  进程被杀时没有兜底通知,`state` 的待补与 `observe` 补跑承担这一角色。

## 待确认

| 项 | 怎么定 |
|---|---|
| 监控判据(5 条 / 2 service / 3 倍 / 登录折算 5 次)| 首次 gold 六步 done 后对照真实监控输出标定;启动期 error 噪声若反复命中,加白名单而不是调低判据 |
| 部署后监控报错窗口变长后的误报 | 轮次里报错窗口从最早放服起算(gold 约 2 小时+),会覆盖其他批次的启动期噪声,新签名按绝对条数 ≥5 判;2026-10-29 补跑只命中 1 项且属实(GuildRegatta),下次 gold 轮次留意误报,必要时改按速率判 |

已定(2026-10-29 用户):通知只 gold 发、发正式发布群(同 hotfix);部署记录登记 Google Sheets;`server/Resource` 判需停服(依据见分析判据表)。
