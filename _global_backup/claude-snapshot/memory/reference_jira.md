---
name: Jira API Access
description: Jira REST API 访问配置 - tap4fun 内部 Jira，用于查询 issue、项目等
type: reference
originSessionId: c8c91af7-37ba-4a38-b27d-fffc7da80bcd
modified: 2026-07-24T04:40:15.328Z
---
## Jira 访问信息

- URL: https://jira.tap4fun.com
- 用户: linkang
- 认证方式: Basic Auth (用户名:API Token)

## 调用方式

```bash
curl -u "linkang:DXaUieFe4s2cgObnlH5RxSEX1GFvdx1NMm2NfI" \
  "https://jira.tap4fun.com/rest/api/2/issue/{ISSUE_KEY}"
```

## 常用 API

- 获取 issue: `/rest/api/2/issue/{issueKey}`
- 搜索 JQL: `/rest/api/2/search?jql={jql}`
- 获取项目: `/rest/api/2/project/{projectKey}`

## X3NEW 建 BUG 单规格（2026-07-21 实测）

- X3 项目 key = `X3NEW`，BUG 类型名 = `缺陷/故障`
- POST `/rest/api/2/issue` 必填 5 字段（缺任一会 400）：
  - `customfield_10205` Bug等级：option id `10104=A / 10105=B / 10106=C / 10107=D`，传 `{"id":"10106"}`
  - `customfield_12901` 归属功能：**传字符串 issue key**（非对象）；且只能选带 `labels=测试` 的单——即各需求下的「XX - 测试」子任务（如马戏扭蛋机=X3NEW-2257），选需求单本身会报 "does not fit filter query"
  - `customfield_10206` 预期结果 / `customfield_10207` 实际结果：纯文本
  - `fixVersions`：传 `[{"id":...}]`，未发布版本查 `/project/X3NEW/versions`（0.32.0=id 17300 对应26w35）
- createmeta 查不到 allowedValues（返回空），用现有单的 `/editmeta` 查选项
- 马戏扭蛋机需求树：需求 X3NEW-2243 / 服务器 2258 / 客户端 2259 / 配置 2261 / 测试 2257

## X3NEW 需求树 + 版本（2026-07-24 实测，建需求单/排期用）

- **版本 = 周更**（每周一个，查 `/project/X3NEW/versions`）：0.25.0=07-22 / 0.26.0=07-29 / 0.27.0=08-05 …每周+7天，2026-07-24 时最新到 **0.32.0=09-09**；10月版本(0.33+)尚未创建。节日内容**提前于上线做**（马戏节8月上线，扭蛋机需求在 0.26.0=07-29）。
- **需求树标准结构**：1个「需求」(issuetype=需求) + 子任务(issuetype=子任务)，子任务类型 = **服务器 / 客户端 / 配置 / 测试**（4件标配），按需加 **数值 / 用户体验**。命名 = `{节日}-{模块}`（如「马戏团-马戏扭蛋机」X3NEW-2243 → 子任务 2257测试/2258服务器/2259客户端/2261配置）；数值单如「第三只海妖 - 数值」。
- ⚠️ **JQL `issuetype=需求`（不加引号）静默返回 0**——中文 issuetype 名要么 `issuetype="需求"` 加引号，要么不过滤 issuetype、拿全类型结果客户端按 `issuetype.name` 筛。

## 踩坑

- ☠ JQL 里 `issuetype="缺陷/故障"`（等号也一样）报「域中没有该值」(2026-10-19 再踩)⇒**一律不按 issuetype 过滤**，客户端按 `customfield_10205`(Bug等级)非空或 `issuetype.name` 筛；bash curl 传中文 JQL 会乱码，用 python requests。

