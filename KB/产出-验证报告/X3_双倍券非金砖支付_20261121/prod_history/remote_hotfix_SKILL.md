---
name: x3-svr-hotfix
description: X3 服务器热更全流程(gold 线上为主，beta/dev 亦可)：把 master 的配置表 / Hotfix 代码经 kadmin 释放 + igame ReloadGameServer 热更到 game 服(PlayService)，按需扩到 Map/KVK/Center；试水服灰度 → 10 分钟观察 → 全服，每步 Loki 核验，工具层门禁强制顺序，并完成 Google Sheets 登记与钉钉群结果通知。凡是「热更」相关都用本技能：热更 master 配置/代码到线上或某几个服、gold/beta 热更、ReloadGameServer / ReloadMapServer、释放热更文件、灰度/试水热更、全服 reload、热更没生效 / 核一下热更结果、热更回滚、Center/Map 也要热更、查线上当前跑的是哪个版本(C_prev)、热更前冻结 / 热更后恢复 master 自动构建。不用于：发版/停服维护/重启、主工程(非 Hotfix)代码上线。
---

# x3-svr-hotfix:X3 服务器热更

> 依据 x3-docs《服务器/服务器热更/igame实操.md》+ 多次 gold/beta 全流程实测整理。
> 适用:gold 线上热更(也可用于 beta/dev,差异见 `references/env-setup.md` 附录「环境差异速查」)。

## ⛔ 铁律(先读)

