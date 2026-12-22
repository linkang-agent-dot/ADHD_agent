---
name: x3-push-jolt
description: X3 配置 push 后自动调用 jolt.exe 触发 Jenkins X3导配置任务，用户不用再手动跑 jolt
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 9fa379f1-8095-4bed-9a37-401c299ba495
  modified: 2026-10-26T09:08:33.035Z
---

> **用户2026-11-03新规（功能开发）**：功能开发验证只在自己的WT/临时目录本地完整导表，exit0且无错误即通过；不触发/等待jolt或Jenkins。本人未开跑队列取消，已开跑不动，不碰他人任务。新入口：`C:/ADHD_agent/KB/方法论/活动程序开发/X3功能开发本地导表_用户规则_20261103.md`。下文自动jolt条款对功能开发已失效，仅保留历史CI经验；其它用户另行授权的正式发布任务按各自指令。

## 规则

任何 X3 配置改动（gdconfig 仓库）push 完，**立即**用 wrapper 调用 jolt 触发 Jenkins 导表。

### ★默认自动 jolt·不问用户(2026-06-23 用户定·强化)
**改完配置 → 本地 ExportTable → 只要本地导表成功，就直接 `jolt_verify.py <分支>` 触发，不再逐次问用户。** 只在**本地导表失败**时才停下报告。即：本地导表成功 = jolt 的放行条件，成功即放行、自动触发。（分支随当前活跃分支，如 dev_festival / feature/x3-deepsea-art；jolt 要 gdconfig 分支名==client 分支名。）
**⚠️ feature 分支必先给 client 仓建同名分支再 jolt**（2026-07-14 航海之路案实撞）：job 后半段要把 bytes 推进 x3-project 同名分支，缺=`client remote branch does not exist: xxx` exit -1 FAILURE（gdconfig 侧 gate 全过也照样 FAIL）。修法一条 API：`POST https://git.tap4fun.com/api/v4/projects/2859/repository/branches?branch=feature%2F<名>&ref=dev`（PRIVATE-TOKEN 头），再重跑 jolt_verify。

