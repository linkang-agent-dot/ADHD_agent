# 回退log / Revision log 列结构（X3）

> 依赖 config.json 的 `gsheet.release_table_id` + 对应页签。
> **2026-07-20 已对实表核准**：表「X2&X3版本发布」，页签 `X3_回退log` / `X3_Revision log`（X2 同名页签勿动）。
> 读写用 `scripts/gsheet_rest.py`；`gsheet_mcp.py` 只供 OAuth、批次上色等底层封装调用，不用其 `read_range` / `append_rows`。

## 回退log（页签 `X3_回退log`）

更新前记录旧值，便于回退。每个渠道一行，同渠道所有版本合并。

### ⚠️ 保留窗口：只留最近 4 批（2026-07-27 用户定稿）

**每次 append 新批次后，必须删掉最老的批次，使表内始终只有最近 4 次更新的记录**（一批 = 一次发布的 4 个渠道行；半发批次同样算一批）。
删除用 Sheets `batchUpdate` 的 `deleteDimension`（`gsheet_mcp.sheets_batch_update`），删完**重新按批次交替上色**（浅蓝/浅橙，最新批与上一批不同色）。
回退只需要近期版本，留太多行反而难查。

| 列 | 内容 |
|----|------|
| A | 日期（YYYY-MM-DD） |
| B | 环境（beta / gold） |
| C | 渠道 bundle_id |
| D | 客户端版本（合并，如 `1.0.* / 1.1.* / ... / default`） |
| E | 回退前 hotfix（有差异时注明，如 `12345 / 12300(default)`） |
| F | 更新后 hotfix |
| G | 回退前 ondemand（当前值） |
| H | 更新后 ondemand（未更新填 `/`） |

旧 hotfix / ondemand 值从 `update-dlc.js --dry-run` 输出或 `entrance-query` 结果取。

**老包线停更后的记法（2026-08-13 起）**：日常只刷 `0.10.*` 分组，回退log / Revision log / 钉钉通知
均**只记 0.10 线**；回退log 的 **D 列须注明「（default未更，老包已强更0.10）」**——
让后来人一眼看出 default 是有意冻结、不是漏更。口径见 SKILL.md「entrance 版本分组规则」。

## Revision log（页签 `X3_Revision log`）

**X3 实际口径（2026-07-20 从实表既有行核准，与 X2 不同）**：
- **安卓 + iOS 都记**（不是 X2 的 android-only）
- **⚠️ 同批次内安卓与 iOS 的 commit 一致时合并为一条**（2026-07-27 用户定稿）：
  平台列写 `安卓+iOS`，版本号列写 `安卓 0.9.4197 / iOS 0.9.3681`，备注合并两个 Jenkins 构建号（`#836(安卓) / #547(iOS)`）。
  commit 不同才拆两行（如某平台重打过、期间分支 HEAD 前进）；G 列仍只记各自 Jenkins 构建号。
  两条都无 revision（待补）时同样合并。
- Revision log **不做数量裁剪**（与回退log 不同），它是长期追溯依据；只做上述去重
- **⚠️ 同样要按批次交替上色**（2026-08-07 补记，此前文档漏写导致长期漏做）：与回退log 同规范，
  一波（同一次发布的安卓、iOS 各行）为一个色块，浅蓝 `BATCH_BLUE` / 浅橙 `BATCH_ORANGE` 交替，
  新批次取与上一批次不同的色。`gsheet_rest.append_revision` 写值后要显式上色，靠继承上一行会导致整片同色
  （实证：Row18~Row36 从 07-27 起断了交替、全蓝）。append 后必须调：
  `gsheet_mcp.format_filled_rows(SHEET_IDS['X3_Revision log'], 起始行, 结束行, 7, bg_hex=...)`
  （注意列数传 **7**，A~G；回退log 是 8 列）。
  ⚠️ **行号以 append 返回的 `Updated range` 为准，不能预算**（2026-08-14 实证：同事并发插了 40~41 两行，
  预算的 40 实落 42，按预算行号上色刷到了同事的批次；上色前重读相邻行确认批次边界）。
- 版本号写**完整形式**（如 `0.10.4088`，非末段）
- 平台列写 `安卓` / `iOS`
- Revision 为短 hash（11 位），来源 Jenkins `x3_android_res_bundle` / `x3_ios_res_bundle` 构建记录

### 🔴 G 列（备注）只写 Jenkins 构建号，默认就这一项（2026-09-20 用户定稿）

用户原话：「为何 Revision log 的 G 列备注内容越来越多？？？没人会看的，就填关键信息就行，密密麻麻全是字」。

**默认内容 = 构建号，一行写完**：

```
Jenkins #943(安卓) / #611(iOS)
```

**只有这三类才允许多写一句**，每句不超过 20 字：
1. **只发了半边**（单平台、某渠道没发）
2. **本波有条目故意没刷**（且不是常态口径）
3. **这一行本身不可信**（revision 是推定的、版本号待核）

**一律不写**（这些是把备注撑成一屏的元凶）：
耗时 / 日志行数 / SVN revision / 判据实证 / 产物文件名 / OTA 链接 / 增量口径与 commit 清单 /
更新内容摘要（发布表 G 列已经有了）/ 待确认事项 / 临时状态 / 下一步计划。

**🔴 根因是工序错位，不是字数**（2026-09-20 用户定稿）：
用户原话——「这部分内容其实是要在包出来的时候就要检测的，有问题的话直接排查解决，
**而不是在更新这一步来检测**」。

⚠️ **不是说这些检测不重要——恰恰相反，它们非常重要，所以必须在出包后立即做完**
（用户 2026-09-20：「没说这部分检查不要，相反，这些基础包常规检测是非常重要的，
但是要在出包后就立即确认，在测试与发布前」）。

