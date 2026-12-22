# Step 5-9：观察期 / 全服 / 收尾 / 发布留痕

> 所属 skill：`server/x3-svr-hotfix`，主文件见 `../SKILL.md`。
> 何时读本文件：试水 verify PASS 后跑 observe-gate、全服 reload、收尾观察、发布登记/通知或回滚时。
> 门禁唯一真相源是 `hotfix_cli.py state --env <env>` 的输出，本文只讲操作，不复述门禁判定细节。

### Step 5 观察期定时哨兵(灰度铁律②③,自动编排)

verify PASS 只证明"这一刻 reload 成功";玩家在新版本上跑出的问题要时间才显现。用 `observe-gate` 在**第 1、5、10 分钟各查一次报错**。`--reload-epoch` 直接用试水 `reload` 输出的 `试水时刻已记录:epoch=<数字>`(就是 GM 提交时刻,已落进 state),不要自己 `date +%s` —— 那会晚几秒到几十秒,观察窗对不准。`--server` / `--reload-epoch` 省略时取 state 的 `canary_reload`(本轮试水服与试水时刻),state 里没有试水记录则拒绝。

```bash
# 后台运行(总耗时约 10 分钟 > 前台 Bash 上限,必须后台;完成后据 exit code 决策)
python hotfix_cli.py observe-gate --env gold --server <老服>,<新服> --reload-epoch <reload时刻> --checkpoints 1,5,10
```

