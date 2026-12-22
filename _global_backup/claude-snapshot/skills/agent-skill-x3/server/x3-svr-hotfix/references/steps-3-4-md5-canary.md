# Step 3-4：取 script_md5 / 试水服 reload

> 所属 skill：`server/x3-svr-hotfix`，主文件见 `../SKILL.md`。
> 何时读本文件：取 md5（路径 A/B/C 决策）、选试水服、试水 reload + verify 时。
> 门禁唯一真相源是 `hotfix_cli.py state --env <env>` 的输出，本文只讲操作，不复述门禁判定细节。

### script_md5 口径(判断"这次 md5 会不会变"时读)

- 口径 = 各 `*Server.Hotfix` **工程目录**下全部 `.cs`/`.csproj`(md5 walk,exclude `bin`/`obj`/`Properties`)。该目录下有 `server/MakeLink.py` 建的 symlink(不进 git),md5 计算用 `os.walk(..., followlinks=True)`,所以链进来的 `CSSharedHotfix` 改动会计入 —— 只看 `git ls-tree` 或 csproj 文本会误判。
- 链接关系:`CSSharedHotfix/Common` 链进 Game/Map/Center **全部三个** Hotfix 工程;`CSSharedHotfix/Game`、`/Map`、`/Center` 分别只链进对应工程。实证:仅改 `CSSharedHotfix/Game/` 一文件 → Game md5 变、Map/Center 不变;gold 2026-10-09 构建 395404 唯一改动是 `CSSharedHotfix/Common/Utils/MechaUtils.cs` → Map/Center md5 都变了。
- `client/Assets/Scripts/CSShared`(非 Hotfix)链进的是 `GameServer.csproj` 等主工程,**不影响任何 script_md5**。
- Linux 构建先经 AwaitRewriteTask 重写源码再算 md5(`AllBuild.csproj:29-35`,`Condition CPlatform=='Linux'`),**本地无法离线复算**。构建日志里的 `[md5-info]`(2026-09-04 起,`commit 86e9af1006f`)与产物 `*.Hotfix.md5.json` 出自同一次 `gen_md5_info` 调用,不受重写影响,也不依赖钉钉/主机 —— 这就是路径 A。

### Step 3 取 script_md5(三条路径,按优先级从上往下试)

**先读这段:md5 校验的作用已经变了。** 2026-09-04 起构建脚本把 md5 打进构建日志(`commit 86e9af1006f`),于是能拿到**独立于主机**的期望值。这让 md5 校验从"摆设"恢复成一道真检查:某台主机若没释放到位,传入构建期 md5 会让它报 `not match` 而 reload 被拒(canceled,不动内存),**主动暴露释放缺失**。另外原有作用不变:非空传参能触发 `dll_md5` gate(校验 dll 文件与 md5.json 一致,防 CopyFiles 半拷坏文件)。

