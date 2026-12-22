# 构建正式 DLC（触发词："开始打正式dlc"）

执行 `scripts/build-dlc.py`。Jenkins 账号密码默认取 `config.json` 的 `jenkins.res_bundle.auth`（内网共用，
clone 下来即可跑）；只有本机要连别的机器/换账号时才用 `.env` 的 `X3_DLC_JENKINS_*` 覆盖，见 SKILL.md「Secrets」节。

| 项 | 定稿值 |
| ---- | -------- |
| 安卓渠道 job | `x3_android_res_bundle` |
| iOS 渠道 job | `x3_ios_res_bundle` |
| 分支 | **`qa`（默认）或 `master`**（2026-08-21 用户定稿：dev_merge_mj 已合入主分支，不再存在分支差异）。默认单分支 qa；打 master 时 `--branches master` |
| **顺序** | （仅多分支同时打时适用）先入队的先打（2026-07-27 定稿；versionCode 全局递增，顺序决定号段分配） |
| 参数 | `env_build=gold`、`channel=default`、iOS 加 `codesign=dist` |

```bash
python {SKILL_DIR}/scripts/build-dlc.py            # 默认 qa 双平台，入队 + 等结果取证
python {SKILL_DIR}/scripts/build-dlc.py --no-wait  # 只入队（构建仍按序自动跑完）
python {SKILL_DIR}/scripts/build-dlc.py --branches master   # 改打 master
```

**核心设计：一次性把构建按顺序全点进 Jenkins 队列，不靠脚本常驻监控**（2026-07-27 用户定稿）。

> ## 🔴 基础检测必做，而且要在出包后**立即**做 —— 在测试与发布之前
>
> （2026-09-20 用户定稿，原话：「没说这部分检查不要，相反，这些基础包常规检测是非常重要的，
> 但是要在出包后就立即确认，在测试与发布前」。）
>
> **时序是：出包 → 立即核四判据 + 三补核 → 测试 → 发布。**
> - 核不过就**当场排查、重打**。别让没核过的包进测试环节——测试人力测一个坏包是纯浪费；
>   更别带着疑问走到发布那一步，那时再发现就要回退。
> - 核过之后包就是合格品，**取证明细不要再往 Revision log / 发布表里誊**
>   （产物名、OTA 链接、日志行数、耗时、SVN rev、增量 commit 清单都属此列）。
>   它的使命在闸门这一步就完成了；要复查就拿构建号回 Jenkins，比读表里的转述可靠。
>
> 一句话：**检测很重要，所以要早做；正因为早做过了，表里才不用再记。**
>
> 🔴 **核完判据紧接着自动出增量清单**（2026-09-21 用户定稿）：跑
> `scripts/collect-changes.py --from <上波commit>`，把这波进包内容（**每条带提交者**）呈给用户逐条确认
> —— **不等用户说「整理更新内容」**。清单只是给人过的，**写进发布表要等用户点头**。
> 完整时序：出包 → 核判据 → 自动出清单 → 用户逐条确认 → 用户说「填表」才写 → 配 beta 给人测。

- Jenkins 同 job 内构建天然 **FIFO 串行**，所以先入队的先打；
  参数不同（branch 不同）的排队项不会被 Jenkins 合并，不会被吞。
- **脚本挂掉/会话结束都不影响构建继续**——这是关键好处。之前用"等前一个完成再触发下一个"的常驻监控，
  监控进程一断（会话结束、一次 `RemoteDisconnected` 瞬时断连）后续构建就再也不会被触发（2026-07-27 连踩两次）。