- 内部:基线 = 热更前 30min 的 error/warn;三个检查点各查一次 [reload时刻, 检查点],签名(去数字/GUID)聚类对比基线。命中即停,不等后续检查点。单次查询触顶 1000 条会自动对半拆窗口重查;拆到 30s 仍触顶 → 报错量无法完整统计,按 ABORT 处理(宁可误停不可误放)。
- 已过滤热更固有噪声(脚本 `HOTFIX_NOISE`,observe-gate / watch-errors / verify-svc 共用):`reload[N] success`、AsyncCall 取消导致的 `ErrCodeAsyncCallTimeout`(方案文档明示的正常副作用)、reload STW 尖峰导致的 `Thread[N:] maybe too busy, cur tick usedTime: N ms`(用户 2026-10-28 裁定全局忽略;代价:观察期对持续卡顿不再敏感,怀疑卡顿要另查 tick 耗时)。
- **必须真的读到它的结束输出再往下**。它是后台跑的,"发起了 observe-gate"不等于"观察期过了" —— 2026-08-14 的事故就是这么发生的(试水后 4 分 51 秒就全服)。现在即使漏读,全服 reload 也会因为"距试水不足 10 分钟 / 无 observe 记录"被门禁拒绝(exit 4)。
- 结论会落盘,`hotfix_cli.py state --env gold` 可随时查当前进度和"现在能不能全服"。
- **exit 0 / result PASS**:三检查点均无 error 级新增/激增 → 进 Step 6 自动全服。
- **exit 2 / result ABORT @ Nmin**:某检查点出现 error 级异常 → **立即停止,通知用户**,附异常日志。先按序自查再下结论(第 1 检查点窗口罩在 static 重建尖峰上、命中即停,单点 ABORT 不等于真故障):①**衰减**——拉 reload 后按分钟分布,回到基线才是误报特征,单调下降不够;一次性写坏状态的错误同样衰减,须另判语义(瞬态副作用 vs 状态腐蚀)②**未热更服对照**——同窗口查 2~3 个同构未热更服(同版本/同流量级);签名归一化会碰撞,同字符串未必同原因,存疑下钻原始行(含堆栈/参数)③**读代码注释**——只当佐证,设计使然≠线上无害。三者齐指无关才是误报。人工判断:与本次热更相关 → 回滚(见下)或发版;确属无关既有问题 → 用户确认后可手动继续(`--force --force-reason` 留痕,agent 不得自行放行)。ABORT 时构建冻结保持,输出末尾提示 `build thaw`;决定回滚或放弃本轮时再 thaw。命中的条目(前 10 类 + 激增前 5 类)和分类计数记在 `state.<env>.observe` 的 `hits` / `infra_n` / `business_n`,事后不用再翻 Loki;`infra` = 挂账 / 泄漏 / reload 被拒(troubleshooting #4/#8),只用于汇报区分,**判定不变,照样 ABORT**。
- **玩家初始化异常一律阻断**:观察窗内试水服出现 `ServerPlayer.InitFromData error`(任一 meta、任一 phase)直接 ABORT,不看基线。这类异常被 catch 后只写一行 error,玩家照常进游戏,但该 meta 的初始化中途断掉、存档残缺(2026-11-17 新号默认家具/皮肤没建全)。
- **新号覆盖**:最后一个检查点之后统计观察期内试水服的新号注册数(BI `user_register`),落 `state.observe.newplayer`;不足 3 个时结果行不写「可全服」,gold 标准流程的全服门禁会拦。处置:用同一个 `--reload-epoch` 重跑 observe-gate 并加大检查点(如 `--checkpoints 10,20`,已过去的检查点立即判),等到有新号;导量停了等不到就告知用户,用户确认后全服 `--force`。
- 单次即时快照可用 `watch-errors`(同一套诊断逻辑,不定时,给临时排查用)。

### Step 6 全服热更(observe-gate 通过后自动执行,不再问用户)

**灰度铁律③**:全服授权在 Step 1 已经拿到(铁律 1),observe-gate exit 0 是它生效的条件 —— 直接执行,不设确认卡点;exit 2 则不执行,停在 Step 5 的通知。

**本步只发 GM,不再 release** —— 产物已在 Step 2 一次释放到全部主机,这里只是把 reload 作用域从试水服扩到全服:

```bash
# 0. (可选)先看门禁怎么判:能不能全服、缺哪一步
python hotfix_cli.py state --env gold

# 1. 全服 reload —— 门禁会逐条核前置,不满足直接 exit 4 拒绝并告诉你缺什么
python hotfix_cli.py reload --env gold --all-server --md5 <script_md5> --remark "<目的>"

# 2. verify-all(表级核对每个服有没有真载到 plan 的那几张表)
#    窗口自动锚定本轮全服提交时刻;提交未满 10 分钟会每 90s 重查直到 Reload Finished 数收敛,不必自己等
#    result PASS 时自动恢复 master 构建自动触发并补触发冻结期间被拦的推送(Step 1 第 9 条);
#    CHECK_REQUIRED 时保持冻结(补救可能要补释放,需要同一份镜像):假阳性经用户确认后 --accept、
#    真漏释放补 release 后重跑,两种都在 PASS 时自动解冻;只有放弃本轮才手工 build thaw --env gold --apply
python hotfix_cli.py verify-all --env gold
```

**全服门禁清单**(本技能唯一一处完整列出;任一不满足即 exit 4 拒绝并打印补救步骤,不是警告。以 `state` 输出为准,改门禁代码时同步改这里):

| 类别 | 前置 |
| --- | --- |
| 释放 | release 已 success,且提交晚于本轮 plan;`--type` 与 plan 一致;`--servers all` 且主机 N=M |
| 释放核验 | 经 oops-recap 核验(`recap_ok_ts`;Step 0 已 ack `X3_OOPS_COOKIE` 缺席时豁免);释放期间 master tag 未漂移 |
| 降级留痕 | 跑全服这台机器当前缺席的凭据项(oops cookie / kadmin token / wss),都已被 `plan --degraded-ack` 覆盖 |
| 试水 | 有试水 reload 记录,且有对应这次 reload 的 verify;verify 结果 PASS 或 PASS_WITH_WARNINGS,**生效=OK**(EXTRA/MISSING/PARTIAL/UNKNOWN 都拦);试水服卸载不是 FAILED |
| 观察 | observe-gate PASS 且最后检查点 ≥10min;距试水 reload ≥10 分钟;gold 标准流程下观察期试水服新号 ≥3(`observe.newplayer.status=OK`) |
| 一致性 | 全服 md5 = 试水 md5;不是 30 分钟内同 md5 的重复全服 |

单服试水 reload 的前置更少:release 已 success 且晚于 plan;release 非 all(定向)时该服必须在已释放范围内;gold 标准流程下试水服近 1h 登录≥50。**确因特殊情况要越过,必须先向用户说明理由并获同意**,再加 `--force --force-reason "<理由>"`(会留痕到状态文件,`state` 子命令会显示历史 force 记录)。

⚠ 唯一需要在这里补 release 的情形:**Step 2 用的不是 `--servers all`**(用户中途把定向热更改成全服、或 Step 2 打印的 `涉及主机 N/M` 不相等)。此时全服 reload 前必须先补 `release --servers all --apply` 并等 success,否则未覆盖主机 reload 的还是旧产物(tables reloaded=0,见隐患#24)。

verify-all 检查:①在线 Play 服 vs 出现 `Reload Finished` 的服的覆盖率(缺服名单)②usedTime>3000ms 的服 ③**逐服 tables reloaded 数量分布**(智能检测"0 表 和 >0 表混合"→ 按主机聚类报警,直接定位没释放的主机;或用 `--expect-tables N` 硬阈值)④全局扫 `ValidateHotfixAssembly failed / Reload rejected / ReloadDir not exists / reload[N] FAILED` ⑤**表级生效校验**:plan 登记的每张表,必须在每个在线服的 `ReloadAllLoadedCfgByFilenames` 里出现过;缺表的服会按主机聚类列出来(名单只剩审核服才算全覆盖)。这条比 ③ 的数字统计更硬 —— 数字对不代表载的是你要的那几张表。plan.tables 为空(纯 Hotfix 热更)时本条真空通过,跨主机一致性仅由 md5 承担——不要把“生效校验通过”读成“表载过了”。

- **审核服(如 9998)不参与热更,不要为它重试、也不要单独补发**:其 GM 主动拒绝,返回 "ios audit server can not reload"。全服指令会照常把它算进目标,但它**必然不出现在 `Reload Finished` 名单里** —— 所以**覆盖率按「在线服数 − 审核服数」核算**,缺服名单里只剩审核服即视为全覆盖、判成功。它会在下次重启时直接跑镜像版本,无需任何额外动作。verify-all 已内置审核服名单(gold 默认 9998,Map 审核服 9999 也在名单里;`.env` 的 `X3_AUDIT_SERVERS_GOLD=9998,9999,...` 覆盖(覆盖会整体替换默认值,别丢了 9999)),输出「预期缺席/豁免」一行;试水服在全服批次 0 表属预期,也不计入 `--expect-tables` 下限。
- **聚合查询会静默少返回**(09-24:聚合报 4 服缺 22 张表,单服查全部 PASS,事后重跑聚合 118/118):verify-all 对缺服/缺表名单自动逐服用 `serverid` 精确复核(≤20 服,不写 state、不覆盖试水 verify 记录),复核通过的列为 `[note] 聚合查询少返回,单服复核 PASS`,**复核仍失败才是 problem**。缺失 >20 服属系统性问题,不复核直接报。
- 抽 2-3 个服再跑单服 verify 细看序列。
- **复核仍失败的服是不是假阳性**:`[缺]` / 未见 Finished 的行会附「本轮 tables=N;本轮之前最近一次 reload <北京时间> scriptMd5=…[出处]」。本轮 0 表、此前已载过等价配置 → 假阳性(troubleshooting #50)。**`--accept` 等于放行(铁律 1):先把证据给用户,用户确认后才加**:
  ```bash
  python hotfix_cli.py verify-all --env gold --accept 2770,2860 --accept-reason "<核实结论与证据;谁确认的,如:同主机 2771 载入 24 张;2770 13:44 已载 c2cefdb8;用户确认>"
  ```
  只能豁免本次问题名单里的服,必须带理由;没做逐服复核(无本轮 md5,或问题服 >20 属系统性问题)时拒绝 `--accept`;豁免记在 `state.<env>.verify_all_accept`,同一轮全服内重跑沿用,新一轮全服作废。剩余问题全部被豁免 → `result: PASS(accepted …)`,照常自动解冻构建,豁免记录就是解冻依据。每次运行的结论(含问题服、豁免)记在 `state.<env>.verify_all`。
- 全服 reload 逐批派发(09-24 实测约 12 服/分钟,118 服 581s 跑完;10-16 实测 130 服约 11 分钟),覆盖率不足先是推进中:verify-all 在全服提交后 10 分钟内运行时自动每 90s 重查,Reload Finished 数连续两次不变(或满 15 分钟)才出结论;`--no-wait` 关闭。**覆盖率未收敛就重发全服 GM = 隐患#34,严禁**。

### Step 7 收尾观察

- **新号建号体检(必做)**:`python hotfix_cli.py newplayer-check --env gold --reload-epoch <全服提交 epoch> --minutes 30`(不带 `--server` = 全部 PlayService)。列出窗口内各服新号数和 `InitFromData error`;exit 2 = 有玩家初始化异常,按观察期 ABORT 处理(停、通知用户、判断是否回滚)。verify-all 也会把这类异常列为 problem(CHECK_REQUIRED),但它只看全服刚完成的那一段,导量服新号要过一阵才进来,所以收尾再跑一次。

- 提醒用户:改动的配置**生效时机由逻辑决定**,让功能负责人在游戏内验证。
- **作用域提醒(铁律 6,收尾汇报必带一句)**:"本次只热更了 game 服(PlayService),Map / Center 未动。" Step 1 若发现 Center/Map 有 diff,这里要**再点一次**那部分改动尚未生效。
- `watch-errors` 抽查 2-3 个**高活跃**服(用 `canary --list` 取登录数最高的几个 —— 流量大才暴露得出问题,抽到冷服等于没看)。试水服若只是压线达标,收尾必须含头部高活服,长尾低活服的行为覆盖不足要明说。
- 本轮用过 `--force` 越过门禁(如 ABORT 后 force 全服):收尾复述理由 + 确认 `verify-all` 已覆盖,`state` 会显示历史 force 记录。

全局异常核查按下面三条做,**缺任一条都容易得出错误结论**:

**① 必须与"热更前等长窗口"对比,不能只看热更后有多少条。** 同一查询跑两遍:`[reload−W, reload]` 作基线、`[reload, reload+W]` 作观察,W 取 10 分钟:

```text
{env="prod", type="app/v1", module="PlayService", level=~"error|warn|warning"}
```

只有**基线里没有的类、或相对基线激增 ≥3 倍的类**才需要追查。线上本来就有一批常驻业务 warn,不做基线对比会把它们全当成热更引入的新问题。

**② 聚类签名必须把玩家标识归一化掉**,否则同一类报错会按玩家名裂成几十项,看上去"全是全新异常":

```python
s = re.sub(r'ID\[\d+\]-Name\[[^\]]*\]-UID\[\d+\]', '<PLAYER>', msg)
s = re.sub(r'\d+', 'N', s)          # 再抹掉数字,同类才能并到一起
```

**③ 还要看"最近 5 分钟"是否已归零**,用来区分「reload 的一次性副作用」和「持续报错」。典型:热更瞬间 `Thread[N:] maybe too busy, cur tick usedTime` 会成百倍激增(STW 所致)并波及大部分服,随后应快速衰减 —— **衰减即正常,不衰减才是问题**。

**已知的"每次全服热更都会出现"的噪声类**(别当本次改动的后果去追):

| 日志特征 | 表现 | 判定 |
| --- | --- | --- |
| `Thread[N:] maybe too busy, cur tick usedTime: N ms` | 热更瞬间激增百倍、波及大部分服,10 分钟内回落到基线 | STW 所致,衰减即正常 |
| `BIServerMgr.SceneIap is empty after retry` | 热更后约 3 分钟内几十到两百条、每服 1 条,自行停止 | ReloadTable 换表期间 BI 侧读到空表;**有热更就有、无热更为 0,与改了什么无关** |

判定"是不是热更通用噪声"的做法:拿**同一 Loki 查询**去比**另外几次热更时点**和**若干无热更的整点**——前者有、后者为 0,即通用噪声。
⚠ 查这类日志**不要加 `level` 过滤**:同一类日志的 level 标签可能不一致(部分不在 `error|warn` 里),只按 level 筛会漏掉整类,导致以为"上次没有、这次才有"。用 `|= "<关键词>"` 行过滤 + 短窗口更可靠。

- **泄漏挂账单独计数**(对照隐患#4"挂账≥3 拒绝后续热更"):按服查 `level="error"` 统计 `reload[N] FAILED` 累计次数;同一批日志里的 `BsonRegistryCleaner diagnose: residual ... hold Hotfix Type refs` 是泄漏源线索,可一并记录交给程序。挂账不影响本次逻辑生效,但**要在下次热更前确认没到阈值**(重启可回收)。
- ⚠ **Loki 单次查询静默截断**:返回条数 = 本次 `--limit`(服务端最多钳到 1000)即视为被截断(隐患 #40)。用宽流选择器(不带 `level`、窗口又长)做统计会漏掉目标时刻,得出"0 条命中"的假象。**统计类查询必须收窄**(单服 + 加 `level`、缩短窗口;百服规模下全服宽查询默认视为会顶),触顶就对半拆窗口重查。
- 若后续需要再次热更:60s 卸载窗口内会被拒(`Reload rejected ... retry later`),稍等重试。

### 收尾复盘(先判要不要做,不要每轮硬写)

**触发条件:有返工信号才出候选清单**(标准 / 定向 / ABORT / 放弃本轮都按同一判据) —— `state` 里 `_force_log` / `verify_all_accept` / `plan.amends` / `observe.hits` 任一非空、`c-prev` 输出的 `cprev_exclude=N` 且 N>0(或「无法由 plan 历史解释」)、或本轮某一步跑了两遍。命中任一条才做下面这套;**全程顺利就在结题汇报里写一句「本轮无沉淀候选」收尾**,不要凑数。

出清单时:目的是让下一轮更快、更准,不是写总结报告;**宁可 0 条**;候选只交用户拍板(不影响本轮结题)。

**输入(现成的,不用另跑查询)**

1. `python hotfix_cli.py state --env gold` —— 每步都带耗时,直接看时间花在哪(观察期固定 ≥10 分钟,差异只在释放执行、取 md5 / 选服、全服收敛、重跑)。
2. 触发信号对应的记录:`_force_log`(越过门禁)、`verify_all_accept`(证据化豁免)、`plan.amends`(范围补登记)、`observe.hits`(ABORT 命中)。
3. 会话自己的返工点:哪一步跑了两遍、哪条命令"照文档做完才发现不对"、哪个结论靠人比对 / 记忆得出。

**三类价值轴(候选必须落在其中一类,否则不写)**

| 轴 | 典型候选 |
| --- | --- |
| 提速 | 串行等待可并行(取 md5 与释放后核验)、重复劳动进工具、固定等待可前移 |
| 准确度 | 判读靠人(截断名单 / 手抄 id / 靠记忆的 C_prev)、门禁漏判或误判、输出缺上下文导致误读 |
| 可核验性 | 结论可自证(证据落 state + 复核命令)、把事后才发现的问题前移成事前拦下 |

**每条候选写 4 段,没有证据的不写**

```text
现象:哪一步、什么表现(附证据:state 字段 / Loki 行 / 命令输出)
代价:多花的时间 / 误判风险(能定量就定量)
建议:改哪个符号、怎么改
收益:预计省多少时间 / 少几个人工判断点
```

**路由(写哪儿)**

| 候选性质 | 去向 |
| --- | --- |
| 工具缺陷 / 门禁缺口 | 改 `hotfix_cli.py` **并补测试**(改结果判读跑 `test_readout.py`、改 c-prev 跑 `test_cprev.py`,清单见 `SKILL.md`「工具脚本与测试」) |
| 新隐患、新判读 | `references/troubleshooting.md` 新增一条(编号顺延),带复核命令 |
| 文档不清 / 顺序坑 | 对应 `references/steps-*.md` |
| 一次性事件(本环境特有) | 不进文档:commit message 或汇报里说明 |
| "我上一步想错了"类 | 不进文档(宿主是我:走 commit message) |

**候选落地时**:断言写符号名 + 复核命令,不写行号、不写快照计数 —— 详见 x3-project `.claude/rules/doc-writing.md`,跨仓打不开时按本句执行。

**不要写进复盘的**(写了就是负收益):流程顺利的叙述、无操作性的"要加强沟通 / 注意检查"、`state` 已经能查到的进度、与本轮无关的历史问题。

### Step 8 Google Sheets 更新实际结果（必做）

Step 7 完成后，按 [release-trace.md](release-trace.md) 更新 Step 1 预登记的同一批次：实际服务/服范围、提交、释放工作流、更新内容、最终状态、试水/观察/覆盖率与证据位置。定向热更不写“全服”；审核服豁免与 Map/Center 未动等边界写清。

```bash
python <skill目录>/scripts/record-release.py --file <本轮记录.json> --apply
```

脚本回读一致才算登记完成，保存输出的 Google Sheets 行链接。任何步骤失败/中止，同样走本步记录实际影响范围；已有 reload 不因填表失败重发。
没有 API 凭据（`--check` 不过）时用同一份 JSON 按 [release-trace.md](release-trace.md)「备用路径」在浏览器写同一行，不停在待补；浏览器也写不进才标待补并说明原因。

### Step 9 钉钉群结果通知（必做）

复用 DLC 的 `notify-dlc.js`，**自定义服务器热更标题**，正文写本轮表格里的更新摘要、实际范围、验证结论和行链接。先不带 `--send` 预览全文，再按 Step 1 已确认的通知授权原样发送，保存机器人 `errcode=0` 回执；不新增人工确认。模板与完整命令见 [release-trace.md](release-trace.md)。

只在验证与收尾通过后发“成功”；失败/部分完成/中止/回滚用对应标题。Kadmin 的「代码Md5」不是本步回执。机器人拒绝或网络状态不明时如实记待补，不宣称已通知，也不盲目重发。

最终汇报同时附：热更实际结论、Google Sheets 行链接、钉钉发送结果（待补则说明缺哪项）。

### 回滚

热更没有独立回滚指令,线上的 Hotfix dll / 配置只能被"另一版产物 + reload"覆盖。所以**试水 + 观察是主要防线**,尽量在试水阶段拦住问题。真要回滚时,**推荐把回滚当成一轮新热更**:revert 后走标准流程,全部门禁照常生效,也不需要运维重建旧镜像。

1. **定范围**:要撤哪些 commit;哪些服已是新版本。试水阶段发现 → 已 reload 的只有试水服,但产物已释放到全部主机,期间重启过或被他人 reload 的服也是新版本(Step 2 风险窗口);全服之后发现 → 全服都是新版本。
2. **revert**:在 x3-project master 上 revert 对应 commit;配置问题要在 gdconfig 侧回退再导表,否则下次导表又带回来。提交与合入由用户/作者完成,agent 不代 commit/push。
3. **等构建**:先 `build thaw --env gold --apply`(ABORT / CHECK_REQUIRED 时冻结还在,revert 提交不会自动出镜像),自动构建 success 约 8 分钟(配置走导表再加约 3 分钟),该构建 commit 记为 `C_rb`。之后按 Step 1 第 9 条重新 `build freeze --apply`。
4. **重走 Step 1**:`plan --base <刚热更上去的 head> --head <C_rb>`(此时线上 = 刚热更的 head,`c-prev` 可交叉核对)。回滚 diff 是原改动的反向,表清单应与原 plan 一致,不一致要查。Step 1 确认照常 —— 用户确认回滚范围即授权后续操作。
5. **Step 2-6 照常**:release → oops-recap → 取 md5(Hotfix 有回退时按路径 A 取新值;纯配置回退 md5 不变)→ 试水 reload + verify → observe-gate → 全服 → verify-all。
6. **紧急情况**(线上持续报错,等不起 10 分钟观察):跳过观察期必须**用户明确同意**,全服 reload 加 `--force --force-reason "回滚:<现象>,用户同意跳过观察期"`,`state` 留痕。试水 reload + verify 仍要做,用来验证回滚产物本身能正常载入。

备选:用旧 commit 重建镜像再 `release --image-tag <旧tag>` —— 需运维介入,且非 master tag 不做 tag 核对,只在 master 无法 revert 时用。

回滚也补 Step 8/9：原批次标明“已回滚”或“回滚失败”，实际回滚执行若重新登记了 plan，则用新批次号登记并互相引用，保留原始失败记录。

### 定向热更(用户明确只更某几个服、不做全服)

只在用户明确这么说时走;没说就是标准全服流程。与标准流程的区别:

- **Step 2**:`release --servers <服ID列表> --apply`。释放按主机共享目录,同主机的其他服也拿到新产物(下次重启或被 reload 即生效),要用 `apps --server <id>` 列出同主机受影响的服并告诉用户。oops-recap 照做(铁律 7)。
- **Step 4**:对目标服逐个 `reload --servers <id>` + `verify`。门禁只要求目标服在本次释放覆盖范围内,不按试水服及格线拦(服是用户点名的)。
- **观察**:仍对其中流量最大的服跑 `observe-gate`,ABORT 照样停;没有"自动全服"这一步,PASS 即收尾 —— observe-gate 发现 release 非 all,PASS 时自动恢复构建自动触发(标准流程要等 verify-all)。之后改主意要全服,补 release 前先重新 `build freeze --apply`。
- **结束态**:`state` 显示"不能全服(release 非 all)"是预期。用户之后改主意要全服 → 先补 `release --servers all --apply` + oops-recap(见 Step 6 唯一需要补 release 的情形),再从 Step 4 起走标准流程。

- **发布留痕**：定向热更照做 Step 8/9，记录实际目标服、逐服验证和观察结果，不写“全服成功”。