**旧结论"md5 意义很弱"错在哪**:当时唯一的取值方式是 `probe-md5`——从主机读真值、再传回同一台主机校验,是同义反复,**永远通过**。校验失效的根因是**喂给它的值来源错了**,不是机制不行(隐患#27 已按此改写)。

⚠ **但这不替代 `oops-recap`,铁律 7 不变。** 两者是时机与机制都不同的两道检查,**互补而非替代**:

| | `oops-recap` | 构建期 md5 校验 |
| --- | --- | --- |
| 时机 | 释放完成那一刻 | reload 时 |
| 机制 | 读 ansible 逐主机 PLAY RECAP | 该主机产物与期望值比对 |
| 查得出 | 主机没执行 / 不可达 | 主机执行了但产物是旧版 |
| 覆盖面 | 全部目标主机,一次看完 | 只覆盖本次 reload 涉及的主机 |

`oops-recap` 仍是释放后的**强制**步骤,不因本路径而免除。

---

**路径 A(主):从 kadmin 构建日志取**(0 GM,独立于主机的基准)

```bash
# 1. 找本次镜像构建:srcTarget=master、status=success,commit 应等于 C_new
python hotfix_cli.py build-info --limit 5

# 2. 从该次构建日志取三份 md5
python hotfix_cli.py task-log --history-id <上一步的 historyId> --grep "md5-info"
```

输出形如(gold 构建 389535 实测):

```text
[md5-info] CenterServer.Hotfix {"script_md5": "589eee89cc49435f34535cb9b7926d77", ...}
[md5-info] MapServer.Hotfix    {"script_md5": "d32de1292bc5fa6828a37d5f224631f2", ...}
[md5-info] GameServer.Hotfix   {"script_md5": "3810478cf19afb6be97b2d5e65326840", ...}
```

**取 `GameServer.Hotfix` 那条的 `script_md5`**(PlayService 用;Map/Center 各取各的,**不能混用**,混用报 `not match`)。

取不到时**直接走路径 B/C,这是预期不是故障**,不要当成障碍去排查。常见原因:

- 目标构建早于 `commit 86e9af1006f`(该 commit 才加的 print)
- 缺 `X3_KADMIN_WEB_TOKEN` 或已过期 → 先跑 `refresh-kadmin-token` 自动续期(见 `references/env-setup.md`「kadmin token 自动续期」),续不上才转 B/C
- 本机 curl 不支持 wss → `winget install --id cURL.cURL --exact --scope user` 后重跑;装不了再改走`references/task-log-browser.md`
- 输出带 `[warn] 日志可能没收完` → 是 `--timeout` 不够(完整构建日志实测约 72s,默认 150),加大后重试;**这种零命中不是真阴性**,不要据此转路径 B/C。该提示的前提是「服务端推完日志后主动断开,curl exit 0」(2026-09-24 实测构建 394063:推完耗时 17s~72s 不等)。若将来**每次**都等满 `--timeout` 且报这条 warn,先怀疑服务端不再主动断开,而不是一味加大超时

---

**路径 B(备):零 Hotfix diff → 沿用上一次成功 reload 的 md5**(0 GM 开销)

```bash
MD5=$(python hotfix_cli.py last-md5 --env gold | tail -1)   # 只读;失败 exit 1 → 改走 A/C
```

`last-md5` 从 igame GM 历史里由新到旧取 `ReloadGameServer` 记录,**每条都到 Loki 核**:提交后 15 分钟内有 `Reload Start scriptMd5=<md5>` 且零 `not match <md5>` 才采用。不能只看 igame status:md5 错时 GM 照样是 4/5(铁律 2),全服因审核服拒收常是 5(隐患 #22),1/2/7 是未派发。

判据是 Step 1 的 diff:Hotfix 相关目录(`server/*.Hotfix/` + `client/Assets/Scripts/CSSharedHotfix/`)零 diff → md5 相同,直接沿用。

⚠ **diff 基线必须是"上次成功 reload 实际用的镜像 commit",且极易认错**(已有翻车实例):①上次 reload 时刻前可能有多次间隔仅几分钟的构建,实际拉到的未必是"时刻前最后一次";②git log 的 author date ≠ merge 进 master 时间,按时间排提交定基线会漏(MR 晚合入的改动 author date 显示很早);③本次 release 与查 build-info 之间还可能插入新构建(master tag 漂移,隐患#11),真实上机产物又变。**基线认不准(候选构建间有 Hotfix diff)时,别赌——直接走 probe-md5**;或接受"沿用失败→verify 抓 `not match A B` 的 B 程序提取→重发"(失败 reload 无害 canceled,总 GM 数与 probe 相同)。

**判定"能否沿用"的可执行做法**(别凭感觉认基线):把最近若干次 success 构建的 commit 逐个对 `C_new` 比一遍 Hotfix diff,列成表。只要**任一候选**非 0,就说明"服上实际跑的是哪个镜像"会改变 md5 —— 直接 probe-md5,不赌:

```bash
for A in <build-info 里最近 5 次 success 的 commit>; do
  echo -n "$A -> "
  git -C <x3仓库> diff --name-only $A..<C_new> -- \
    server/GameServer.Hotfix server/MapServer.Hotfix server/CenterServer.Hotfix \
    client/Assets/Scripts/CSSharedHotfix | wc -l
done
```

- 全部为 0 → 沿用安全(**与服上跑哪一版无关**,这才是能放心沿用的充分条件)
- 出现非 0 → 走下面的 probe-md5

**路径 C(备):Hotfix 有 diff → probe-md5 拿本次真实 md5**(1 GM 开销)

```bash
MD5=$(python hotfix_cli.py probe-md5 --env gold --server <试水服> | tail -1)
```

内部:发一次 fake_md5="md5test" 的 ReloadGameServer 到试水服 → Loki 抓 `script md5 not match md5test <真实32位hex>` → 输出真实 md5。副作用仅试水服 CopyFiles、dll 未加载,内存未动。

⚠ **本路径的固有局限**:它读的是**主机磁盘上的产物**,再拿这个值去校验同一台主机 —— 同义反复,**永远通过**,因此**查不出"该主机产物是旧版"**。路径 A 可用时一律优先 A;走本路径时,跨主机一致性完全依赖 `oops-recap`。

**为什么"沿用+失败重探"不好**(仅在路径 A 不可用、需要在 B/C 之间选时才相关):如果直接用上次 md5 但 Hotfix 有 diff,reload 校验失败(canceled),要从失败日志抓真实 md5 再重跑一次 reload——**2 次 GM**。所以 Step 1 diff 结论准的话,零 diff 走沿用(0 探测)、有 diff 直接 probe(1 探测),都比"盲试+失败重探"省 GM。**路径 A 可用时这个取舍不存在**:构建日志直接给出真值,0 GM 且无需判定基线。

**辅助**:用户手边有钉钉通知时可 `parse-notify` 交叉验证,但通知链路不可靠(实测发生过不达/旧 commit),不作为独立信息源。

### Step 4 选定并热更试水服(不设确认卡点)

**先按及格线选服**(灰度铁律①):试水服必须有真实流量,10 分钟观察期才有足够行为日志暴露异常。

```bash
python hotfix_cli.py canary --env gold                     # 查活跃度,推荐试水服(默认 2300 若达标)
python hotfix_cli.py canary --env gold --server <你选的服>  # 校验指定服是否达标(未达标 exit2 拦截)
python hotfix_cli.py canary --env gold --list              # 看全部合格候选服
python hotfix_cli.py canary --env gold --exclude 2770,2860 # 在自动排除之外追加(被排除的服作 --server 直接 exit 2)
```

**试水服一新一老两个**(2026-11-17 起,用户定;troubleshooting #56):两个都要近 1h 登录 ≥50(运维定;`canary --threshold` 只影响选服展示)。**新服** = 近 1h 新号注册 ≥10 的服(当前导量服),验新号建号路径;**老服** = 其余,验存量玩家路径。`canary` 推荐「老服默认 2300(不达标取老服池中位活跃度)+ 新号最多的新服」,输出形如 `推荐试水服: 2300,3140`;`canary --server <老服>,<新服>` 校验组合,缺新服或缺老服都 exit 2。没有新服时 `canary` 不自动推荐,向用户说明后由用户决定(指定试水服 + `reload --force --force-reason`)。**c-prev 偏离的服只能当新服**(用户 2026-11-17 定):导量服常因开服较晚、起在更新的镜像上而被 c-prev 判为版本偏离,`canary` 照样可以选它当新服(输出会注明);它的 `verify` 表级对账(缺表 / 多表)只提示不拦,Reload Finished、md5、usedTime、Hotfix dll、卸载照样严格,合并记录的「生效」以老服为准。偏离服不能当老服;`--exclude` 和审核服一律不能当试水服。之后 `reload --servers <老服>,<新服>` 一次提交,`verify --server <老服>,<新服>` 逐服核并写一条合并记录(任一服 FAIL 即 FAIL),`observe-gate --server <老服>,<新服>` 两服合并查报错;用户若在 Step 1 指定了试水服则用指定的。**`canary` 默认读 `c-prev` 落 state 的偏离名单自动排除**(`state.<env>.cprev_exclude`,偏离服 >10 台也不会因 CHECK 行截断而漏排除 —— troubleshooting #53 那条同源),`--exclude` 只在它之外追加;名单超保鲜期会提示重跑 `c-prev`,但仍按旧名单排除。**gold 标准流程(release=all)下 `reload` 门禁会按同一及格线再核一次**,不达标 exit 4 —— 换服并说明;Loki 查询失败同样 exit 4,先重试,`canary` 刚确认过达标可向用户说明后 `--force`,不必问(定向热更不按试水服要求)。**报告选定的试水服及其活跃度后直接往下做**,不等用户回复 —— 及格线由 `canary` 强制校验,人工再确认一遍没有新增信息。取 md5、reload、verify:

```bash
# 按 Step 3 决策树取 md5(优先级从上往下):
#   路径A(主) 构建日志 → task-log --history-id <构建id> --grep "md5-info",取 GameServer.Hotfix 那条(0 GM)
#   路径B(备) 零 Hotfix diff → MD5=$(python hotfix_cli.py last-md5 --env gold | tail -1)(0 GM 开销)
#   路径C(备) Hotfix 有 diff → MD5=$(python hotfix_cli.py probe-md5 --env gold --server <老服> | tail -1)  (1 GM,探一个服即可)
python hotfix_cli.py reload --env gold --servers <老服>,<新服> --md5 $MD5 --remark "<目的,审批人可见>"
python hotfix_cli.py verify --env gold --server <老服>,<新服> --md5 $MD5 --since 300
# 60~90 秒后若 unload 还是 None,加大 --since 复查卸载结果
```

- **`probe-md5` 和试水 `reload` 都有门禁**:release 未 success(或提交早于本轮 plan)会直接 exit 4 拒绝;gold 标准流程下试水 `reload` 还核试水服活跃度。probe 尤其要拦 —— 它读的是**主机磁盘上的产物**,释放没完成就 probe,拿到的是上一版 md5,拿它去 reload 反而"校验通过",于是热更了个寂寞(0 tables)。
- **`reload` 会把试水时刻记进状态文件**,输出里的 `epoch=<数字>` 直接用于下一步 `observe-gate --reload-epoch`,不用自己 `date +%s`。
- **`verify` 现在做表级生效校验**(不再依赖 `--expect-tables` 这种要人记得加的开关):拿 plan 登记的表清单,对试水服日志里的 `ReloadAllLoadedCfgByFilenames: A.bytes,B.bytes,...` 逐张核。结果打印在 `生效=OK/MISSING/PARTIAL/UNKNOWN/EXTRA`:
  - `生效=MISSING` → **本次改动根本没载进去**,exit 2,全服门禁也会拦死。查:产物没释放到该主机 / 配置没进这次镜像 / Step 1 基线取错。
  - `生效=PARTIAL` → 混配热更:配置表已全部载入,但未见 `LoadHotfixAssembly load success`(Hotfix 代码部分未确认已换),同样 exit 2 并拦全服。
  - 纯 Hotfix 热更(plan 里 0 张表)→ 改看 `LoadHotfixAssembly: load success`,此时 0 tables 属预期;未见 dll load 则 `生效=UNKNOWN`,同样 exit 2 fail-fast(若 dll 行只是来得晚,加大 `--since` 复查即可)。服务端 2026-11-19 部署的 `c44b9555b12` 起这行日志由 `TryLoadHotfixAssembly` 改名为 `LoadHotfixAssembly`,工具按子串 `LoadHotfixAssembly` 匹配,新旧两种都认;手工查 Loki 时同样搜 `LoadHotfixAssembly`。
  - `生效=EXTRA` → 试水服**实际载入了 plan 未登记的表**(C_prev 偏晚,这些改动没经 Step 1 确认),exit 2 并拦全服。09-24 实测:plan 22 张、试水载入 23 张,多出的 UnionResearchCfg 来自 C_prev 取晚了的那段 diff。处置:停下向用户说明多出的表(`git log C_prev_真实..C_prev_登记 -- <表>` 找来源),用户确认上线 → `plan --amend-tables <表> --amend-reason "..."` 补登记(保留全部进度)后用原 `--reload-epoch` 重跑 verify;不同意 → 停止。只在试水阶段判,全服后多载只作 note。
  - 同一轮里该服此前已载过的表会被记住,所以全服阶段再 verify 试水服显示 0 tables 也**不会**误报。

**提交后按实际返回状态分两条路径**。gold GM 带审批机制,是否需要人工审批**取决于执行账号的权限,不要预设**(不同账号、单服 vs 全服 `allServer=true` 都可能不同)——一律以本次提交返回的 status 为准。

⚠ **`7` 只表示"已提交、尚未派发",它是不是"在等人审批"取决于执行账号对该操作有没有权限,不能凭 status 值本身判断**:

- **账号有该操作权限**:7 是瞬时态,几十秒内**自行**转 `5` 并派发,无人介入。
- **账号无该操作权限**:7 就是待审批挂起,**必须有权限的人在 igame 后台批准**才会转 `5` 派发。

所以正确判法:**提交后轮询 30-60 秒,Loki 优先** —— `reload` 已内置:每 10s 查一次 detail,同时查 Loki 有没有 `scriptMd5=<本次md5>` 的 `Reload Start`;detail 有 `executeTime`(未派发时为 0),或 Loki 已见 Reload Start,即判已派发(单服默认等 30s、全服 90s,`--wait` 可调)。**detail 的 status 本身不算派发证据**(执行后是 bool、未派发是 None,全服派发中和无权限挂审批都可能是 7);时限内都没有才 exit 3 报挂审批。全服逐批派发,detail 在全部服跑完前常是 `status=None/7`、`executeTime` 空(09-11 status=7、09-24 status=None,当时 Loki 都已有十几二十个服在 reload)—— 只看 status 会白等一场去找人审批。

- **直接派发**(账号有执行权限,igame 审批流自审通过,GM 秒级派发):reload 命令正常打印 returnInfo → 直接跑 verify,继续往下。
- **挂审批队列**(`--wait` 时限内 detail 无 executeTime **且** Loki 零 Reload Start,reload 命令 exit 3):告知用户**"该找有权限的人审批了"**(报 gm_id),然后等待;审批通过派发后,用 `verify --reload-epoch <实际执行时刻> --since 120` 事后核查。**放弃的提交必须撤回**(`POST /ark/gm-operate/recall/{id}`),避免他人误审批触发计划外 reload。调试试参数时勿用真实提交(每次都会入审批队列堆积)。

verify 逐项断言(全部来自 beta-330 实测日志特征):

- `** Reload Start`(scriptMd5 匹配、reloadTest=False)→ GM 送达
- `** CopyFiles finished`(实测 339ms~2.8s)
- `** ValidateHotfixAssembly finished` → md5 对
- `** ReloadTable finished, N tables reloaded` → **判读规则:ReloadTable 拿「该服已加载的表」与「释放产物」逐表比 md5 差异,不是与 plan 登记的 `C_prev` 比**。C_prev 正确(= 该服实际跑的版本,`c-prev` 推导)时 N 应等于 plan 的表数;**N 大于 plan = C_prev 偏晚**,表级校验会报 `生效=EXTRA`(见上)。**N=0** = 配置没进镜像 / 该服已是此版本 / 表内容 md5 未变 → 停下来查。`--expect-tables` 只当"≥1"的下限用,数字判读以表级 `生效=` 为准
- `** Reload Finished, usedTime: X ms` → X>3000 服务端记 error(STW 过长)
  - usedTime 超标或卸载 FAILED 时 verify 结果为 `PASS_WITH_WARNINGS`(exit 0)。全服门禁对两者区别对待:**仅 usedTime 超标放行**(STW 一次性代价,汇报里说明);**试水服卸载 FAILED 拦全服**(全服会让每个服都挂账一次)。
- `reload[N] success`(10~60s 后)→ 旧程序集卸载干净;`FAILED` = 引用泄漏挂账,**挂账≥3 会拒绝后续热更**(force 可越过但需程序介入)

**verify 的窗口要对准目标那一次 reload**:`--since` 只是回溯长度,窗口内若有多次 reload 序列,verify 取到的是**最近一次**。

- 试水 reload 后**立即** verify,别拖到全服之后。全服 reload 会再次覆盖试水服,那时对试水服 verify 会显示 `0 tables` —— 因为它在试水阶段已把差异载完,**这是预期,不是故障**;此时全服整体口径要看 `verify-all`。
- 事后补核某一次特定 reload,用 `--reload-epoch <该次时刻>` 锚定,不要靠放大 `--since` 硬碰。