四判据 / 编译错误 / 产物名 / OTA 链接 / SVN revision / 增量口径，**全是出包阶段的检测项**：
`build-dlc.py` 跑完当场核，核不过就排查、重打，**不让坏包进测试、更不带着疑问去发布**。
正因为在那一步已经核过，走到 entrance 更新时"这个包合不合格"早有定论，
把当时的检测过程誊进表里**既晚又没用**——它既不能改变已经发生的事，也没人会回头读。

一句话：**取证是闸门，不是记录**。闸门的产物是"过 / 不过"，不是一段要存档的文字。
Revision log 只承担**追溯锚点**：哪天、哪个版本、哪个 commit、谁发的、哪次构建。

**判据**：这张表的用途是**事后追溯"哪天、哪个版本、哪个 commit、谁发的"**，
备注只需要能让人回到构建现场（构建号）。取证明细当时看过就行，不进表——
真要复查，拿构建号去 Jenkins 比读这里的转述可靠得多。

> 脚本侧：`update-dlc.js` 自动写这一行时 `--note` 默认留空，只在你显式传时才填；
> `gsheet_rest.py` 对超长备注会打印警告（不阻断）。

### Revision 正确查法（2026-07-20 实证，勿再犯当天的错）

1. **DLC 构建的 `env_build` 通常是 `dev`，不是 gold**——资源产物不分环境。⚠️ 拿 env_build=gold 过滤会把当次构建全漏掉、误判"无构建记录"（2026-07-20 当天就这么错过一次）。
2. 按**时间+实际 Git 分支+平台**锁定本次构建；`dev_merge_mj` 只在旧历史构建中是 Git 分支，当前构建为 qa 或 master。
3. **版本号↔构建的实证**：拉 `/job/{job}/{n}/consoleText`，找
   `GetVersionCode versionCode:4158` / `Save full version ... version = 0.9.4158.4158`——末段号与 entrance 的 dlc 版本一致即锁定。
4. **Revision 取法**：console 里 `Checking out Revision <40位hash>` 会出现多个（多仓/多分支 checkout），
   取**与构建参数 branch 一致的那个**（可用本地 `git log <branch>` 对照 HEAD）；取前 11 位入表。
   构建的 API actions 里没有 git BuildData，别指望 `lastBuiltRevision`。
5. 真查不到（构建滚动丢失）才留空 + 备注「revision 待补」（表内既有先例）。
- master 老包线历史上实际构建分支为 `qa`，分支列按实际构建分支填并在备注注明口径
  （如「发布表口径master=老包线，实际构建分支为qa」）；无法确认实际分支时填口径分支 + 备注说明

### 两台 Jenkins 别弄混（2026-08-06 实证，见 config.json `jenkins`）

| 机器 | 职责 | 凭据 | 相关 job |
|------|------|------|---------|
| `172.20.110.29:8080` | res_bundle（纯代码/资源 DLC） | admin / Adminpwd99 | x3_android_res_bundle / x3_ios_res_bundle |
| `172.20.110.29:8080` | **整包（正式提审包，2026-09-17 起）** | admin | x3-android-aab / x3-ios |
| `172.20.78.75:8080` | 整包（历史构建，追溯旧 revision 用；当前 Xcode license 未同意不可新打） | tap4fun / Tap4fun99 | x3-android-aab / x3-ios / x3-apk-mono |

- **当前 res_bundle DLC** → 110.29 的对应构建，revision/versionCode 从本次构建 consoleText 取；Git master 不代表已停更的 default 老包线。
- **mj 线常直接用整包版本号发 dlc**（2026-08-06 用户定稿，见 config `_dlc_from_full_package_note`）→ 历史整包在 **78.75** 打（2026-09-17 起正式提审包改走 110.29），
  revision 只能来这台取（res_bundle 机上根本没有对应构建，别误判"无构建记录"）。
  实证：0.27.0 mj 线 = `x3-android-aab #67`(0.10.4268) / `x3-ios #75`(0.10.3715)，HEAD 同为 `617be3ac491`
  （=origin/dev_merge_mj 头），四判据齐（versionCode + build_info 0.10.4268.4268(dev_merge_mj) + manifest 含 4268）。
- 整包 console 里通常**没有** `Checking out Revision <40hash>`，只有 `HEAD is now at <shorthash>`；
  拿 shorthash 回本地 `git rev-parse` 补全 40 位、`git branch -r --contains` 验分支归属。

### CDN 直验 DLC 资源是否落地（2026-08-06 实证，整包线尤其有用）

整包产的 dlc 在 res_bundle 机上查不到 console，用 CDN HEAD 直接确认资源已就位再发：
- cdn base 取自 entrance 条目的 `cdn_url` 字段（如 `https://7731f3f56f1090x3.cdn.a3games.com/dlc`）
- 路径：`{cdn_base}/{platform}/manifest/{main|ondemand|hotfix}/{version}`，**必须带 platform 段**（android/ios），漏了全 404 误判
- HEAD 200 = 已上 CDN，404 = 未产出。实测有区分力（线上在用的 4243/4265/4268 全 200，中间没打的 4266/4267 为 404）
- main 与 ondemand 都应能取到（本次口径两者同步更新）

| 列 | 内容 |
|----|------|
| A | 日期（YYYY-MM-DD） |
| B | 分支（实际构建分支，见上） |
| C | 平台（安卓 / iOS） |
| D | 版本号(hotfix)（完整形式） |
| E | Revision（短 hash，可留空待补） |
| F | 操作人 |
| G | 备注（Jenkins job #编号 / 待补原因） |