- 等结果只是**可选的取证步骤**；中断了也无妨，事后查 Jenkins consoleText 补取 versionCode/revision 即可。
- 只读轮询（状态/console）统一走 `_get_with_retry`（5 次重试），瞬时断连不再中断取证。
- 任一构建失败即停，如实报告，不进入发布流程
- **取证通道：jolt grep 优先，直连兜底（2026-09-09 起）**。`extract_evidence` 不再无条件拉整份 consoleText——
  DLC 日志大小不可预测（#921 是 2.06MB/2 万行，#928 是 **55MB/56 万行**），直连拉全文实测内存峰值 **220MB**，
  collect 并发盯 4 个构建就是 ~880MB。现在优先用 jolt `mode=grep` 只取命中行，客户端内存降到几十 KB。
  四条判据与结论完全不变。
  - 免凭据的范围要说准：**触发 / 排队 / 取证**这三步 jolt 可用时不需要 Jenkins 凭据，但 `collect()` 的
    构建状态轮询走的是直连 `get_json`，所以**默认的「等结果」模式依旧需要凭据**（`main()` 入口会先校验，
    不会等到构建入队后才失败）；只有 `--no-wait` 纯入队且 jolt 可用时才真正全程免凭据。
  - `versionCode` 恒在日志**最前部**（#928 在第 6636 行 / 全长 563818 行），而 grep 窗口是从**尾部**往前扫的——
    所以 DLC 取证固定 `window_mb=60`，不够再自动升到上限 100。
  - `truncated=true` 且 versionCode 零命中 = **没扫到**，不是没产出。脚本会自动升窗重试，
    绝不能直接判 FAKE_SUCCESS——那会拦下正常发布。
  - 旧版 jolt 不认识 `mode=grep` 会**静默降级**成 errors 且照回 200，所以靠响应回显的 `mode` 字段
    判服务端是否真支持；不支持就退回直连全文。两条路跑同一套正则，结论必须一致
    （2026-09-09 对 #928 / #921 双路实测一致，judge 相同）。
  - 打印里的 `via=jolt|direct` 表示本次取证走了哪条路；`content=9+` 的 `+` 表示撞了 grep 每锚点 100 条上限、
    该计数只是下界（它不参与 judge 四判据）。
- **⚠️ Unity 实例占用型假成功（2026-08-14 iOS #572 实证，judge 四判据可抓）**：打包机上的自动任务
  （如 `x3-ScanParticleDurationAuto`）会开 Unity 占用同一工程，撞上时 GenerateDiffPatch 报
  "Multiple Unity instances cannot open the same project" Abort，但 job 的 shell 不拦、沿用上个构建的
  build_info 报 Finished: SUCCESS——特征即 judge 的"build_info 与 versionCode 不一致 + SVN 无本号 manifest + content=0"。
  处理：**重打一次即可**（Jenkins 的 block 机制会让重打排队等扫描任务结束，不会再撞）；被烧掉的 versionCode 作废成空号
  （如 3737），无需理会。注意排队中的 queue item 可能被同事手动取消（当天实证），取消后要重新触发。
- **queue item API 404 ≠ 构建丢失（2026-08-14 实证；2026-09-09 起已被 jolt 兜住）**：Jenkins 出队几分钟后就删
  queue 记录，轮询报 404 但构建照跑。现在 `wait_queue` 走 jolt 的 `/api/queue`——它有 24 小时
  `queue_url → 构建号` 记忆，记录被删也能召回（回 `state=started` + `from_memory=true`）。
  jolt 不可用时才退回旧的「按参数+时间窗猜」（`find_build_by_params`），而那个猜法在**相同参数重打**时
  （假成功后重打正是）可能认错构建——所以它只是退路，不是主路径。
- **单平台补打**：直接 `requests.post buildWithParameters` 会 403（CSRF crumb 与 session cookie 绑定）；
  正确姿势是 import build-dlc.py 复用其 `trigger()/wait_build()/extract_evidence()/judge()`
  （`trigger` 默认走 jolt、免凭据且构建完成会发钉钉；jolt 不可用时才用模块内置的 Session+crumb 直连）。
- 构建成功后：版本号填发布表最新行 → 走 Gold 发布流程（entrance→回退log/Revision log→钉钉）；Revision 直接用本次 console 取证的 heads（与构建参数 branch 归属对照，见 release-logs.md 查法）
- 注：res_bundle 的资源产物实测不严格区分 env_build（历史上 dev 构建也发过 gold），但标准按打包对照表用 gold

## ⚠️ 主线可能直接用整包版本发 dlc（2026-08-06 用户定稿）

**不是每版都跑 build-dlc.py**。有的版本主线（当时叫 dev_merge_mj，2026-08-21 起即 qa/master）不单独打 res_bundle dlc，而是**直接用整包构建产出的版本号作为 dlc 版本发布**。此时：

- 整包 job 两台同名各有一套：**正式提审包走 `172.20.110.29`**（2026-09-17 用户定稿，参数见 test-env-prepare-x3 skill）；
  历史整包在 **`172.20.78.75`**（凭据 `tap4fun / Tap4fun99`，见 config.json 的 `jenkins.full_package.auth`；
  ⚠️ **与 res_bundle 机的 `admin / Adminpwd99` 不是同一套，别混用**——`X3_DLC_JENKINS_*` 只作用于 res_bundle 机）打，
  job 是 `x3-android-aab` / `x3-ios`（不是 res_bundle）；整包同样 sync DLC 到 CDN+SVN，四判据照样成立。