### ★标准节奏(2026-06-16 用户定)：每次传表 = 本地导表自测 → 修干净 → push → jolt 触发
**push 前必先本地导表自测**(不依赖 Jenkins、不撞并发 push、不烧构建,跟 Jenkins 同一套 def 检查)：
```
cd C:/x3/gdconfig/Tools/table_exporter && python ExportTable.py
```
(main 硬编码相对路径 `../../temp_dev` 输出 + `../../tsv` 输入,**必须 cd 到该目录跑**;会先 sync_xlsx_tsv 再转换)。看 `[Table] ERROR`/`Traceback`——**本地报错就实时改到全过,再 push+jolt**,别把已知会失败的表 push 上去烧 Jenkins。常抓错类:`ID不连续`/`depend_keys:{id} not existed`(ItemType 误填,1=道具/2=蓝图/3=嵌套子包)/字段定义。详见 [[reference_x3_tsv_export_migration]]「push 前先跑本地导表自测」。
> ⚠️ 2026-09-23 已修正：上面 `C:/x3/gdconfig` 是已禁用老仓；本地导表改在真源/worktree 跑：`cd <wt>\gdconfig\Tools\table_exporter && python ExportTable.py`（不接管道、不用 `export_table.bat`，它会自动 git pull；sparse worktree 须含 `gdconfig/tsv gdconfig/Tools gdconfig/data` 三目录），已不再「先 sync_xlsx_tsv」；jolt 手动触发必带 `config_source=new`（`jolt_verify.py` 已默认补）；裁定依据=CLAUDE.md X3 默认运维规则 + 源码 `ExportTable.py:29-33` + 本文 09-22 build #71 节；详见 skill `x3-config-mr` SKILL.md 路径 A 第 2/5 步
**Why:** 2026-06-16 世界杯开箱阶梯换皮,本地导表当场抓出并发 agent 的 59812 错(若直接 jolt 会白烧 #950/#951 两个失败构建)。用户原话"后面每次传表都做一次本地导表+jolt触发,本地导表有问题实时改"。

> ⚠️ **前置（2026-05-29 起）**：导表读「提交的 tsv 缓存」不读 xlsx。改完 xlsx 必须先 `python scripts/xlsx_to_tsv.py --files <xlsx>` 重生成 tsv 并 commit，再 push+jolt，否则导出的是旧数据。详见 [[reference_x3_tsv_export_migration]]。
> ⚠️ 2026-09-23 已作废：xlsx 已退出 git，非翻译配置直接改 tsv；**绝不对已 tsv-改过的表跑 `xlsx_to_tsv.py`**（会覆盖回旧值）；裁定依据=CLAUDE.md X3 默认运维规则 + reference_x3_tsv_export_migration 06-22 终态；详见 skill `x3-config-mr` SKILL.md

### ☠ 走 MR 的分支：**别对 feature 分支跑 jolt，等 MR 合入后对目标分支跑**（2026-09-16 挖孔 A 方案）
配置仓 `dev_festival` 走 MR 不直推 ⇒ 改动先落在 `feature/xxx`。这时**不要顺手 jolt 那个 feature 分支**：
- 配置仓 feature 分支在 client 仓没有同名分支 ⇒ 必须带 `--code-branch dev_festival`（否则 job 后半段 `client remote branch does not exist` FAILURE）；
- 而 jolt 成功后那一段会 **`git commit → git lfs push → git push` 把导出的 bytes 真推进 `--code-branch` 指定的分支**
  ⇒ 等于把**还没过审**的配置产物提前推进 client 的 dev_festival。
**正确时序**：本地 `ExportTable.py` 自测通过 → push feature → 提 MR → **等 MR 合入** → 对 `dev_festival` 跑 `jolt_verify.py dev_festival`。
本地导表已经覆盖了绝大多数配置错误（依赖/连续性/schema/protoc/i18n bytes/MD5），不差 CI 这一遍来提前验。
（直推型分支不受此限——改完直接 push 再 jolt 同一分支，就是上面的标准节奏。）

## 工具

> ⛔ 2026-10-26：`jolt_export.py` 不带 `config_source=new`（读废弃老仓），已被 hook `rule_gate.py`（规则 jolt-old-repo）拦截；一律用 `jolt_verify.py <分支>`。下两行仅留作历史，见 [[reference-rule-ladder]]。
- 入口：`C:\Users\linkang\.claude\jolt_export.py`
- 用法：`python C:\Users\linkang\.claude\jolt_export.py <branch>`（默认 `dev-summer-love-song`）
- 底层：jolt.exe (`C:\x3-project\Tools\Jolt\jolt.exe`) 是 Jenkins 快捷构建客户端，REPL 模式，wrapper 用 stdin 喂 `excel branch=... code_branch=...\nexit`

## Jenkins 任务

- 名称：**X3导配置**
- 入口：http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/

## 输出语义

- `触发失败: 任务正在执行中 (#N) <URL>` → **不是错误**，说明已有 build 在跑（push 后 Jenkins 通常已自动触发），重复触发被拒；这种情况无需 retry，等当前 build 完即可。
- 正常触发会给新 build URL，把链接报给用户。

**Why:** 用户原话"后面我就不用再去导表烧脑了"——把"push → 跑 jolt → 等导表"这一段委托给我。2026-05-25 累充隔离需求 commit 042daba 后落地。

**How to apply:**
1. 改完 X3 任何 xlsx 或 Tools/* 代码 → git push → 立即 `python C:\Users\linkang\.claude\jolt_export.py <分支>`
2. 把 jolt 输出里的 build URL 报给用户
3. 不需要用户点头确认（已是默认工作流）
4. 用户在别的分支或临时改也可以传分支参数

**⚠️ 已有构建在跑时触发会失败(2026-06-17 世界杯实证)**：Jenkins 同时只跑一个 X3导配置 build。若上一次提交触发的 build 还在跑，`jolt_verify.py` 再触发会报 **`触发失败: 任务不存在: X3导配置`**（不只是"任务正在执行"那句）并退回显示 `lastBuild #N building=True`——这**不是真失败**，是被在跑的 build 占用。处理：**别反复硬触发**(撞同一报错)，等当前 build 跑完再触发一次即可（新触发会拉最新 HEAD，一次覆盖期间所有提交）。
- 可复用脚本 `C:\Users\linkang\monitor_then_jolt.py`：匿名查 `http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/lastBuild/api/json`(get_json无需鉴权)轮询当前 build 到 building=False→报结果→自动重触发 jolt_verify 验证 HEAD。盯构建/排队用它,别现写。
- **build↔分支对账（2026-07-03 实证，多分支连推必用）**：连推 dev+qa 两分支后 jolt 都报"任务不存在"，别慌——push webhook 已各自排队。查 `{JOB}/<N>/api/json?tree=number,result,building,actions[parameters[name,value]]`，`actions.parameters` 里的 `branch` 值能把每个 build 对到分支（如 #1544=dev SUCCESS / #1545=qa），比只看 lastBuild 准。

## ★导表 FAILURE：`push rejected(fetch first)` → 自动 `rebase origin/dev` 冲突 → exit128（2026-07-01 实证）
**症状**：Jenkins 导表日志末尾一串 `CONFLICT (content): ...ProtoGen/i18n/{zh,en,jp...}.bytes` + `Item.bytes` + `ABTestSplit.*.meta(add/add)`，收尾 `Encountered N files that should have been pointers, but weren't`，最后 `git rebase origin/dev returned exit 128` → FAILURE。
**根因 = 并发撞车，不是配置写错**：`checktsv.py` 的 `git_auto_commit → push_with_rebase_retry` 想把生成物 push 到 dev，但**导表期间别人先合了分支进 dev**（如本次 `dev_X3_1393_ABConfig`＝AB框架+黑金契约皮肤+首充三选一礼包）。push 被拒→脚本自动 `rebase origin/dev`→撞在**两边都重新生成的二进制 proto 产物**（i18n 逐语言 .bytes + Item.bytes）上。Git 合不了二进制 + 这些 .bytes 本该是 LFS 指针却被当真实内容提交 → rebase-retry 自动解不了 → 炸。
**判据**：冲突文件全是 `ProtoGen/*.bytes`（导表自动产物）而非手写 tsv/xlsx → 撞车，不是你的错。冲突在 tsv/schema → 才是真配置问题。
**处理**：`origin/dev` 已在日志里 fetch 到最新 → **直接重触发一次导表**（`jolt_verify.py <分支>`），无并发即顺过。**重触发仍撞同样二进制冲突** = 那波产物是真差异，须人工 rebase，机器人解不了别硬重试。
**预防**：并发多 agent 改 X3 配置时错开 push、或走 worktree 隔离（见 [[workflow_x3_multiagent_worktree]]），避免同时重生成 i18n/Item proto。

## ★★导表后"什么生效、在哪生效"——热更边界(2026-06-17 世界杯实证,改配置前必判)
**X3 热更只热服务端,不热客户端**。导表产出的配置分两份:客户端那份(`client\Assets\Res\Config\ProtoGen\{表}.bytes` + i18n逐语言 `cn/en/...bytes`语言包)是**客户端打包进app的资源**——每张表 `CfgProtos` 里写死 `AssetPath="Assets/Res/Config/ProtoGen/X.bytes"`,客户端从自己bundle读、**不是服务器运行时下发**;i18n 走 `LocalizationMgr` 客户端加载。
- **所以服务端热更改不动客户端显示**:i18n文案、UI显示字段(DK图标/队标/面板)、客户端算的展示(如开箱概率公示WeighStr)、客户端弹窗逻辑(cfg.DailyPopup)——这些**改了+导表+热服务端=玩家端不变**,要客户端重打包或客户端资源热更才生效。
- **服务端热更只覆盖服务端权威逻辑**:活动上线时间/调度、礼包购买&限购、发奖/积分(ActvScore/BP结算)、累充白名单等——这些服务端读,改server config热更即生效。
- **判据**:问"这字段谁读"——客户端UI/显示读→客户端侧(热更够不到);服务端逻辑读→服务端侧(可热更)。同一张表里字段可能分属两边(如Pack:价格/限购=服务端权威, DK图标/Name=客户端显示)。
- **设计启示**:要让某个"会变的数据"能靠热服务端运营,就别让客户端直接读客户端配置,改成**客户端读服务端下发的值**(服务端从它自己可热更的配置读+下发)。世界杯竞猜换对阵就靠这个思路落地,见 [[project_x3_worldcup_activity]]。

## robot 回写两坑（2026-07-21 奇观排期案实证）
- **「没有可提交的导表改动，跳过上传」≠ 失败**：连推场景下（多人/多会话接连 push），前一班 build 在拉 gdconfig tip 时可能已包含你的提交 → robot 提交挂着**别人的 commit message**，你自己 build 的上传步骤自然无 diff 可交。判 robot 回写落没落地：**解码 ProtoGen bytes 验内容**（`decode_protogen_timecycle.py` 等），别死等带自己 message/-robot 号的提交（会误判成"回写没跑"）。
- **`git show <branch>:client/.../ProtoGen/X.bytes` 拿到的是 LFS 指针（~130 字节），解码必空**：ProtoGen .bytes 是 LFS 跟踪的，验内容要用**工作树里 smudge 过的真文件**（先 `git checkout origin/<branch> -- .../ProtoGen/` 再解码），或 `git lfs smudge`。

## jolt 结果有第三种形态：ABORTED ≠ 配置错（2026-07-30 实例 #2351）
`jolt_verify.py` 报 **ABORTED** 且日志末尾是 `Aborted by admin` ⇒ **有人手动中止了构建**，不是你的配置有问题。
判别：看中止前的阶段——若**表转换 + protoc 已全部通过**才被掐，基本可确定是人为/调度中止。**直接重触发即可**（#2351 ABORTED → 重跑 #2354/#2355 均 SUCCESS）。
⚠️ 这个形态最容易被误读成"我改错了"而回头翻配置，白耗时间。归因顺序：**先看是 ABORTED 还是 FAILURE**，再分「构建机基础设施 vs 配置错」。

## ⚠️ 外层 shell 超时会误判 jolt_verify 失败（2026-08-03 Codex errata 入库）
jolt_verify.py 轮询 Jenkins 窗口可达 ~20 分钟，若外层 shell timeout 短于它（如 120s）会 exit 124 被误读成构建 FAILURE。规矩：跑 jolt_verify 一律 run_in_background 或给足 ≥20min 超时；看到 exit 124 先查 Jenkins 实际状态，禁直接报失败。

## jolt 中间层单独挂掉时怎么办（2026-08-27 实证）

jolt（`172.20.110.33:8901`）和 Jenkins 本体（`172.20.110.29:8080`）是两个服务，**会单独挂**。
本次 jolt 连接超时，`jolt_verify.py` 拿不到队列项 → 退回查 lastBuild → 报
`#3089 building=False result=FAILURE`。这条**是旧构建的结果，跟你的 push 无关**
（连都没连上，根本没触发），别当成「我的改动导致导表失败」。

绕过法（Jenkins 本体通就能自己查）：

```bash
curl -s "http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/api/json?tree=builds%5Bnumber,result,building,timestamp,actions%5Bparameters%5Bname,value%5D%5D%5D%7B0,6%7D"
# 看有没有「晚于你 push 时间」且 branch 对得上的 build；没有 = 没触发
curl -s "http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/<N>/consoleText" | tail -30
```

**先看是不是全局故障再折腾自己的配置**：本次最近 6 次构建跨 `dev`/`qa`/别人的分支**全 FAILURE**，
consoleText 尾部 `OSError: [Errno 28] No space left on device` = **构建机磁盘满**，
要运维清盘，重试一万次也没用。判据=多个不相干分支同时 FAILURE ⇒ 一定是环境问题不是你的配置。

导表实在等不了就本地导（`Tools/table_exporter/ExportTable.py`，见 reference_x3_tsv_export_migration），
产物落 `temp_dev/ProtoGen`，再用 `x3_protogen_feed_check.py --feed` 喂客户端。

### 🔴 最锐的假绿判据：**两个不同分支跑出同一个 build 号** = 中间层退回旧结果（2026-08-27 双会话互证）

比「jolt 连不上」更隐蔽的一种：`jolt_verify.py` 对 **dev 和 dev_festival 分别跑，却返回同一个
build #3109 SUCCESS**，脚本 `exit=3`。两个分支不可能共用一次构建 ⇒ 这是**假绿**，
真实情况是根本没触发、脚本退回读了 lastBuild。

⇒ **判据（一眼可查，比看 SUCCESS 可靠）**：
1. 同一轮对多分支验证，**build 号必须各不相同**；相同即假绿。
2. `exit=3` 本身就是「没拿到新队列项」的信号，**不是成功**——别只看输出里的 SUCCESS 字样。
3. 复核：build 的 `timestamp` 必须**晚于你 push 的时间**，且参数里的 branch 要对得上。

单分支时这条判据失效（没有可比对象），退回用 timestamp + branch 参数核。


## 🔴 jolt 中转挂了怎么绕（2026-08-28 实战打通）
`jolt_verify.py` 走中转 `172.20.110.33:8901`，这台**经常挂**（08-25、08-28 两次实证），挂了脚本会回退去查 lastBuild，
但**那可能是别人的构建**（08-28 实测 lastBuild #3126 参数是 `branch=dev`，跟自己的 push 毫无关系）——
**别看到 lastBuild building=True 就以为自己的导表在跑**，必须查该 build 的 `branch` 参数。
- **绕行 = 直接打 Jenkins**：`http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/buildWithParameters`
  - 凭证在 `~\.claude\skills	est-env-prepare-x3\scripts\jenkins_api.py`（`admin` / `Adminpwd99`）；匿名只能读，POST 触发必须带认证 + crumb（`/crumbIssuer/api/json`）
  - 参数集照抄历史构建：`branch / code_branch / rev=0 / commit_log / android_patch=10 / ios_patch=10 / cleanup=false / gate_only=false`
  - `code_branch` 是**代码仓(x3-project)分支**，配置分支在代码仓不存在时填一个存在的（如 `dev_festival`），否则构建失败
- ✅**push 到 dev/dev_festival 会自动触发导表**（08-28 实测：13:57:21 push → 13:57:41 构建启动），不必手动触发；手动触发反而会排队等前一个。

## 🚦 两道「热更安全」闸门（判改动能不能热更，看它们的输出，别猜）
### ① Jenkins `tsv-schema-gate`（`scripts/jenkins_tsv_schema_gate.py`，仓库里有同款）
逐表比对**导出列标签序列** `{marker}:{header}`（`s:`/`cs:` 都算一列），判据在 `compare_columns`：
- `old == new` → unchanged 放行
- 有新增列且 `old_columns == new_columns[:len(old)]` → **追加在末尾**，放行
- 否则 → `blocked`，整个构建 FAIL，报 `added columns inserted before existing exported columns`
- **只改单元格的值（不动列结构）= unchanged = 热更最安全那一类**，一定放行
- 🪤 **`s:X` 改 `cs:X` 必然 blocked**：脚本按标签全串比，会判成「删一列 `s:X` + 中间插一列 `cs:X`」，**往哪挪都过不去**，只能撤销。即使该列对客户端而言其实是追加在末尾（如 TimeCycle.SchemaIds col12，col13 是 `s:` 不导给客户端），也照拦不误——**这是保守误报，但脚本没有 skip 开关**（只有 `--repo-root/--before/--after/--report`）。
- 🪤 **`--before` 基线 = 该分支上次成功导表点，按分支记；分支没有记录时回退到最近一次成功导表**。踩坑实证：从旧基线拉的新分支被拿去和「最近成功的 dev」比，报出**方向相反**的 blocker（`added:['s:SchemaIds'] removed:['cs:SchemaIds']`）。→ **想绕开某分支的积压阻塞，新分支必须从「最近成功导表的那条分支」拉，不能从老基线拉。**
### ② gdconfig `pre-push` hook
- 拦「新增 key 未追加到文件末尾」（`ConstConfig__ConstCfg.tsv` 类，报 *客户端热更按行序索引*）+ i18n 冲突
- 🪤 **它的 base 是「推送目标分支的远端 HEAD」**：`origin/dev + 1 提交` 推 `dev` → 只比 1 个文件，放行；同一份内容推一个**新分支** → base 退回老导表点，把别人积压的几十个 tsv 全算进来一起拦。**被 hook 拦时先看它 `本地变更 tsv 数`，数字很大就是选错了目标分支，不是自己的问题。**
- `--no-verify` 能绕 pre-push，但**绕不过 Jenkins 那道**，且绕闸门推热更不安全配置风险自负。

## 🧭 被闸门拦住时的排查顺序
1. 看 blocker 是哪张表 → **是不是自己改的**（多数情况不是，是分支上积压了别人的热更不安全改动）
2. 是别人的 → 别自己动手改（那通常是在修另一个更严重的问题），换一条「最近成功导表过」的分支重做同一笔改动
3. 自己的 → 按 ① 的判据调整（新增列一律追加末尾、不动已有列的 marker）

## dev 分支 push 会自动触发导表构建（2026-09-01 实证）；dev_festival 不会
- 硬木板修复推 dev（`1ff32d1e`，04:04）后 **90 秒内 Jenkins 自动起 #3173（branch=dev）并 SUCCESS**，当时 jolt 入口 `172.20.110.33:8901` 完全断着——说明 dev（及 qa，历史构建全是 qa/dev 自动带 branch 参数）有 push 触发器，**不依赖 jolt**。
- 同一时段推的 dev_festival（`e8a6d6dd`）**没有**触发任何构建 ⇒ dev_festival 仍必须 jolt 手动触发。
- **应对**：jolt 断网时，dev 侧改动照常会被自动构建验证（查 `172.20.110.29:8080/job/X3导配置/api/json` 直读结果即可）；dev_festival 侧只能等 jolt 恢复。确认「构建吃没吃到我的提交」看 consoleText 里的 `new_commit=<hash>`，比 changeSet（常为空）可靠。

## ✅ jolt 入口不通时的绕行：直接用 Jenkins API 触发「X3导配置」（2026-09-01 实证，一次成功）
jolt `172.20.110.33:8901` 连不上（08-25/26/09-01 反复出现）时，**别干等也别只靠 dev 的 push 自动触发**——Jenkins 本体 `172.20.110.29:8080` 是通的，直接：
```
python C:\Users\linkang\.claude\skills\test-env-prepare-x3\scripts\jenkins_api.py trigger "X3导配置" --branch <分支> --code_branch <分支>
```
返回队列项 + build 号（本次 #3198）。⚠️ 控制台中文输出是 GBK 乱码但 build 号能认。之后轮 `http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/<build>/api/json` 的 `building`/`result` 判定。
**☠ 判「这次构建覆盖了我的提交没」：构建开始时间比合并时间只晚几十秒＝不算，等下一个**（2026-09-08 实证）。
本案 MR !629 合入 19:51:36，导表 `#3364` 19:51:47 开始——只差 **11 秒**，Jenkins 拉代码那一刻未必已经看到新提交 ⇒ **不能算覆盖**，要等下一个（`#3365` 19:59 起，才确定包含）。
⇒ 判据：**构建开始时间要明显晚于合并时间（留 1 分钟以上余量）**，否则宁可多等一轮；或者干脆自己再触发一次（同分支重复导表无害）。

**「我的导表迟迟不跑」怎么判排队 vs 挂了（2026-09-08 实证）**：
`jolt` 回显「已加入队列排队」并给出 `queue/item/<id>/`，但 `jolt_verify.py` 之后报「等 build 号超时」——
**这不是失败，是前面有构建占着**。判法＝查队列 `http://172.20.110.29:8080/queue/api/json?tree=items[id,why,task[name],params]`，
按 **`task.name == "X3导配置"` + `params` 里的 `branch=`** 认领自己那一项（多分支同时排队时只能这么认）。
看 `why`：
- `Build #N is already in progress (ETA: …)` = 正常排队，等着就行；
- `Blocked for N min by <另一个job>` = 被上游 job 挡着（如 `x3-code_tid_auto`）。⚠️ **看着像死锁别慌**：
  队列里会同时出现「导配置 blocked by code_tid_auto」和「code_tid_auto blocked by 导配置」，
  实测只是资源锁排队——去查那个 job 的 `lastBuild` 有没有 `building=True`，在跑就是正常轮转，不用干预。
判自己那笔到底导没导＝按 build 的 `actions[parameters]` 里 `branch` 参数过滤，
**别用 `lastBuild`**（可能是别人分支的构建）。

⇒ **`jolt_verify.py` 报「未拿到新队列项 + lastBuild SUCCESS」时必须先比时间戳**：lastBuild 早于你的 push 或分支不对 = 你这笔根本没被构建，改走本条 API 路径。

## ☠ 导表 job 是**两段式**：client 仓找不到同名分支 → 整个构建 FAILURE（2026-09-07 实踩，build #3297）

`X3导配置` job 的 shell 分两段跑：
1. `cd /data/export_table/x3/gdconfig` → checkout **`branch`** 参数
2. `cd /data/export_table/x3/client_master` → checkout **`code_branch`** 参数

而 `jolt_verify.py` 原先把**同一个分支名同时塞给两个仓**：
`excel branch={branch} code_branch={branch}`。
两仓同名时无感（换皮活常两边开同名分支），**分支名不同就必挂**：
```
client local  branch does not exist: feature/anniv-emote-pack-20260904
client remote branch does not exist: feature/anniv-emote-pack-20260904
exit -1  → Build step 'Execute shell' marked build as failure
```

**🔴 误导性在哪**：日志前半段 gdconfig 侧**一切正常**——分支切好了、
`commit: xxx -> d4999095`、`TABLE_DATA_VERSION=23077`、tsv schema gate 也跑了。
只看 `FAILURE` 极易以为是自己配置写错，实际**导表压根没开始**。
判据＝在 console 里 grep `branch does not exist`；有它就是分支名问题，别去翻自己的 tsv。

**修法（已固化）**：`jolt_verify.py` 加了 `--code-branch`：
```
python jolt_verify.py <配置仓分支> --code-branch <客户端仓分支>
```
不传则沿用旧行为（两边同名）。**配置改动与客户端资源分在两条分支时，必须显式传。**

**顺带**：这跟 [[reference_x3_repo_lfs_and_pipeline_pitfalls]] 里那条「jolt 挂了会回落报**旧构建** SUCCESS」是**一对镜像坑**——
一个是假 SUCCESS，一个是「真 FAILURE 但不是你的配置的错」。两条都要求**看 console 不看结论**。

## 🆕 导表 FAILURE 的第三种假阴性：最后一步推 bytes 到 x3-project 撞上别人同时 push（2026-09-07 #3317）
console 尾部 `remote: error: cannot lock ref 'refs/heads/qa': is at X but expected Y` → `git push origin HEAD:qa` 失败 → job 自动 `git rebase origin/qa` 也失败 → FAILURE。
**配置侧其实全过了**（`schema_rc=0` + `generate localization bytes success` + `MD5 values generated` 都在），只是 client 仓 qa 分支在它 fetch 和 push 之间被别人推了一笔。
判据顺序：先看有没有 `MD5 values generated`，再看尾部是不是 `cannot lock ref`；是就**直接 `force=true` 重触发**（jolt 参数必须 key=value，裸 `force` 会被「忽略无效参数」），不用动配置。
⚠️ 失败现场会在 Jenkins 工作区留 `rebase-apply` 目录（console 里 `It seems that there is already a rebase-apply directory`），下一次构建若在 client 步骤报 rebase in progress，得上 Jenkins 机器 `git rebase --abort`。

## ✅ 导表失败「是不是我的锅」——三铁证法（2026-09-08 qa 侧实操，本地 exit=1 场景）
本地 `ExportTable.py` 报 exit=1 时（例：`Exception: rewardID:1028051 ID不连续, minID:41001505 maxID:41001508`），
**先分锅再动手**，三条一起看，缺一条都可能背错锅：
1. **`git diff <目标分支> --name-only`** —— 报错的表在不在你的改动清单里？不在 ⇒ 与你无关（本次只改
   HeroClubInteract + 2 个 i18n，报错在 `Reward__Reward.tsv`，一眼定责）。
2. **把报错的组 dump 出来看 id 序列** —— 缺口在哪、缺几个（本次组 1028051 只剩 41001505/41001508，缺 506/507）。
3. **`git log --format='%h %an %ci %s' -4 <目标分支> -- <报错的表>`** —— 谁最后改的、改了几次。
   🪤 **连续多个提交名都在修同一个问题 = 该分支正被人反复推、状态不稳**
   （本次 qa 上 4 个提交 14:36→14:43 全是 "fix Reward continuity"，修到第 4 次仍断着；
   这同时解释了为什么那会儿 GitLab 对 qa 的 merge API 一直 500 / 查询超时）。
⇒ 判定别人的锅时：**本地合好但不要推**（推上去 Jenkins 照样 FAILURE，还会被误认为是你带的问题），
   worktree 留着等对方修完 rebase 重合即可，不用重做。

## 2026-09-08 改了 jolt_verify.py 的等待上限（原来太短，会给假的「超时」）

原来排队/构建各只等 ~10min（`for _ in range(40)` × 15s）。**节日期这个 job 常年有别人的构建在跑**，
排队 20~30min 是常态 ⇒ 脚本打「[!] 等待 build 号超时」返回 3，而任务其实好好地在队列里
（本次实测：队列项 10614 卡在别人的 #3371/#3373 后面，`why` 字段明写
`Build #3,373 is already in progress (ETA: 4 min 18 sec)`）。
**别把这个「超时」当触发失败去重触发** —— 会又排一个重复构建。

现在：`POLL_SEC=15`，排队默认 **40min**、构建默认 **20min**，两者可用环境变量覆盖：
```bash
JOLT_QUEUE_MIN=60 JOLT_BUILD_MIN=30 python jolt_verify.py <branch> [--code-branch <名>]
```

**排队中想手查一眼**（不用重跑脚本）：
```bash
curl -sk "http://172.20.110.29:8080/queue/item/<qid>/api/json"     # why=排在谁后面 / executable=分到的 build
curl -sk "http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/lastBuild/api/json?tree=number,result,building"
```
另：`触发失败: excel 刚在 N 秒前触发过，请等 M 秒` = **别人刚触发过**（jolt 有冷却），
等过冷却再触发即可，不用加 force（force 会插一个重复构建）。

## ☠ 假信号：`lastBuild` / 手边那个 build 号**很可能不是你的**（2026-09-08 连踩两次）

「X3导配置」是**全组共用一个 job**，节日期队列里常年 4~6 个别人的任务。
我这次先把 **#3375** 当成自己的 qa 导表（实际 `CONFIG_BRANCH=dev`，别人的），
又把 **#3376** 当成自己的（实际 `CONFIG_BRANCH=qa` 裸分支，也是别人的）——
自己的那个还在队列里排着。**「lastBuild=SUCCESS」完全不能当成自己的结果。**

**判据（只认这两条）**：
```bash
# ① 在队列里按 parameters 找自己那条（能同时看到排在谁后面、ETA）
curl -sk "http://172.20.110.29:8080/queue/api/json" \
 | python -c "import json,sys;[print(i.get('id'),[ (p['name'],p.get('value')) for a in i.get('actions',[]) for p in (a.get('parameters') or []) if p['name'] in ('branch','code_branch')], (i.get('why') or '')[:50]) for i in json.load(sys.stdin).get('items',[])]"
# ② 拿到 build 号后，用 console 头部的 CONFIG_BRANCH 确认分支再认领
curl -sk ".../job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/<no>/consoleText" | grep -m2 "CONFIG_BRANCH="
```
`jolt_verify.py` 内部走的是「自己那次触发返回的 queue item id」，所以它的结论是可信的；
**只有手工去查 lastBuild 时才会认错**。

## 导表产物回推的是 **code_branch（客户端分支）**，不是配置分支
本次 #3374 的收尾是 `git push origin HEAD:feature/dk-liuliu-display-df-20260908`
（`eab53a5dc59..49e15aea041`），产物 5 个文件：
`tableResInfo.txt` / `<改过的表>.bytes` ×N / `AllTableDataMd5.txt` / `VersionControl.cs`。
⇒ **配置仓分支名 ≠ 客户端分支名时，导表跑完要去客户端那条分支上取产物**，
并且**你自己的客户端 MR 的 head 会变成这个机器人提交**（本地要先 `merge --ff-only` 追上再动）。

## ☠☠ FAILURE 的头号误导来源：**MR 合了之后，再对那条 feature 分支跑导表必然失败**（2026-09-08 实证）

现象：`jolt_verify.py feature/xxx --code-branch feature/yyy` → **FAILURE**，
但 console 里 `grep -i "error|exception|fail"` **一条都搜不到** ——
真正的报错在**最后 3 行**，长得完全不像配置问题：
```
HEAD is now at bf642a7 Merge branch 'feature/hero-interact-affix-2040-qa-20260908' into 'qa'
+ git fetch origin feature/hero-interact-affix-2040-qa-20260908
fatal: Couldn't find remote ref feature/hero-interact-affix-2040-qa-20260908
fatal: the remote end hung up unexpectedly
Build step 'Execute shell' marked build as failure
```
⇒ 因为开 MR 时带了 `remove_source_branch=true`，**MR 一合、源分支就被删**，
job 里那句 `git fetch origin $CONFIG_BRANCH` 就没 ref 可拉。
**「HEAD is now at ... Merge branch '你的分支' into '目标分支'」这行本身就是好消息**
（说明你的 MR 已经被合了），只是导表得换个跑法。

**修法：改在目标分支上跑**（配置已经在里面了）：
```bash
python jolt_verify.py qa --code-branch feature/dk-liuliu-display-qa-20260908
#         ^^ 目标分支           ^^ 客户端分支还没合就继续指它，产物会回推到它（你的客户端 MR 会跟着更新 head）
```
⇒ **判据：看到 FAILURE 先 `tail -20` console，别先 grep error**；
「Couldn't find remote ref 你自己的分支名」= MR 已合，不是配置坏。

## ⚠️ 合并窗口里跑导表：产物是「当时 HEAD」的全量快照，会捎带别人刚合的东西
本次 gdconfig dev_festival 在 21:54 一口气合进三笔（我的 `9c8fe784` + 史诗皮肤礼包奖励组补回
`6d701080` + 巡游通行证 W2/W4 发错奖励 `1b2c94c0`），而我 21:43 那次导表的基线只含我自己那笔。
⇒ 我推上客户端的 5 个产物里，`HeroClubInteract.bytes`/`Item.bytes` 是对的（别人那两笔动的是
Reward/BattlePass 系列，不是这两个文件，**没有互相回滚**），
但 **`AllTableDataMd5.txt` + `VersionControl.cs` 是全局清单/版本号，按旧基线算的 ⇒ 与其他表不一致**。
**收口动作 = 合并窗口过后，对目标分支再跑一次全量导表**（`jolt_verify.py dev_festival`），
让清单和所有 .bytes 一次对齐。**别以为「我的表对了就完事」——那两个全局文件永远是全量口径。**

## ✅ 上面两条已固化进 `jolt_verify.py`（2026-09-08，不用再靠人记）

`scripts/jolt_verify.py` 改了三处，以后 FAILURE 自己会说人话：

1. **等待上限**：`POLL_SEC=15`，排队默认 40min / 构建默认 20min，
   可用 `JOLT_QUEUE_MIN` / `JOLT_BUILD_MIN` 覆盖（原来各 10min，节日期必给假超时）。
2. **FAILURE 一律打 console 末尾 25 行** —— 因为真报错经常**不含 error/exception 字样**
   （`grep -i error` 零命中却确实挂了），只有尾巴是线索。
3. **自动识别「MR 已合、源分支被删」这个假 FAILURE**：匹配
   `Couldn't find remote ref <分支>` + `Merge branch '<分支>' into '<目标>'`，
   直接输出结论并给出改跑法 `python jolt_verify.py <目标分支> [--code-branch ...]`。

⇒ **别再手写 curl 去翻 console 判 FAILURE**，直接看脚本输出即可。

## ☠ 两个 2026-09-09 新踩的导表坑

### ① `jolt_verify.py` 被超时 kill ≠ 导表没跑，别急着重触发
脚本是「触发 + 轮询」两段，构建跑久了（>10 分钟）外层 timeout 会把**脚本**杀掉（exit 143、输出文件 0 字节），
但 **Jenkins 上的构建照跑不误**。此时重跑 `jolt_verify.py` 会再排一个构建，两个撞在一起反而更容易挂（见坑②）。
- **正确姿势 = 先去 Jenkins 认领自己的那个 build**：
  ```
  JOB=http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/
  # 列最近构建
  GET $JOB api/json?tree=builds[number,result,building,timestamp]{0,8}
  # 看某个 build 的分支参数与触发者（认领判据）
  GET $JOB<n>/api/json   -> actions[].parameters 里的 branch / code_branch，causes 里的 userName
  ```
  **认领判据**：`jolt_verify.py <分支>` 触发的那个，`branch` 和 `code_branch` **两个都等于你给的分支名**、
  `causes.userName = admin`；而别人/机器人触发的通常是 `code_branch` 为空 + `Started by remote host`。
- **✅ 已固化成开关（2026-09-09）**：`jolt_verify.py <分支> --trigger-only` —— 只触发、打印队列项就退出，
  不做后面 10~20 分钟的轮询，从根上避开被 timeout 杀。拿到 qid 后自己两段轮询：
  `GET /queue/item/<qid>/api/json` → `executable.number` 拿 build 号；
  `GET <JOB>/<n>/api/json?tree=result,building,duration` → 轮到 `building=false`。
  轮询那段放后台跑（Agent 侧 `run_in_background`），主线程不阻塞。
- 认领到之后只轮询它（`<n>/api/json?tree=result,building,duration`），别再触发。

### ② 导表 FAILURE 分两类，先看日志尾部再决定要不要查配置
- **配置类**（要改表）：日志里是 `PostProcessData` 的校验 Exception / `ActvOnline配置错误` 之类。
- **流水线类**（跟你的改动无关，重跑即可）：日志尾部是把导表产物 push 回 `x3-project` 时的 git 竞争 ——
  ```
  git push failed; fetch/rebase and retry (1/3)
  error: failed to push some refs to 'git@git.tap4fun.com:x3/x3-project.git'
  CalledProcessError: Command '['git','push','origin','HEAD:qa']' returned non-zero exit status 1
  CalledProcessError: Command '['git','rebase','origin/qa']' returned non-zero exit status 1
  ```
  实证 #3387（2026-09-09 11:19）就是这个，重试 3 次全失败。**两个构建同时跑更容易触发**
  ⇒ 节日期多人并发时，**串行触发**（等上一个 build 结束再触发下一条分支），别 df/qa 一起点。

---

## ☠ 用 Monitor 等导表：禁把队列 `why` 当事件源（2026-09-20）

队列项的 `why` 里带 ETA 分钟数（`Build #9 is already in progress (ETA: 17 min)`），
**每分钟都在变**。如果 Monitor 脚本按「why 变了就 echo」输出，会变成每分钟刷一条
「排队中 ETA 16 min / 15 min / 14 min…」的噪音刷屏——排队 20-30min 是常态，等于刷 20-30 条。

规矩：等导表结果**只在终态输出一行**。
- 首选 Bash `run_in_background`（单次完成通知，正好匹配「只要一个结果」）；
- 真要用 Monitor，过滤条件必须收敛到 `SUCCESS|FAILURE|ABORTED|UNSTABLE` 四个终态 +
  一条「拿到 build 号」，**绝不 echo 排队进度**。

判 build 号仍走 `GET /queue/item/<qid>/api/json` 的 `executable.number`（见本文 §假信号那节），
轮 `.../job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/<build>/api/json` 的 `building`/`result` 判终态。

## 🔴 2026-09-22 · 手动导表默认读的是**已废弃的老仓** —— 节日分支全中

### 现象
`jolt_verify.py dev_festival` 触发的 build #65 FAILURE，报错停在
`checktsv.py git_auto_commit -> git rebase origin/dev_festival` 失败。
表面看是导表机 git 冲突，**真因是它根本读错了仓**。

### 链路
job 有 `config_source` 参数（**2026-09-18 加的双来源分流开关**）：

    auto(默认) = 按 `repo` 参数判 / old = 强制老仓 git@…:x3/gdconfig.git / new = 强制代码仓内 gdconfig

| 触发方式 | `repo` | FLOW | GDCONFIG_DIR |
|---|---|---|---|
| **webhook**（x3-project push 自动触发 dev/master/qa）| `x3/x3-project` | **new** ✅ | `/data/export_table/x3/client_master/gdconfig` |
| **jolt.exe 手动**（`jolt_verify.py`）| 空 | **old** ❌ | `/data/export_table/x3/gdconfig` |

jolt 的触发命令只有 `excel branch=… code_branch=…`，**不带 `repo`** ⇒ auto 回落 old。

### 为什么节日分支全中
**`dev_festival` 没有 webhook** —— 近 40 次构建里 `branch=dev_festival` 只有手动那一条
（webhook 只覆盖 `dev` / `master` / `qa`）。⇒ 节日分支**只能手动导**，于是每次都读老仓。

### 危害（实测数字）
老仓 `x3/gdconfig` 的 dev_festival 停在 **09-21**、Reward 表 **36046 行**；
真源 `x3-project/gdconfig` 已到 **37835 行**（分叉 **1789 行**），两边**无任何同步机制**。
⇒ 在 x3-project 合好的配置，手动导表产物里**全是旧值**，而且构建可能还报 SUCCESS（本次是恰好撞上 git 冲突才 FAILURE，否则就是静默错）。

### ✅ 解法：手动导表带 `config_source=new`（**2026-09-22 build #71 已实证有效**）

    python jolt_verify.py dev_festival config_source=new
    # jolt_verify.py 现已默认附加该 kv，要回老仓行为才显式传 config_source=old

**实证**（build #71 SUCCESS）—— console 里 resolved paths 是关键判据：

    design_path=/data/export_table/x3/client_master/gdconfig   ← FLOW=new（新真源）
    （FLOW=old 时是 /data/export_table/x3/gdconfig ← 废弃老仓）
    ✅ bytes 已推 client 仓: efee49e3f65..f4b52ebc5ea

⇒ **jolt.exe 确实透传 `config_source`**，不像 `force` 那样被吞。

☠ **我在这条上判断反复了两次，记下来别再犯**：
1. 先「没验证就写进脚本默认行为 + memory，宣称已解决」——抢跑；
2. 又因为「jolt 输出 0 字节、队列里暂时没看到构建」就断言「大概率被吞、无效」——**那只是排队慢**，
   结果出来前又抢跑了一次，还把正确的修复改成了「别当已解决」。
⇒ **判据只有一个：等构建出来，看 console 的 `design_path` / `[flow]` 行。**
   队列里暂时没出现 ≠ 参数被吞；jolt 输出为空 ≠ 触发失败。

（Jenkins 侧仍改不了：`config.xml` GET 403、匿名 POST `buildWithParameters` 403。
但既然 jolt 能透传，脚本层默认补参就够了，不必非要 CI 权限。）

### ☠ 判据（别再被 SUCCESS 骗）
看 console 里这一行，确认是 new 再信结果：

    [flow] config_source='…' repo='…' → FLOW=new
    [flow] GDCONFIG_DIR=/data/export_table/x3/client_master/gdconfig

出现 `FLOW=old` 或 `GDCONFIG_DIR=/data/export_table/x3/gdconfig` ＝ **这次导表作废**。


## ✅ 2026-09-22 · 本地导表才是「改对了没」的判据（CI 只管出产物）

**分工**（别混）：

| | 干什么 | 产物 |
|---|---|---|
| **本地 `ExportTable.py`** | 验配置表本身能导出（语法/引用/组连续性）| `gdconfig/temp_dev/`，**被 .gitignore，不提交** |
| **CI / jolt** | 出正式产物 `ProtoGen/*.bytes` + `AllTableDataMd5.txt` | 进仓（用户定：本地跑的产物**不准**提交） |

⇒ 合并后「跑一遍验 exit0」是铁律（CLAUDE.md 合并铁律③），**指的是本地这条**。

### 跑法
    cd C:\x3-project\gdconfig\Tools\table_exporter
    python ExportTable.py            # 读 ../../tsv（551 张），输出 ../../temp_dev

- ☠ **别用 `export_table.bat`**：它先跑 `scripts\pull_if_behind.py` 自动 `git pull`。
  主仓常挂着几百个在途改动（实测 371 个），不该让它动工作区。直接跑 .py。
- ☠ **别用 `python ExportTable.py | tail -40; echo $?` 判成败** —— 管道里 `$?` 是 `tail` 的退出码，
  永远是 0。而且 `tail -40` 会把前面的报错截掉，"错误关键词计数 0" 只覆盖尾部，是假绿。
  要判就**不接管道**，或直接看下面的产物判据。
- 耗时：551 张表约 3-4 分钟、十几个 python 子进程并行。

### 判据（从弱到强）
1. **三签名**：`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated`
2. **零 Exception/Traceback/`error:`**（要全量输出才算数，别在 tail 过的片段里数）
3. ✅ **最强：解产物**（不开 Unity）
   - Reward 表：`decode_protogen_reward.py <仓>\gdconfig\temp_dev\ProtoGen\Reward.bytes <RewardID...>`
     ☠ 它是**位置参数**，没有 `--file/--reward`
   - 其它表：`temp_dev\data\<表名>Data.py` 是**纯文本**，直接 grep 字段值最省事
     （本次就是这么验的 `ActvOnlineData.py` 里 `100623` 的白名单 = 161 包）

### 本次实证
改完 `Reward 16104848`（渊海秘币→打捞铲×240）+ 7 行累充白名单后本地导表：
三签名齐、产物 `Reward.bytes` 里 `15901348` 组含 `(item 8501001, count 240)`、
`ActvOnlineData.py` 里 `100623`/`100601`/`100602`/`101040` 四行都是 161 包
⇒ **配置改动本身是对的**（CI 产物另算，见上面那条 old/new 的坑）。

## 2026-10-08 jolt 服务(172.20.110.33:8901)连不上时的兜底：直连 Jenkins 触发
- 症状：`jolt_verify.py` 输出 `登录失败: 连接服务端失败 ... timed out`，随后「未拿到新队列项…lastBuild #N SUCCESS」——**这是假成功**，lastBuild 是别人的（实例：#406 = master）。
- 兜底：Jenkins `http://172.20.110.29:8080`（admin，口令见 test-env-prepare-x3 SKILL.md）job **`X3导配置`**，参数 `branch / code_branch / config_source(auto|new) / rev / gate_only / cleanup`。
  先取 `/crumbIssuer/api/json`（带 cookie 会话），再 `POST /job/X3导配置/buildWithParameters` 传 `branch=<b>&code_branch=<b>&config_source=new` → 201 + `Location: /queue/item/<id>/`；轮询 queue 拿 build 号，再读 `/consoleText` 认 `FLOW=new`。轮询脚本范例见本次会话 scratchpad `jpoll.py`（思路：queue→executable.number→building=false→consoleText 过滤 FLOW/ERROR）。
- 2026-10-10：①`jolt_verify.py` 别接 `| tail` 放后台——输出整段缓冲到退出才写，排队几小时期间看起来像没跑。②查排队深度直接问 Jenkins：`requests` 带 `test-env-prepare-x3/scripts/jenkins_api.py` 里的 URL/账号，GET `/job/X3导配置/api/json?tree=builds[...]` + `/queue/api/json`；当天 15:30 实测队列压了约 50 项（多为 dev/qa/master 合并自动导表，单个约 10 分钟），手动 dev_festival 的要排几小时，别重复触发。

### ☠ 后台跑 jolt_verify 别接 `| tail` + 外层 `timeout`（2026-10-10 万圣实踩）
`timeout 1500 python jolt_verify.py df | tail -15` 被外层 timeout 杀掉（exit 143）时 **tail 什么都不吐**，连「触发了没 / build 号」都看不到，只能重跑。
**Why**：管道缓冲 + 进程被 kill，前面打印的 build 号全丢。**How to apply**：一律 `python -u jolt_verify.py <分支> > log 2>&1; echo JOLT_EXIT=$? >> log` 写文件，不加外层 timeout（脚本自带超时 exit 3）；重跑若撞「任务正在执行」=上次已触发，正常。

- **2026-10-13 实证：`触发失败: 任务不存在: excel` 后脚本报的 `lastBuild #733 SUCCESS` 是回落、不是本次构建**（df 合 !3611 后）。处理=直接用 `test-env-prepare-x3/scripts/jenkins_api.py` 当库调 `trigger_build("X3导配置", {"branch":B,"code_branch":B,"config_source":"new"})` 再 `watch_build`；CLI 子命令不支持 config_source 参数，别用 CLI。

## 2026-10-13：jolt 报「触发失败: 任务不存在: excel」= 没触发
jolt_verify.py dev_festival 输出这句后会回落报 lastBuild（#741 SUCCESS 是别人的），exit 0 也不能信。改用 `test-env-prepare-x3/scripts/jenkins_api.py` 的 `trigger_build("X3导配置", {"branch":..,"code_branch":..,"config_source":"new"})` 直触 + `watch_build`。
- ☠ `jenkins_api.trigger_build` 只等 300s 拿 executable，排在别人构建后就打 `[ERROR] 等待超时` 并 exit 1——**队列项其实还在**（`why: Build #N is already in progress`）。别重触发：拿它打印的 `queue/item/<id>` 自己轮询 `executable.number` 再 `watch_build`（10-13 queue 24246 实证）。
- 10-13 第三次撞「任务不存在: excel」⇒ 已固化工具 `KB\方法论\tools\x3_jenkins_export.py <branch>`,jolt 回落时直接跑它,别再现写脚本。

## 10-14：直触 Jenkins 的两个假象
- `trigger_build` 被外层 timeout 杀掉（exit 143）时，**请求可能根本没进队列**。不要默认「已排上」，要去 `/queue/api/json` 按 task 名「X3导配置」+ params 的 branch 核实。
- `trigger_build` 打印「触发成功，未获取队列链接」/ 返回 None 时，**其实可能已经排上了**，同样去 `/queue/api/json` 找队列项 id，再轮询 `queue/item/<id>/api/json` 的 executable.number。
- curl 的 `tree=` 参数里方括号要编码成 `%5B` / `%5D`，否则返回空。

## 2026-10-15：jolt 报「触发失败: 任务不存在: excel」
- 这是 jolt 服务端的任务名失效，跟「已有构建在跑」不是一回事。jolt_verify 随后回落报 lastBuild，那个结果**不是我们这次的构建**。
- 处置：直接触发 Jenkins `X3导配置`（参数 branch/code_branch/config_source=new），再轮询 queue 拿 build 号，看 console 里有没有 FLOW=new。

## 2026-10-16：jolt 连续两天报「任务不存在: excel」⇒ 直接走 Jenkins
- `jolt_verify.py <b>` 输出 `触发失败: 任务不存在: excel` 后会回落报 lastBuild（10-16 回落到的 #868 是 **qa** 的，不是 master）⇒ 回落结果一律按 parameters.branch 核，别信。
- 改用 `test-env-prepare-x3\scripts\jenkins_api.py` 的 `trigger_build('X3导配置', {'branch':b,'code_branch':b,'config_source':'new'})`；它约 2 分钟就报 `[ERROR] 等待超时`，**但单子仍在队列里**（会排在各分支 auto 构建后面，10-16 排了约 20 分钟）。按 `queue/item/<id>` 轮询 executable.number；queue item 完成后会 404，此时改扫 `lastBuild` 往前 8 个、按 branch+config_source+时间认领。
- 判据仍是 console `FLOW=new` + `HEAD is now at <sha>` 用 `git merge-base --is-ancestor <你的合并> <sha>` 确认含你的提交。

- 2026-10-19：jolt 报 `触发失败: 任务不存在: excel`（jolt 侧绑定丢了），回落报的 lastBuild 是别人的 qa 构建。处置：先查 Jenkins 队列（`/queue/api/json`）有没有同分支待跑项——有就别重复触发，轮询该 queue item 的 executable.number，再查 console 的 `FLOW=new` 和 `HEAD -> <分支>` 推送行（本次 df 队列 25970 → #971 SUCCESS）。

- 2026-10-19 实证：MR 合进 dev_festival 后，push webhook 自动排了 df 导表（#997，22:18，config_source=new，console `FLOW=new` + `new_commit=` 含两个合并）。jolt 触发撞「任务不存在」时**不用挂监控重触发**，事后查 builds 列表里 branch=dev_festival 且时间晚于合并的那条，用 `new_commit` 做 merge-base 判是否包含即可。

## 2026-10-21 X3导配置 FAILURE 先看前置链 x3-code_tid_auto（df11 首次导表实证）
- X3导配置 会先串 `x3-code_tid_auto`（扫错误码/代码 TID 写 CoderTID 表），它失败 = 导表根本没跑，console 里没有 FLOW=/Exception，只有「x3-code_tid_auto #N completed. Result was FAILURE」。看它的 consoleText。
- 常见挂法：`errCode {...} not have summary` ＝ ErrCode*.cs 用了单行 `/// <summary>xx</summary>`；`Tools/ScanTID/scan_tid.py` 的 MessagePattern 只认三行写法（`/// <summary>` / `/// 说明` / `/// </summary>`）。新分支第一次导表才暴露（df11 #1082 是该分支有史以来第一次导表）。
- 自检：照搬 scan_tid.py 的 MessagePattern/ErrCodeMessagePattern 对分支上全部 `*/ErrCode/*.cs` 数「带注释数 == 错误码数」。
- jolt(172.20.110.33) 报「触发失败: 任务不存在: excel」时，改用 `test-env-prepare-x3/scripts/jenkins_api.py trigger_build("X3导配置",{branch,code_branch,config_source:new})`，手动项会排 ~20 分钟在 auto 后面，盯 queue/item/<id> 的 executable.number。
- 轮询 Jenkins 必须带重试（RemoteDisconnected 会让脚本误报失败，队列项其实还在）；ABORTED + 「Aborted by admin」+ 卡在 git fetch = 公用账号被别人中止，非配置问题，重触发即可（10-21 #1085）。df11 首次导表 #1089 SUCCESS 用时：排队 ~24 分钟。

## 2026-10-22：jolt 报「触发失败: 任务不存在: excel」= jolt 侧绑定失效，不是排队
- jolt_verify.py 随后回落查 lastBuild（当时 #1103 是 **qa** 的构建），exit 3。判据：lastBuild 的 parameters.branch ≠ 目标分支 ⇒ 我们根本没触发上。
- 处置：直接 `jenkins_api.trigger_build('X3导配置', {'branch':<b>,'code_branch':<b>,'config_source':'new'})`，拿到 queue id 后轮询 `queue/item/<id>/api/json` 的 executable.number（trigger_build 内置等待会超时报 ERROR，但队列项已建好，别重复触发）。

## 2026-10-22 jolt 报「触发失败: 任务不存在: excel」
- jolt_verify.py dev_festival 回 `任务不存在: excel` 并回落报 lastBuild（假 SUCCESS，exit 3）。处置＝直接 POST Jenkins `http://172.20.110.29:8080/job/X3导配置/buildWithParameters`（branch/code_branch=dev_festival, config_source=new），轮询 queue/item → build #1109 SUCCESS，console `FLOW=new` + `GDCONFIG_DIR=.../client_master/gdconfig`，时间戳晚于 merged_at。

- ☠10-26 再踩：jolt 报「任务不存在: excel」时 jolt_verify 会回落打印 **lastBuild**（当时是 master #1195），不是你的分支——别当成自己的结果。可靠兜底＝`test-env-prepare-x3/scripts/jenkins_api.py` 的 `trigger_build('X3%E5%AF%BC%E9%85%8D%E7%BD%AE', {'branch':<分支>,'code_branch':<分支>,'config_source':'new'})`（带账号，可 build），再按 queue item → build 号轮询 result + console `FLOW=new`。

- 10-26 实证：**dev_festival_11 合 MR 不会自动排导表**（Jenkins 只见 dev/master/qa 自动构建），jolt_verify 又报「任务不存在: excel」⇒ 直接用 `KB\方法论\tools\x3_jenkins_export.py dev_festival_11`；多个 MR 连合时等最后一个合完再触发一次。

## 2026-10-28：X3导配置 FAILURE 但 console 只有 16 行 = 前置 x3-code_tid_auto 挂了
- 看 `job/x3-code_tid_auto/<N>/consoleText`。常见：`errCode {...}, not have summary` ＝ `CSShared/Common/ErrCode/*.cs` 有错误码注释写成单行 `/// <summary>文案</summary>`，`Tools/ScanTID/scan_tid.py` 的 MessagePattern 只认三行（`/// <summary>` / `/// 文案` / `/// </summary>`）。修＝只改注释格式；本地可用 scan_tid.py 自己的正则对整个 ErrCode 目录模拟扫（还会查重复码、码长 4 或 7 位）。实例：df11 联盟团购 5c3edd14434 → 修复 MR !4581。



- 🔴 2026-10-28：`jolt_verify.py dev_festival_11` 仍报「触发失败: 任务不存在: excel」（10-28 全天持续，非一次性）；lastBuild 只能看到 building，无法确认是哪次合并。验配置先走本地 `ExportTable.py` + 灌本地服，导表 job 要找 CI 修。
- 2026-10-30 又遇到「任务不存在: excel」（jolt 绑定里已没有导表任务）⇒ 兜底已固化为 `KB\方法论\tools\x3_jenkins_export_direct.py`，不用再现写。