- ⚠️ JQL 里用 `assignee=currentUser()` 会返回 **400 Bad Request**（本 Jira 实例不认）。查"分配给我的"改用显式 `assignee=linkang`。
- ⚠️ 2026-08-28 实测：JQL 写 `issuetype != "缺陷/故障"` 会报“issuetype 字段中没有该值”，但搜索结果的 `issuetype.name` 实际仍返回“缺陷/故障”。查“排除 BUG”时先不过滤类型拉全量，再在客户端按 `issuetype.name` 排除 `缺陷/故障` / `BUG`。
- ⚠️ JQL 里 `status not in (Done,Closed,...)` 可用，但更稳的是 `statusCategory != Done`（一次覆盖所有完成态，免去枚举各语言/各项目自定义完成状态）。
- X3NEW 从「开发中」点掉的可用动作是 transition `31=提交审核`：需求单通常进入「等待审核」，部分配置/服务器/客户端子任务会直接进入「完成」；提交后经办人可能变化，批量验收必须用本轮 issue key 清单反查，不能继续依赖 `assignee=linkang`。（2026-08-21 马戏节 44 单实测：35 等待审核 + 9 完成）
- X3NEW **缺陷/故障**从「处理中」点“已解决”用 transition `51`，目标为「待验证」。提交前必须展开 `/transitions?expand=transitions.fields`：`fixVersions` 必填；`customfield_12916`（修复端）虽元数据可能显示 `required=false`，工作流仍会拦空值，且它是**多选数组**，格式为 `[{"id":"12607"}]`，不是单对象。选项：`12607=配置 / 12608=服务器 / 12609=客户端`。实证：X3NEW-3200（2026-08-28）。
- curl 直连偶发 SSL handshake 失败（exit 35）；PowerShell `Invoke-RestMethod` + `[Net.ServicePointManager]::SecurityProtocol=Tls12` 可绕过。

## X3NEW 建**子任务**规格（2026-09-10 实测，补需求树用）

- `issuetype` 用 **`{"id":"10003"}`** —— `createmeta` 会返回**两个**都叫「子任务」的类型
  （`10003` 和 `12112`），X3NEW 需求树实际在用的是 **10003**（`12112` 只在 X3NEW-693 这类老单上）。
  **别按名字选，照抄同树already-existing 子任务的 `issuetype.id`。**
- 必填只有 4 个：`summary` / `project` / `issuetype` / **`parent`**（传 `{"key":"X3NEW-xxxx"}`）。
  比 BUG 单（5 个自定义字段）简单得多。
- ☠ **POST 时带的 `assignee` 会被项目默认经办人静默覆盖**（本次建 3403/3404 时 payload 明写
  `assignee={"name":"linkang"}`，建出来经办人却是 `zhourende`，**HTTP 201 不报任何错**）。
  ⇒ **建完必须回读复核**，要改就单独调 `PUT /issue/{key}/assignee`，body `{"name":"linkang"}`，返回 204。
- 新建子任务初始状态是「**打开**」，而同树已有的是「待分配」——状态不齐属正常，别当成建错了。
- `fixVersions` 可以在 POST 里直接带（`[{"id":"17531"}]`，这个不会被覆盖）；
  改整棵树的版本＝对需求单和每个子任务各发一次 `PUT /issue/{key}` `{"fields":{"fixVersions":[...]}}`，
  **父单改版本不会带着子任务一起改**。

### 版本号 ↔ 日期（周更，2026-09-10 查）
`0.32.0=09-09` / `0.33.0=09-16` / `0.34.0=09-23` / `0.35.0=09-30`（id 依次 17300 / 17529 / 17530 / 17531）。
接「ddl 放 N 周后」这类要求时**先换算成日期再挑版本**，别默认沿用单子里已有的那个。

## ☠ 需求单「点不动」的真因＝**工作流只允许经办人本人流转**（2026-09-15 万圣批次实测）

现象：同项目、同 issuetype「需求」、同状态「待分配」(status id=10198) 的单，
有的有 `21→开发中`，有的 `/transitions` **返回空 `{"transitions":[]}`**。

**11 个单一次性对照，相关性 100%**：

| assignee | 单 | 可用流转 |
|---|---|---|
| `linkang`（我） | 3352/3355/3357/3359/3364/3365/3367/3400 | 全部 `21→开发中` |
| `zouhanling`（别人） | 3361/3362/3369 | **全部为空** |