- **发布表若已预填本版行**（如 0.27.0 在 X3_2026 表末尾已有 F/G 列），直接以表内版本号为准，不必重打——先读表确认，再用 CDN 直验（见 release-logs.md）核资源已落地。
- entrance 上 cv=该整包版本号的『整包自身条目』**仅在发布该整包版本当波 SKIP**（它是整包自带的，不是要刷的 dlc 条目）；
  **从下一波 dlc 起就纳入更新**（缺 main 则补建 ut3）——实证链：0.27.0 的 id=124/125 当波 SKIP、08-06 波起纳入；
  0.28.0 的 id=128/129 当波（08-13）SKIP、08-14 波起纳入（李映荷补建 main 刷 4305，后续照常刷）。
- 两台 Jenkins 分工、CDN 直验法、revision 取法详见 config `jenkins` / `cdn_verify` 与 references/release-logs.md。

### 正式 DLC 固定在同一台机器打（2026-11-20 定稿）

自 2026-11-20 起，正式 DLC 固定在同一台机器打（即 29；31 是 29 的 mac-mini 节点，iOS 包跑在上面，同平台 FIFO 串行，Android 与 iOS 本来就并行），不为提速或互备分到 75。跨机打出的 bundle hash 大量不同：实测同提交 29 vs 75 差 314 个包约 740MiB，换机会让玩家重下未改动资源、差分也变大。DLC 上传的跨机 Redis 锁（`x3_dlc_android` / `x3_dlc_ios`，dev/master 已上线，见 x3-project）只解决提交冲突，不解决这个问题；Cache Server 初始化并经 manifest 比对确认一致之前，不要换机打（目前靠人工判断）。

上传阶段遇到 `already locked by '...'` 是在等另一台机器的同平台上传，属正常排队，不是卡死。

提醒：`build-dlc.py` 默认打 29，但 `X3_DLC_JENKINS_URL` 可覆盖换机——改它等于换机打，需先过 manifest 比对。

## 🔴 gdconfig 并入主仓后的两个新坑（2026-09-20 实证，都让我误判过）

2026-09-20 起 gdconfig 从 submodule 变成主仓内的普通目录（`bde320fb4cd` / `31145940d33`）。
带来两个会直接导致误判的变化：

### 1. 算增量必须 `-- client server` 过滤，否则数字离谱

合并把 gdconfig 的全部历史带进了主仓。直接 `git log <上波>..origin/master` 会得到**四千多个** commit
（当天实测 4710），里面绝大多数是 gdconfig 的历史，日期甚至早于上一波。

```bash
# 对：只看真正会进包的
git log --no-merges <上波commit>..origin/master -- client server     # 当天实测 23 个
# 错：会混进 gdconfig 全部历史
git log --no-merges <上波commit>..origin/master                      # 4710 个
```

### 2. ⚠️ ProtoGen 的 `.bytes` 是 Git LFS 文件，**不能 grep 内容判断配置有没有导进去**

`client/Assets/Res/Config/ProtoGen/**/*.bytes` 走 LFS，仓库里存的是 **132 字节的指针文件**
（内容以 `version https://` 开头）。拿 key 或中文文案去 grep 它，**任何 key 都搜不到**——
包括肯定存在的老 key。看起来像"配置全缺了"，实际是判据无效。

当天就是这么误判的：看到 akedia 的 commit 改了 `Text__Text.tsv` 却没带产物，
又 grep 不到那几个 key，于是判定"这波缺文案"并 **abort 了两个正在跑的构建**——白 abort，
两个构建号作废、约 20 分钟机器时间浪费。

**判断「tsv 改动有没有导进包」用下面两条，别用 grep**：

```bash
# 判据 A：产物提交时间是否晚于 tsv 提交时间（晚 = 已跟上）
git log -1 --format='%h %ad' --date=iso origin/master -- client/Assets/Res/Config/ProtoGen
git log -1 --format='%h %ad' --date=iso origin/master -- 'gdconfig/**/*.tsv'
# 判据 B：AllTableDataMd5.txt 是纯文本、不走 LFS，看对应表的 md5 变没变
git diff <上波>..origin/master -- client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt
```

**另一个当天犯的逻辑错**：按**单个 commit** 判断"tsv 和产物配不配套"必然误报——
导表 job 是**之后单独跑、单独提交产物**的（当天 akedia 16:24 提 tsv，导表 #13 在 17:57 才推产物）。
要按**整个增量区间**看，不是按 commit 看。
