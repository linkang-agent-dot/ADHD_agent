# C040 圣诞 W3 Beta DLC 推进报告（T0029）

> **岗位**：`dlcpush`（beta DLC 推进 · 只动 beta/测试服，不动 gold/正式服，不改服务器时间）
> **更新日期**：2026-12-22 10:15（2026-12-21 21:08 初版因 TGS SSO 过期 ask；2026-12-22 10:07 本人完成 SSO 授权后复跑，已完成 beta entrance 切换、公网回读及 330 活动复核，现 `pass` 交真机 DLC 验证岗）
> **上游依据**：[dlc_scan.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0021/dlc_scan.md)（T0021）、[dlc_real.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/dlc_real.md)（T0023）、[返工记录.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0028/返工/返工记录.md)（T0028）

---

## 一、阻塞与边界汇总（首行给真机岗与本人）

1. **【长期阻塞 · 圣夜截击】协议 `2703→2704` + `CenterServer` 非热更改动 + 主活动 `10072513/514` `IsOn=0`**：
   - **缺什么**：master 与任何 DLC 均无圣夜截击代码/配置；另线 [!7633](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7633)（→ `dev`）目前有冲突且流水线 `failed`；需服务端整版停服部署（本岗按规矩不做）。
   - **谁能解 & 最小步骤**：跟车负责人于 12-23 前解 `!7633` 冲突合入 `dev`/按排期整版部署并置 `IsOn=1`，再开 beta 330 活动。
2. **【并行状态提示 · `!7930` / `!7929` 尚未合入 `master`】**：
   - 2026-12-22 10:10 实查 GitLab API：T0028 产出的修复 MR [!7930](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7930)（含 S1 开卡包同步、稀有卡裁边、猎雪德语、典藏返场及 `GameServer.Hotfix` 服务端热更）和 [!7929](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7929)（仅 Editor）均为 `opened / Draft`（`T0044` MR 审查岗正在并行审查，未合入 `master`）。
   - 因此当前 beta DLC **`0.10.5169`**（`master` `15aa421b`）**已包含** 12-21 下午 30 条圣诞 W3 客户端大单（大富翁视频分段加载、典藏返场演出/特效按需、圣夜号预载等），但**尚未包含 `!7930` 修复**，beta 330 也暂未做 `!7930` 服务端热更。
   - **本轮可立即验证**：老包 `0.10.5133` + DLC `0.10.5169` + Beta 330 已就绪，真机岗可直接补测 **鉴藏册（`10072301`）、限时抢购第 3 轮（`10072161`）、跨年折扣第 2 轮（`103748`）**，并复核 `5169` 中的大富翁分段加载与典藏返场新演出。待 `!7930` 合入 `master` 后，再走新一轮 beta DLC + beta 330 热更复查 `!7930` 修复项。

---

## 二、Beta DLC 构建与 CDN 核验（已就绪）

### 1. 版本选择说明（2026-12-22 10:10 复核）
- 复核 `master` 12-21 20:25（`15aa421b`）至今的提交：仅新增 2 条非圣诞 W3 活动提交（`750bf141` 海螺 AI 聊天 gold 内网地址、`eca0d8c5` Android 老角色主城底栏分帧挂接红点），且无更新的 `master` beta DLC job；`!7930` 尚未合入。
- 因此直接采用昨晚已打出的全量 Android beta DLC **`0.10.5169`**（含 12-21 下午 30 条圣诞 W3 客户端提交），不重复占用 CI 队列。

### 2. Beta DLC 取证