⇒ **`/transitions` 返回空 ≠ 单子锁了 / 你没权限，而是「你不是经办人」**。
排查顺序：先比 `fields.assignee.name`，**别再去猜 fixVersion / 必填字段**
（本次先误判成 fixVersion 为空所致，给 3362 补了 0.35.0 验证——**流转依旧为空，假设被证伪**，已撤回）。

**要点动别人的单**：改 `assignee` 为自己（PUT `fields.assignee` 可改，不受经办人限制），
或请经办人自己点。⚠️ 改经办人＝把单从别人手里接过来，会动别人的工作视图，**先问**。

### 附带结论：X3NEW「需求」工作流**没有「取消/作废」分支**
从「待分配」可用的只有 `21→开发中`；再往后按本文上面那条是 `31=提交审核`→「等待审核」。
全链没有 cancel/won't-do 路径，`resolution` 也**不在 `/editmeta` 的可编辑字段里**（只能由 transition 带出）。
⇒ **「砍掉某个需求」在 Jira 里做不出来**，只能二选一：
① 约定用标记表达（summary 加【已砍】/ 描述写明 / 打 label）——字段编辑**不受经办人限制**，谁都能改；
② 找有管理员权限的人删单或改状态。

**字段编辑 vs 状态流转是两套权限**：本次经办人是别人的 3361/3369，
`PUT /issue/{key}` 改 summary+description **照样成功**，只有 transition 被拦。

## 索引钩子搬来的要点（2026-09-18）
- 建子任务 `issuetype` 必用 `10003`。
- ☠`transitions` 返回空 = 你不是经办人（不是没权限、也不是缺字段）；且需求单没有取消分支 ⇒「砍掉」只能靠标记。
- ☠POST 的 `assignee` 会被默认经办人静默覆盖 ⇒ 建完必回读 + PUT 改。

- PowerShell `Invoke-RestMethod` 会把 `fields.created` 自动转成 DateTime，别 `.Substring()`，用 `([datetime]$x).ToString('MM-dd')`（2026-10-13）。

## 2026-10-13 起建单规格：一个功能 1 张需求单（全流程）
- 用户：「不用那么多单子，一个功能1张就行，现在都是全流程了」⇒ 新需求只建 1 张 `issuetype id=10219 需求`，**不再拆**服务器/客户端/配置/测试子单；描述里写清含哪些环节。
- 建完照旧回读经办人（10-13 建 X3NEW-3731~3742 时 6 张全被覆盖成 zhourende，PUT /assignee 改回）。
- ☠10-13 实测：X3NEW 新建需求单后，**周仁德(zhourende)账号几秒内自动/人工分诊**：先清经办人→指给邹翰翎+状态改「待分配」，部分再改回林康+「开发中」。此时 PUT /assignee 会和分诊打架，**建完等 1 分钟再回读，别抢改**；落到邹翰翎的多是新机制单（疑似要排程序），如实报给用户即可。
- ☠X3NEW 需求单改 DDL：系统 `duedate` 不在界面上（PUT 报 cannot be set），要用 **`customfield_10501` 截止时间**（`{"fields":{"customfield_10501":"2026-11-04"}}`）；开始日期=customfield_10500。（10-13 实测 21 单）

## 2026-10-13 两个坑
- Windows curl 连 jira 返回 000：加 `--ssl-no-revoke`。
- JQL `summary ~ "万圣"` 中文全文检索恒返回 0（不是没单）；按 assignee/创建时间/项目筛再本地过滤中文。

## 🔎 客诉截图里没有玩家 ID 时，用 Jira 找原工单（2026-10-16 AI-42414 实测）
- AICS 客诉会自动建成 `AI-xxxxx` 单（reporter=webservice），description 里带 `server_id / user_id / lang / version / rlevel` 和 iGame 工单链接。
- 查法：JQL `text ~ "<玩家原话里的英文活动名或道具名>" AND created >= "<日期>"`，例如 `text ~ "universal tokens"`，一次就命中。用中文意译去搜往往搜不到。
- 定位到「少发了哪一档」：查 `ods_user_activity_result`，条件 user_id + `reward LIKE '%<道具ID>%'`，用 attribute1 里的 activityCfgID 和 created_at 跟配置改动时间对一下就能看出来（见 [[reference_x3_datain_asset_query]]）。

