# Gold 发布流程（操作计划确认后执行，正式群通知预览后再确认）

## 步骤 0（2026-08-14 撞车实证新增）：先查当天是否已有他人波次

同一天可能有多位负责人各发一波 dlc（当天实证：李映荷上午已发 4305/3736 并刷了 entrance，我按 Revision log 旧行整理 G 列导致内容重复、iOS 重打还与其撞车）。
发布前必做三查：① 读 `X3_2026` **实时末行**（他人可能已登记当天行）；② 按平台分别读 `X3_Revision log` **各自最近的已发 revision**（同一波两端提交可能不同），作为各自增量起点（G 列更新内容只写 `上一已发rev..本次rev` 的**增量**，别拿自己记忆里的旧基线）；
③ entrance 现值可能已被他人刷新——操作计划的"改前值"一律以**执行当口实时拉取**为准。发现他人同日已发/在发，先与用户对齐节奏再动。

## 步骤 1–7

```text
□ 1. 提取构建通知：实际 Git 分支（qa/master，只用于核 Revision）、平台、版本号、两端各自 Revision；entrance 用 `--entrance-group mainline`，内部映射历史分组键，不从 Git 分支推导
□ 2. 查询目标渠道当前配置（记录旧 main / ondemand），核对主线入口分组的目标条目存在
□ 3. 写入「回退log」（更新前旧值）—— 见 references/release-logs.md
□ 4. 列出操作计划（逐条 改前→改后），等用户明确确认
□ 5. 批量执行 hotfix 更新（gold 必须追加 --confirmed，见下）
□ 6. 写入「Revision log」（安卓+iOS 都记；同 commit 合一行，不同 commit 拆两行，规则见 references/release-logs.md）
□ 7a. 钉钉通知先【预览】（不带 --send，全文打到终端），内容从发布表 G 列完整读取，不省略
□ 7b. 把预览全文给用户过目，确认后才加 --send 发【正式群】—— 详见下节，别只按 7a 就收工
```

### ⚠️ 步骤 7 的唯一停点是「预览确认」，不是「要不要发」

**正确流程：先预览 → 用户过目 → 再发正式群。**

```bash
# 7a 预览（不带 --send，全文打到终端，同时落戳记）
node {SKILL_DIR}/scripts/notify-dlc.js --env goldus3 --versions "..." --content "..."
# 7b 用户看过说 OK 后，原样加 --send
node {SKILL_DIR}/scripts/notify-dlc.js --env goldus3 --versions "..." --content "..." --send
```

🔴 **预览内容必须原样贴进回复正文，不能只留在命令输出里**（2026-09-20 用户要求：
「钉钉预览文案直接展示出来，不要还需要我点击展开这样」）。命令输出默认是折叠的，
用户要点开才看得见 —— 那等于没预览。**跑完 7a 就把全文抄进回复正文的代码块**，
用户扫一眼就能确认，这才是这道闸的意义。

**2026-09-20 口径变更**：原来这一步要求"先发测试群"，但**测试群是发布负责人的私人群、别人没有** ——
那样闸门对其他人是死路，发不出正式群通知。现在通行证是「预览过同一份内容」，人人能走通，
防误发的效果一样（预览会把全文打到终端，由人过目）。
`--test-group` 仍保留给有测试群的人，但**不是必经步骤**。

**当年两个错一起犯**（2026-09-18）：把消息直接打进正式群（不可撤回）；却又在发之前
把已预览的文案端回去问一句「发说一声」，被问「今天有什么特殊吗？钉钉消息的发送流程 skill 里面没写么」。
**判据**：步骤 4 的确认覆盖 5、6、7a——这些不用再问，做就是了；**唯一该停的是 7a 之后**，
把预览全文给用户看，得到 OK 才发 7b。
⚠️ 自测脚本逻辑用 `--self-test`（webhook 走本地黑洞，绝不出网），**禁止拿正式群当靶子**
（当天自测放行分支时又往正式群发了一条垃圾消息）。

## gold 的执行命令——`--confirmed` 是代码级闸门，别漏

```bash
# 步骤 4 出操作计划：gold 不带 --confirmed 时脚本只打印计划、不提交，直接拿它当计划用
node {SKILL_DIR}/scripts/update-dlc.js --env goldus3 --entrance-group mainline --main-android <安卓号> --main-ios <iOS号>
# 步骤 5 用户确认后，同一条命令追加 --confirmed 才真正写入
node {SKILL_DIR}/scripts/update-dlc.js --env goldus3 --entrance-group mainline --main-android <安卓号> --main-ios <iOS号> --confirmed --revision-android <安卓commit> --revision-ios <iOScommit> --git-branch master --operator <姓名> --note-android "Jenkins #<安卓>" --note-ios "Jenkins #<iOS>"
```

`update-dlc.js` 对 `goldus*` 有硬闸门（源码里的 `goldNeedsPlan`）：不带 `--confirmed` 一律退化成计划预览。
所以「只出计划」与「真执行」是同一条命令加不加一个参数的区别——**看到"计划预览，未提交"不是脚本坏了**，
是闸门在起作用，别因此改走手拼 MCP 调用手改。铁律 0 要防的那次违规（2026-07-27 直接改了 10 条生产 entrance），
走的正是绕开这个闸门的手改路径。

## 执行自检规范（2026-07-20 12 条 + 2026-07-22 id=107 SSE 事故实战定型，gold 必须遵守）

1. **改前**：拉每条现值，与操作计划基线逐条核对（main/ondemand 旧值不符 → 该条 SKIP 并报告，不盲改）
2. **改中**：新 bundle_source 基于**现值**构造，只动 main/ondemand，patch 等其余项原样保留
3. **改后**：全量回读，逐条核对落值 + 确认 patch 等未被误动，输出 ✓/✗ 对照表；任何失败如实报告
4. **MCP 通道瞬时错误处理**（2026-11 起 tgs-mcp-call.js 输出 `MCP transport: ...`，脚本自动退避重试；以下为 mcporter 时代记录）（2026-07-22 goldus3 id=107 实证）：返回外层 wrapper 若含 `error: "SSE error: Non-200 status code (405)"`，是通道瞬时错误（非业务错），批量脚本除了看 `content[0].text` 的业务 success 外，**必须识别外层 error 并单独重试**；回读阶段发现✗的条目，用改前基线值单独重跑一次可解决

## 🔴 验脚本逻辑别拿生产环境当靶子（2026-09-20）

改完 `update-dlc.js` 要验闸门/筛选逻辑时，**一律用 `--env goldus9`**（不存在的环境，
用户级 MCP 配置里没有对应 server，任何请求都发不出去），或者对 beta 做。
**不要用 `--env goldus3`**——哪怕不带 `--confirmed` 只读也不要：

- 只读本身无害（gold 不带 `--confirmed` 会强制转 dry-run，代码路径到不了提交），
  但**这是"我确信它只读"的自我担保，不是机制担保**；改错一行就可能变成写。
- 同类事故已有两次：2026-09-18 拿**正式钉钉群**验发送逻辑，连发两条垃圾消息；
  当天又用 `goldus3` 验闸门，虽然真被闸门拦住、线上 22 条一字未动，但用户当场质疑
  「不影响 gold 啥的吧，别给我搞出问题」——**让人需要事后核对，本身就是成本**。

**验证用的环境要选那种"就算逻辑写反了也伤不到任何东西"的**，而不是"我算准了它不会写"。
`notify-dlc.js` 的 `--self-test`（webhook 指向本地黑洞）就是这个思路，
`update-dlc.js` 目前靠不存在的 env 达到同样效果。