0. **步骤顺序由工具门禁强制,不靠记忆。** 顺序是 build freeze → plan → release(success + oops-recap)→ 试水 reload → verify → observe-gate 跑完 → 全服 reload → verify-all;前置不满足,`hotfix_cli.py` 直接 exit 4 并打印缺什么、怎么补。拿不准就跑 `python hotfix_cli.py state --env gold`。全服门禁完整清单只维护在 `references/steps-5-7-observe-rollout.md` Step 6 一处。
   **「不等用户」≠「不等系统状态」**:铁律 1 说的是中途不等人回复,不是不等前一步跑完。后台跑的 observe-gate 要读到结束输出才算观察期过了(2026-08-14 试水后 4 分 51 秒就全服、跑完全服又重发一次,见隐患 #33/#34,门禁就是为此加的)。

1. **全流程只有一个确认卡点:Step 1 改动范围确认,这次确认同时就是对后续线上操作的授权。** Step 1 汇报必须明说"确认后将自动执行:冻结 master 镜像构建 → 全主机释放 → 试水服 reload → 10 分钟观察 → 全服 reload → 验证收尾 → Google Sheets 登记 → 钉钉群结果通知",用户确认即授权这一串外发操作;之后一路跑完,中途不再问(逐步报告进展,报告不等于等回复)。
   - 为什么只停这一次:Step 1 要问的"gdconfig 侧有无增删列/改列类型"和"Hotfix 改动是否在支持矩阵内",**agent 无法自行验证**(配置 bytes 是 LFS 指针,列级变更 diff 看不出),错放后面拦不住,回滚要重建镜像。后续步骤都有工具兜底:释放不产生生效,试水服由 `reload` 门禁校验活跃度,全服由 observe-gate 三检查点放行(铁律 5)。
   - 为什么要把授权写明:用户或项目规则常把"线上部署 / 发 GM"列为必须确认的操作。把授权并进这唯一一次确认,既满足那类规则,又不在中途打断流程。
   - **范围变更再确认**:试水 verify 报 `生效=EXTRA`(实际载入了 plan 未登记的表 = C_prev 偏晚,这些改动用户没确认过)→ 停下向用户说明多出的表;确认上线用 `plan --amend-tables <表> --amend-reason "<用户确认>"` 补登记(不清进度)再重跑试水 verify,否则停止。这不是新增卡点,是 Step 1 的确认范围被证伪后的补确认。
   - **"异常必停"不受此条影响**:表结构变更、主工程 diff 与用户目标冲突、Hotfix 引用主程序集新增/改签名成员(铁律 3 反方向)、`AllTableDataMd5.txt` 未同步变、verify FAIL、observe-gate ABORT、verify-all CHECK_REQUIRED、GM 挂审批队列、泄漏挂账 —— 一律停下并通知用户,不得自行放行。
   - `verify-all --accept` 同样是放行:它会让结论变成 PASS 并自动解冻 master 构建,而且能豁免未见 Finished、有 FAILED 日志的服,不只是假阳性。**必须先把核实证据给用户、用户确认后才加**,`--accept-reason` 写明结论、证据和谁确认的(如「同主机 2771 载入 24 张;2770 13:44 已载 c2cefdb8;用户 <名字> 确认」)。
2. **GM 返回 errCode=0 ≠ 热更成功**。服务端吞掉所有 reload 异常只写日志:md5 错误、reload 被拒时 GM 照样返回 "reload game server finished"(beta 实测)。**每次 reload 后必须用 `verify` 子命令核日志**,verify PASS 才算成功。
3. **热更只能让「配置 + Hotfix 代码」生效;主工程(非 Hotfix)改动不随热更生效**。Step 1 发现 `server/GameServer/`、`server/ServerCommon/`、`client/Assets/Scripts/CSShared/` 等主工程目录有 diff 时,**不要无差别停止**,先判断用户目标:①目标只是配置/Hotfix 生效 → 说明"这些主工程改动本次不会生效,要等下次发版",确认后继续;②用户期望主工程改动生效 → 停止,必须发版。`CSShared/Common/Version/VersionControl.cs` 的 `TABLE_DATA_VERSION` bump 是每次导表 merge 的固定伴随改动,直接说明即可。
   - **反方向更危险,直接停止**:Hotfix 代码引用了主程序集**新增或改签名**的 public 成员,线上旧主程序集里没有 → 执行到该代码时 JIT 抛 `MissingMethodException`,verify 照样 PASS 拦不住。不适用上面的①。对比基线是 `c-prev` 输出的 `MAIN_BASE`(部署 commit),**不是 C_prev**,因为主程序集只随部署更换。kv 表(如 `ConstCfg`)新增 key 会生成新属性,是高发来源。检查步骤见 `references/steps-0-2-plan-release.md` 第 5a 条。
4. **配置只支持改值/增行/删行;新增列/删除列/改列类型不可热更**。发现表结构变更(gdconfig 侧确认)→ 停止,走发版。
   - **新增列后首次改该列的值**:虽属纯改值,但必须先确认列结构和读该列的代码已随之前的发版/热更上线 —— Loki 扫目标服近期有无 `MissingMethod`/`MissingField` 类报错,零命中才继续,否则改值热更等于空转。
5. **灰度铁律(运维规范)**:①先热更**一新一老两个**活跃度达标的试水服(都要近 1h 登录≥50;新服 = 近 1h 新号≥10 的导量服,验新号建号路径;老服 = 其余,验存量玩家路径 —— 2026-11-17 只试水老服,观察期 0 新号全过,全服后导量服每个新号建号 NRE,见 troubleshooting #56。两个服一次 `reload --servers <老服>,<新服>`,verify / observe-gate 同样传两个;`reload` 门禁在 gold 标准流程下自动校验,不达标 exit 4,用 `canary` 选服)②热更后 `observe-gate` 在**第 1、5、10 分钟各查一次报错** ③三个检查点全过 → 第 10 分钟**不问用户,自动热更全服**;**任一检查点出现 error 级异常 → 立即停止并通知用户**。绝不跳过试水/观察期。
   ⚠ **灰度只体现在 reload(GM)这一层,不体现在 release**:产物在 Step 2 **一次性释放到全部主机**,放在主机上不会自己生效,生效只由 reload 触发 —— "试水 vs 全服"的区别只是 GM 作用域(`--servers <试水服>` vs `--all-server`)。代价是释放后风险窗口覆盖全部主机(见 Step 2),这是已接受的权衡。
6. **默认作用域:只热更 game 服(PlayService)**。用户说"热更 xx 服 / 热更线上"而没点明服务类型时,**只做 PlayService,不碰 MapService / CenterService,也不要为此提问**,在 Step 1 汇报和收尾汇报里各加一句提醒:
   > 本次按默认只热更 game 服(PlayService),未动 Map / Center。若改动涉及跨服玩法(Center)或地图逻辑(Map),需要一并热更请明说。
   仅在以下情形扩到 Map/Center:①用户**明确**要求;②Step 1 diff 落在会进 Center/Map 程序集的路径且**用户已表达期望该改动生效** —— 此时在提醒里点名"这部分改动只更 game 服不会生效",由用户决定是否加做(见 `references/multi-service.md`)。
7. **每次 release 后必须 `oops-recap` 通过(跨主机产物一致性)**。出过"部分容器拿到新产物、部分没拿到"的线上事故,而每台主机的 md5 自校验都会通过,看不到跨主机差异。
   - oops-recap 读 ansible 输出里每台主机的 PLAY RECAP,关键 TASK「从镜像解压」的 changed 数必须等于目标主机数;通过才在 release 记录落 `recap_ok_ts`,全服门禁没有它就拒绝;playbook 未跑完判 `[PENDING]`,不是 OK。
   - 唯一例外:`X3_OOPS_COOKIE` 缺席,且 Step 0 用户已明确选择"缺席继续"(`plan --degraded-ack X3_OOPS_COOKIE`)。代偿是 gold 强制 md5 + `verify-all` 逐服覆盖率,最终汇报里注明。**agent 不得自行默认跳过**(问法见 `references/env-setup.md` 降级模式)。
8. **gold 且 `--image-tag master` 时,Step 1 确认后先冻结镜像构建,release 前不能放开。** master 是覆盖式 tag,确认到释放之间任何一次成功构建都会让释放的内容变成用户没确认过的东西。`build freeze --apply` 先等 master 导表（X3导配置）结束、再关闭 kadmin 自动触发、等在途构建、确认 tag 当前指向的成功构建;`release --apply` 提交前核对冻结仍成立,不满足 exit 4。`verify-all` PASS(定向热更为 observe-gate PASS)时自动恢复,并补触发冻结期间被拦的推送。
   - **dev / beta 不强制**:它们平时用 `dev` 等 tag,不受构建门禁管;偶尔发 master 时,release 的 tag == plan.head 核对和释放后的漂移检查已能拦住镜像被换。冻结会让全组的 master / master_bugfix 推送都不出镜像,为测试环境不值得。dev/beta 主动 `build freeze` 了,release 照样核对,收尾照样自动恢复。
   - 实现与冻结记录和 `x3-svr-deploy` 共用(`../x3-svr-deploy/scripts/build_gate.py`):开关全局只有一个,deploy 正冻结时热更收尾不会把它打开。
   - 与部署不同:最后一个 master 构建失败不中断,认 tag 实际指向的最近一个成功构建并列出失败的构建。master 坏着时热更也要能做。
   - 工具关不掉 / 打不开开关时会打印「⚠⚠ 需要操作人手工…」,**原样转告用户**,等用户在 kadmin 页面拨完再重跑。

9. **发布留痕是收尾必做项**：Step 1 确认时一并展示登记内容与钉钉模板、确认操作人；确认后预登记 Google Sheets，验证结束后更新实际结果并发送钉钉群消息。登记用同一发布文档下的独立页签 `X3_服务器热更`，客户端 `X3_2026` / Revision / 回退log 不写服务端记录。Kadmin 的「代码Md5」自动通知只证明产物释放，不能代替本轮热更结果通知。只有表格回读一致、机器人返回 `errcode=0` 才算这两步完成；失败/中止/回滚同样记录实际状态，不报成功。具体字段、命令、重试与回执见 [references/release-trace.md](references/release-trace.md)。

## 核心机制(一页纸)

```text
x3 仓库 master(配置 bytes 在 client/Assets/Res/Config/ProtoGen/,git LFS;
                 Hotfix 源码在 server/*.Hotfix/ + client/Assets/Scripts/CSSharedHotfix/)
  │ kadmin dev-inner 工作流「Dockerfile-构建服务器镜像-Release」(srcTarget=master)
  ▼
服务器镜像 tag=master(线上全部应用跑此 tag;tag 可变,每次构建覆盖)
  │ 镜像内含:Assets(配置bytes)+ Hotfix/Release/*.dll + *.md5.json + HotfixMD5.txt + notify.sh
  │ kadmin dev-inner 工作流「x3-hotupdate-flow」(release_hotfix_files 任务)
  ▼
全部 PlayService 主机 /data/x3/reload/Resource(按主机释放,同主机所有服共享;标准流程一次释放到位)
  │ 同时 notify.sh 向钉钉群发「Kadmin代码Md5」通知(Game/Map/Center 三份 md5，仅为释放通知)
  │ igame GM: ReloadGameServer [script_md5]
  ▼
容器内 CopyFiles(reload目录→工作目录) → ValidateHotfixAssembly(gold 强制 md5 校验)
  → ReloadTable(按 AllTableDataMd5.txt 差异重载 N 张表) → ReloadScript(换 Hotfix DLL)
  → Reload Finished(usedTime 必须 <3000ms) → 60s 内旧程序集卸载(reload[N] success/FAILED)
```

- **script_md5** 只算 Hotfix 源码(`server/*Server.Hotfix/` 工程目录,含经 symlink 链入的 `CSSharedHotfix`),配置不参与。改 `CSSharedHotfix/Game` 只变 Game md5;改 `CSSharedHotfix/Common` 会让 Game/Map/Center 三份一起变。Linux 构建先重写源码再算 md5,本地无法离线复算,取值走 Step 3(构建日志路径 A 优先)。口径细节见 `references/steps-3-4-md5-canary.md`「script_md5 口径」。
- **只改配置不改 Hotfix 代码时,script_md5 与上一版完全相同是预期**(dll_md5 每次构建都变,但 reload 校验只看 script_md5),配置经 ReloadTable 差异生效。
- 配置生效 ≠ 玩家立刻可见:生效时机由具体逻辑决定(如升级消耗在下次升级时生效),热更前找对应程序确认。

## 使用方式(按顺序读,按需加载)

**门禁唯一真相源是工具输出,不是本文档。** 拿不准时先跑:

```bash
cd <skill目录>/scripts
python hotfix_cli.py state --env gold   # 现在能不能全服、缺哪一步
```

### 步骤导航(Step 1 是全流程唯一确认卡点，含登记内容与群通知授权)

| Step | 做什么 | 读哪个 | 关键命令 |
| --- | --- | --- | --- |
| 0 | 环境自检 + 预检，核留痕通道(只读) | `references/env-setup.md` | `check-env` / `state` / `apps` / `build-info` / `record-release.py --check` |
| 1 | 改动范围、登记内容与通知模板确认 + 授权,**用户确认后才继续**,冻结构建、登记 `plan` 并预填服务器记录 | `references/steps-0-2-plan-release.md` + `references/release-trace.md` | `c-prev` → `build freeze --apply` → `plan --base C_prev --head C_new` → `record-release.py --file <记录.json> --apply` |
| 2 | 全主机释放(一次到位 `--servers all`,不等用户) | 同上 | `release --servers all --apply` + `oops-recap` |
| 3 | 取 script_md5(路径 A 构建日志 > B 沿用 > C probe) | `references/steps-3-4-md5-canary.md` | `task-log --grep "md5-info"` / `last-md5` / `probe-md5` |
| 4 | 选一新一老两个试水服 → 试水 reload(门禁校验活跃度与一新一老)→ `verify` | 同上 | `canary` / `reload` / `verify` |
| 5 | 观察期哨兵(第 1/5/10 分钟,后台跑完再往下;含玩家初始化异常硬检,观察期须有≥3 个新号) | `references/steps-5-7-observe-rollout.md` | `observe-gate --reload-epoch <试水时刻>` |
| 6 | 全服 reload(observe PASS 后自动执行)+ `verify-all` | 同上 | `reload --all-server` / `verify-all` |
| 7 | 收尾观察 + 收尾复盘(有返工信号才出候选清单;顺畅则一句「本轮无沉淀候选」) | `references/steps-5-7-observe-rollout.md` | `newplayer-check` / `watch-errors` / `state`(各步耗时) |
| 8 | Google Sheets 更新实际结果并回读 | `references/release-trace.md` | `record-release.py --file <记录.json> --apply` |
| 9 | 钉钉群结果通知并保存回执 | 同上 | DLC 的 `notify-dlc.js --title <服务器标题>` 预览 → `--send` |

### 上一轮没跑完(state 有残留)

先 `state --env <env>` 看停在哪一步,对照 `build-info` 看 master 最新成功构建,再按下表处置:

| 残留状态 | 处置 |
| --- | --- |
| master 已有新构建且要纳入(如带着上一轮 ABORT 的修复) | 作废上一轮,从 Step 1 重来(c-prev → freeze → plan);新 plan 会清掉旧的 release / 试水 / 观察记录。上一轮试水服的 reload 已自动登记,c-prev 会把它列为偏离服 |
| head 没变,observe-gate 只是被打断(会话断了、没读到结束输出) | 续跑 `observe-gate --reload-epoch <原试水 epoch>`,不重新试水 |
| head 没变,observe ABORT | 看 `state.<env>.observe.hits` 定性(infra 挂账 / 业务;重新 plan 后旧轮摘要在顶层 `_round_history`,`state` 首行也会显示上一轮结论);与本次改动相关 → 回滚或修复后另起一轮;确属无关的既有问题 → 用户确认后 `--force` 继续 |
| release 已 success,但要纳入更新的构建 | 必须重新 plan + release:主机上是旧产物,只 reload 会 tables=0 或 md5 not match |
| 全服已做,verify-all CHECK_REQUIRED | 按 troubleshooting #50 核实,把证据给用户;假阳性经用户确认后 `verify-all --accept`;真漏释放按 #24 补 `release --servers all` 后重跑 verify-all。两种都是 PASS 时自动解冻 |
| 本轮放弃,但构建冻结还在(state 显示持有者 `hotfix:<env>`) | `build thaw --env <env> --apply` |

### 按需加载(默认不读)

- 环境变量缺失、网关/Loki 认不清、gold/beta/dev 差异 → `references/env-setup.md`(附录含环境差异速查)。
- 用户明确要求更 Center/Map,或 Step 1 发现 Center/Map 有 diff 且用户确认要生效 → `references/multi-service.md`(工具:`reload --service {Center,Map,Kvk}` 默认 dry-run + `verify-svc`)。默认只热更 PlayService(铁律 6),不要自行扩范围。
- 用户明确只要热更某几个服、不做全服 → `references/steps-5-7-observe-rollout.md`「定向热更」。
- 本机 curl 不支持 wss、`task-log` 被拒绝 → 先 `winget install --id cURL.cURL --exact --scope user`;装不了再走 `references/task-log-browser.md`。
- `X3_KADMIN_WEB_TOKEN` 过期/未设/24h 内到期、`task-log` 报 401 → 直接跑 `refresh-kadmin-token`(拉起专用 profile 浏览器自动取 token 写 `.env`,首次需用户登录一次 Google),不必让用户 F12。
- 任何报错、not match、覆盖率异常、"和预期不一样" → `references/troubleshooting.md`(隐性问题 #1-55)。

- 登记 / 通知（Step 0、1、8、9 必读），或热更中止后补留痕 → [references/release-trace.md](references/release-trace.md)。

### 工具脚本与测试

- 热更操作唯一入口:`scripts/hotfix_cli.py`(python3,HTTP 全走 curl,凭据经 `curl -K -` 走 stdin,不出现在进程命令行)。`python hotfix_cli.py --help` 列出全部子命令。
- 发布表辅助入口：`scripts/record-release.py`（默认只预览，`--apply` 写入并回读；复用 DLC 的 Sheets 凭据，按批次号更新同一行）。不修改热更门禁状态。
- 改过发布登记后跑：`python scripts/test_release_trace.py`（离线 stub，不读 OAuth、不写实表）。
- 改过门禁逻辑后必跑:`scripts/test_gate.py`、`scripts/test_effect_replay.py`。
- 改过构建冻结接入(`build` 子命令、release 构建门禁、verify-all / observe-gate 自动恢复)或 `x3-svr-deploy/scripts/build_gate.py` 后必跑:`scripts/test_build_freeze.py`,以及 deploy 的 `scripts/test_gate.py`。
- 改过 curl 探测(`_find_wss_curl` / `_wss_curl_candidates`)或 `task-log` 后必跑:`scripts/test_wss_curl.py`。
- 改过 `refresh-kadmin-token`(选浏览器 / CDP / `_write_env_key`)后必跑:`scripts/test_kadmin_refresh.py`。
- 改过结果判读(`loki_query` / `reload` 派发判定、试水活跃度门禁与单服 reload 自动登记 / `verify-all` 含 `--accept` 与缺表服上下文 / `oops-recap` / `observe-gate` 采集与 ABORT 落原因 / `canary` 排除(自动读 c-prev 名单 + `--exclude`) / `last-md5` / 凭据 exp / `curl_json` 参数与只读重试 / `check-env` oops 探测)后必跑:`scripts/test_readout.py`;改过 `c-prev`(含 `note-reload` 归因)/ verify EXTRA / `plan --amend-tables` / release tag 核对后必跑:`scripts/test_cprev.py`。全部离线 stub。
- 改过 `reload --service` / `verify-svc` / `release`·`oops-recap` 的 `--type` 分 key(`state.<env>.svc.<Type>`)后必跑:`scripts/test_svc.py`;改过 `c-prev` 末尾「各服务版本对照」跑 `scripts/test_cprev.py`。
- 日志查询工具未装时参考 `server/x3-logcli/SKILL.md`。