| 平台 | 版本号 | GitLab Job / Pipeline | 分支 & Commit | 构建参数 | 状态与核验 |
| --- | --- | --- | --- | --- | --- |
| **Android（本次切换目标）** | **`0.10.5169`** | [Job #193285](https://git.tap4fun.com/x3/x3-project/-/jobs/193285) / [Pipeline #95151](https://git.tap4fun.com/x3/x3-project/-/pipelines/95151) | `master` `15aa421b680882f43efdab2753bddc057e3b75b4` | `android/beta/all`, `sync_dlc_to_svn=true`, `channel=gplay` | **SUCCESS（804s）**；0 编译错误、0 裸 Exception；`DLC/Android/0.10.5169/Upload: 4 manifests` |
| **iOS（参考）** | **`0.10.4145`** | [Job #191769](https://git.tap4fun.com/x3/x3-project/-/jobs/191769) | `master` `fd2e8a6e` | `ios/beta/all`, `sync_dlc_to_svn=true` (`publish_ios_dlc_backup`) | SUCCESS（27.1m）；`DLC/iOS/0.10.4145/Upload: 4 manifests` |

### 3. Beta CDN 探测实证（2026-12-22 10:12 复核，含 `9999` 404 对照）

探测路径模板：`{cdn_base}/{platform}/manifest/{main|ondemand|hotfix}/{version}`

| CDN 域名 | 平台 / 版本 | `main` | `ondemand` | `hotfix` | 说明 |
| --- | --- | :---: | :---: | :---: | --- |
| `7731f3f56f1090x3.cdn.a3games.com/dlc`（主包 / iOS） | **android `5169`** | **200** | **200** | **200** | 主包域全齐 ✅ |
| `7731f3f56f1090x3.cdn.a3games.com/dlc`（主包 / iOS） | android `9999`（对照） | 404 | 404 | 404 | 探测有区分力 |
| `24d2aa6adbbdlcx3.cdn.a3games.com/dlc`（安卓 ru） | **android `5169`** | **200** | **200** | **200** | ru 域全齐 ✅ |
| `24d2aa6adbbdlcx3.cdn.a3games.com/dlc`（安卓 ru） | android `9999`（对照） | 404 | 404 | 404 | 探测有区分力 |

---

## 三、Beta Entrance 更新记录（精确点名，改前 → 改后 + 独立回读实证）

- **工具通道**：`TGS_MCP_CONFIG=%USERPROFILE%\.mcporter\mcporter.json` → `doctor.py` 验明 `TGS beta 已登录`。
- **执行命令**：
  ```powershell
  node "C:\Users\linkang\.claude\skills\agent-skill-x3\qa\x3-dlc-update\scripts\update-dlc.js" --env beta --bundle-id com.a3.tavernlegend.googleplay --id 292 --main 5169
  ```
- **精确变更明细（仅改 C040 测试母包 `0.10.5133`，未动他人测试条目如 `0.10.5051`/`0.10.5172`）**：

| 渠道 `bundle_id` | 条目 ID | `client_version` | 改前 `bundle_source` | 改后 `bundle_source` | 核验状态 |
| --- | :---: | :---: | --- | --- | --- |
| `com.a3.tavernlegend.googleplay` | **`292`** | **`0.10.5133`** | `main=5154 (ut3)`, `ondemand=5154 (ut1)` | **`main=5169 (ut3)`, `ondemand=5169 (ut1)`** | **脚本回读通过 + 公网 gateway2 回读一致 ✅** |

- **公网 gateway2 独立回读原文**（2026-12-22 10:13，`GET https://9058af16802e2fx3-tgsbeta.a3games.com/tgs/gateway2/entrance?client_id=x3:0.10.5133&bundle_id=com.a3.tavernlegend.googleplay`）：
  ```json
  {
    "client_version": "0.10.5133",
    "bundle_id": "com.a3.tavernlegend.googleplay",
    "cdn_url": "https://7731f3f56f1090x3.cdn.a3games.com/dlc",
    "bundle_source": [
      {"name": "ondemand", "version": "5169", "update_type": 1},
      {"name": "main", "version": "5169", "update_type": 3}
    ]
  }
  ```
- **其他渠道说明（未修改）**：
  - `com.tap4fun.x3.ru`：beta 无 `0.10.5133` 独立条目（最新为 `0.10.5127 id=288`），未擅自刷；
  - `com.a3.tavernlegend.appstore` / `com.tap4fun.x3.ru.appstore`：本轮无指定 iOS 测试母包，若后续需补测 iOS，可按实际母包 `cv` 精确点名切至已全 200 的 `0.10.4145`。

---

## 四、Beta 330 服状态与 W3 活动实时复核（2026-12-22 10:14 只读 GM 实证）

### 1. 服务器时钟（未改动）
- 只读 GM `getservertime`（`server=330, uid=16809`）：
  `CurServerTime: 2027-02-25/16:56:08, ServerOpenDate: 2026-10-20/09:15:11, passDay : 128, passWeek: 18`（服务健康，逻辑时间自然推进）。

### 2. W3 全部 8 项活动实时在线状态（`printserveractivitybycfgid`）

| # | 活动名 | `cfgId` | 330 实时实例 ID | 生效窗口（UTC） | 状态与说明 |
| :-: | --- | :---: | --- | --- | --- |
| 1 | 异族大富翁·圣夜猎雪 | `10072421` | `7719981759326584832` | `2027-02-20 09:55:08 ~ 2027-02-27 09:55:08` | **在线 ✅**（已开不重开） |
| 2 | 圣夜纪念册 S1 | `10072431` | `7719981755031617545` / `7721591749292326912` | `02-20~02-27` / `12-01~04-29` | **在线 ✅**（注：330 存在 2 个重叠实例，属测试服历史环境） |
| 3 | **圣夜永冬鉴藏册** | `10072301` | `7721730622764875776` | `2027-02-25 03:02:35 ~ 2027-03-04 03:02:35` | **在线 ✅**（本轮重点补测） |
| 4 | 船长的酒窖·圣诞版 | `109301` | `7719981763621552128` | `2027-02-20 09:55:08 ~ 2027-02-27 09:55:08` | **在线 ✅** |
| 5 | 典藏返场转盘 | `106903` | `7719981767916519424` | `2027-02-20 09:55:09 ~ 2027-02-27 09:55:09` | **在线 ✅**（本轮在 `5169` 复核演出） |
| 6 | **限时抢购·第 3 轮** | `10072161` | `7721730648534679552` | `2027-02-25 03:02:40 ~ 2027-03-04 03:02:40` | **在线 ✅**（本轮重点补测） |
| 7 | **跨年折扣·第 2 轮** | `103748` | `7721730670009516032` | `2027-02-25 03:02:45 ~ 2027-03-04 03:02:45` | **在线 ✅**（本轮重点补测；注意下方 `103747` 冲突窗口） |
| — | （对照）圣诞折扣·第 1 轮 | `103747` | `7719981776506454016` | `2027-02-20 09:55:11 ~ 2027-02-27 09:55:11` | **仍在运行 ⚠️**（距结束尚有约 41 小时） |
| 8 | 圣夜截击 | `10072513` | — | — | **未开（阻塞，`errCode=1017012`）** |

### 3. 跨年折扣 `103748` vs `103747` 共用券 `1278`/`1279` 冲突提示（给真机岗）
- `103747` 结束时间 `2027-02-27 09:55:11 UTC`（距 330 当前逻辑时间约 **41 小时**）：
  1. 结束前，常规验证 `103748` 入口、背景/文案/倒计时、登录领券（`3748101`）、可用券礼包展示、德语显示**完全可测**；
  2. 结束前用券返券计数归属 `103747`（`GiftMeta.CouponRebate.FindRunningCouponRebateActivity` 取最早结束活动）；结束瞬间 `103747` 会因 `HasOtherRunningInstanceOfCfg` 只按同 `cfgID` 判重而触发 `RecycleActivityItem` 清零共用券 `1278`/`1279`。若要测返券上限或超过 `02-27 09:55` 再测，需先下掉 `103747`。

---

## 五、交接给真机 DLC 验证岗（`dlcreal`）的验收清单

1. **版本身份核对**：使用线上安卓老包 `com.a3.tavernlegend.googleplay` **`0.10.5133`** 连 beta，预期 logcat 应拉取 `main = 5169`、`ondemand = 5169`；
2. **本轮必测项**（330 服，逻辑时间 `2027-02-25 16:56+ UTC`，`uid=16809` 重登即可刷出新开 3 活动）：
   - 补测 3 项未覆盖活动：**圣夜永冬鉴藏册（`10072301`）**、**限时抢购·第 3 轮（`10072161`）**、**跨年折扣·第 2 轮（`103748`）**（含德语）；
   - 复核 `5169` 新增的 `master` 提交：异族大富翁首进分段视频加载与首领清理、典藏返场新演出与按需视频、船长的酒窖/典藏返场德语；
3. **本轮暂不验 / 待下轮项**：
   - **圣夜截击**（全阻塞，需整版停服部署，待 12-23 跟车后另测）；
   - **`!7930` 修复项**（S1 开卡包即时同步、`UIRankTemplate_New` 去报错、稀有卡裁边、猎雪德语补键、跨年日期、典藏返场修复与服务端热更）目前仍在 `T0044` 审查未合入 `master`，待合入后再由下一轮 `dlcpush` 打新 beta DLC + beta 330 热更供真机复查销项。