## X3NEW 缺陷「处理中」可用流转（2026-10-19 实测 3571/3847）
- `51 已解决→待验证`(必填 fixVersions+修复端12916) · `71 无法复现→待验证` · `81 下个版本解决→等待PD审核`(必填 fixVersions) · `91 非缺陷→待PD审核` · `101 不解决→待PD审核` · `151 重复→待验证`；后五个无必填。
- 「配置自洽/显示没错」类机检单走 91 非缺陷，别硬点 51 已解决（会被 QA 打回）。判能不能点：先 `git log --all --grep=<key>` 找修复提交 + 实查 master 现状，别信 Jira 状态。

## 10-21 查询踩坑
- curl 报 `CRYPT_E_REVOCATION_OFFLINE`（HTTP 000）⇒ 加 `--ssl-no-revoke`。
- JQL 里带中文（如 issuetype 名）从 Git Bash 的 curl 传会变乱码 ⇒ 改用 Python `requests`（`verify=False`）。
- issuetype 显示名「缺陷/BUG」在 JQL 里不认（加引号也报"没有该值"）⇒ 不按类型过滤，取回后在本地按 issuetype 名含 BUG/缺陷 筛。
- 「新 BUG」先看：`project=X3NEW AND created >= -1d ORDER BY created DESC`；线上单当前默认经办人 liyinghe、提单人邹翰翎，不一定分给我。
- ☠ 10-23 实测：auto-L2 线上单经办人是李映荷时，我的账号 `GET ?expand=transitions` 返回空，不能点状态，只能评论；只有经办人是我的单（如 3847）才有 51/91 等流转。批量「点掉」前先看 transitions；空的先 `PUT /issue/<key>/assignee {"name":"linkang"}` 转给自己就有了（10-23 用户：「都知道 BUG 了全点掉就行」，3880/3882/3886 实测）。点完会自动流转给提单人（如邹翰翎）。51 已解决的修复端字段要传数组：`"customfield_12916":[{"id":"12607"}]`，传对象报 data was not an array。
- ☠ 2026-11-18 PowerShell 批量 PUT assignee：`[ordered]@{4049=...}` 用整数键时 `$map[$k]` 按位置取值，结果是空，8 张单被清成未分配。键一律写成字符串，或者用数组对；PUT 之后必须回读 assignee.name。changelog 的 created 是 DateTime 类型，不能直接 Substring。
## X3NEW 新建需求单会被周仁德手动改经办人（2026-11-18 实测）
- 建完需求单几分钟内，zhourende（周仁德）会**手动**把需求单和配置子任务改成他分给的人（这次是邹翰翎），测试子任务改成李映荷。变更历史里操作人是他本人，不是系统自动分诊。
- 用户要指定经办人时，用 PUT `/issue/<key>/assignee` 传 `{"name":"zhangli"}` 改回去，回读不会被系统改回；但要让用户跟周仁德打个招呼，否则他可能按自己的分工再改。
- ☠PowerShell 有序表用整数键取值会取到空，PUT 传空名字会把单子变成「未分配」，变更历史会多两条。批量改先 dry-run 打印出要传的名字。

## 11-18 建需求单实测（X3NEW-4049/4051/4053/4054）
- 用 `issuetype id=10219` 建需求后，Jira 会在同一秒自动带出「- 配置」「- 测试」两张子任务（10003，reporter=zhourende）⇒ 不用手建子任务。leader 要求补服务器 / 客户端子任务时，先按用户 10-13「一个功能 1 张、全流程」回报。
- 约 90s 内会被分诊：需求单和配置子任务的经办人改成 zouhanling，测试子任务改成 liyinghe；POST 时写的 zhangli / linkang 都被覆盖。不抢改，回报给用户定。张力的用户名＝`zhangli`。
- 11 月同批的需求单 fixVersions 全空 ⇒ 节日需求单不挂版本是现状，没有可抄的版本号。
