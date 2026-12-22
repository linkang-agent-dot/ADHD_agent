---
name: x3-dlc-update
description: X3 DLC构建+hotfix发布与TGS客户端入口版本更新SOP，覆盖 dev/beta/goldus1/goldus3/goldus5。触发：用户说"开始打正式dlc"/"打dlc"/"构建dlc"/"dlc更新"/"发布dlc"/"beta发dlc"/"gold发dlc"/"热更"/"更新hotfix"/"批量改hotfix"/"更新安卓包"/"更新iOS包"/收到X3构建通知截图要求发版。仅X3，X2请用x2-tgs-skill。
---

# X3 DLC 热更发布 SOP

> 🟢 **第一次用这个 skill？先读 [QUICKSTART.md](QUICKSTART.md)** —— 一条命令体检、术语表、
> 从打包到钉钉的一条龙、报错分诊表。本篇是完整规则，遇到具体问题再来查。
> 开工前先跑 `python scripts/doctor.py`（只读，把跑到一半才发现的问题提前暴露）。

本 skill 把"批量更新各渠道 hotfix 版本 + 钉钉通知 + 发布表登记"串成可执行流程，
底层 TGS 调用：**2026-11 起 mcp-tgs（v0.0.9+）移除了 mcporter**：TGS 服务器条目放在客户端**用户级** MCP 配置里（Claude Code `~/.claude.json` / Cursor `~/.cursor/mcp.json`），`update-dlc.js` 经 `scripts/tgs-mcp-call.js` 读同一份配置直连，与对话共用同一 `X-TGS-ACCESS-KEY` 和登录态。**不再需要装 mcporter，也不再读 `~/.mcporter/mcporter.json`。**

## 先认模式：X3 前端更新常见的三种

| 这次要做什么 | 模式 | 打什么 | 动不动线上老条目 |
|-------------|------|--------|----------------|
| 出新包上商店/提审，不给老版本发热更 | **A 仅整包** | 整包 job（110.29） | **不动**，只新建该整包自己的条目 |
| 不出新包，只给已装包的人推热更 | **B 仅 dlc** | `build-dlc.py`（res_bundle） | **刷** |
| 出新包，同时用这个号给老版本发热更 | **C 整包+同号 dlc** | 整包 job，**不跑 build-dlc.py** | **刷**，但该整包自己的条目当波 SKIP |

**三种的打包 job、entrance 动作、钉钉抬头都不同，认错会漏更或误刷。**
⚠️ 这三种覆盖日常绝大多数情况，但**不是全部** —— 遇到对不上号的（补发单渠道、回退、
只改某个条目等），别硬套，先跟发布负责人确认这次要动什么。
完整对照（每种的命令、entrance 刷哪些跳哪些、三张表怎么登记、钉钉模板原文）见
**references/release-modes.md** —— 新人先读那一篇。

## 🔴 铁律 0：生产环境（gold*）写操作前，必须先出「操作计划」并等用户显式确认

**任何** gold 环境的 entrance 写操作（含"只更 mj""只发一条""补一条"等半发/小改），执行前**无一例外**先做两件事：

1. 拉线上现状核基线 → 输出【改前→改后】逐条操作计划，标注【⚠️ 生产环境】
2. **停下等用户回复"确认执行"（或等价明确批准）才动手**

**确认闸每一波都要重新过**：哪怕改动只有 1 条、哪怕基线你觉得有把握、**哪怕上一波刚确认过同类操作**。
用户批准的是"做这件事"，不是"免去后续的计划确认"——同一天的第二波、追加一条、补发一个渠道，
都要重新拉现状、重新出计划、重新等确认。

> 脚本层对应闸门（2026-09-20 起共三道）：不带 `--confirmed` 只出计划并落戳记；`--confirmed` 时
> 逐条核对现值与计划里的改前值；提交后按渠道回读核对落值。详见本页「Gold 环境」节。
> **用 update-dlc.js 走，闸门自动生效；手拼 MCP 调用（对话里直调 gateway2 / 自写脚本）改 entrance 则完全没有闸门**——2026-07-27 那次违规走的就是后者。
> "先更到 gold"这类祈使句 = 让你进入发布流程，NOT 让你跳过确认闸。beta/dev 可直接执行、不强制此闸。
> （2026-07-27 违规实证：用户说"两个mj的dlc先更到gold"，我直接改了 10 条生产 entrance 才补报，
> 虽结果核对无误但跳过了此闸。）

## 与 mcp-tgs 的分工

| 能力 | 归属 |
| ------ | ------ |
| TGS 认证 / 路由 | mcp-tgs 远程 MCP 服务；配置与登录按 mcp-tgs SKILL.md（用户级 MCP 配置 + `X-TGS-ACCESS-KEY`）。脚本经 `scripts/tgs-mcp-call.js` 直连（2026-11 起，无 mcporter） |
| entrance 查询 / 部分更新 | 由 `update-dlc.js` 直接调 TGS 的「客户端入口配置查询 / 部分更新」 |
| DLC 批量改 hotfix 编排、钉钉通知、发布表登记、回退log/Revision log | **本 skill** |

> 本 skill 不碰 client_id / gate_addr / Name Server / JWT；X3 的渠道细节（bundle_id / 版本 / CDN）**运行时从 TGS 动态拉取**，脚本不预设、不许凭空编造。

## 🟢 新人第一次用：AI 主动代劳，别让人自己折腾

跑 `python scripts/doctor.py`，凡是它报出来的**环境类**阻断项，**问用户一句、得到许可就直接做掉**，
不要把命令甩给用户自己敲：

| doctor 报什么 | AI 该怎么做 |
| ------ | ------ |
| Node 版本过低（缺内置 fetch） | 问一句 → 升级到 Node 18+ |
| Python requests 缺失 | 问一句 → `pip install -r requirements.txt` |
| 用户级 MCP 配置缺 `mcp-tgs-*` server | 问一句 → 按 mcp-tgs SKILL.md 步骤 2 写进**用户级**配置（不要写项目目录），**URL 是固定的**：<br>`mcp-tgs-beta` → `https://5d3b60db275d2tgs.beta.tap4hub.com/tgs/mcp-tgs/mcp`<br>`mcp-tgs-goldus3` → `https://tgsus3.a3games.com/tgs/mcp-tgs/mcp`<br>Claude Code：`claude mcp add --scope user --transport http mcp-tgs-beta <URL> --header "X-TGS-ACCESS-KEY: <UUID>"`；Cursor：`~/.cursor/mcp.json` 的 `{"mcpServers":{"<名>":{"url":"<URL>","headers":{"X-TGS-ACCESS-KEY":"<UUID>"}}}}` |

**这两样不能代劳，必须人给 / 人做**：
- **TGS access key**（36 位 UUID）—— 是本人的登录凭据：`uuidgen` 生成一次后长期复用（换 key 就要重新登录），不许抄别人的
- **TGS 登录** —— 把脚本打印的登录 URL 原样给用户，等他在浏览器登完再继续

## 首次使用前置（关卡）

**关卡 0 — config.json 已填好，clone 下来就能用**：channels / Jenkins 凭据 / 钉钉群 / gsheet 表都是内网共用的真实值，
正常**不需要改、也不需要建 `.env`**（文件里搜到的 `<kind>` / `<version>` 是注释里的路径模板，不是待填占位符）。
只有换机改路径、连别的 Jenkins、发到别的群时，才用 `.env` 覆盖（变量见 `.env.example`），见本页「Secrets」节。

**关卡 1 — 确认环境**（不得猜测）：只接受 `dev` / `beta` / `goldus1`(=gold) / `goldus3` / `goldus5`。生产环境（goldus*）写操作标注【⚠️ 生产环境】。

**关卡 2 — 验证 TGS 登录**：

> 🔑 **还没有 TGS 权限的人**：需要 `console.tap4hub.com` 账号 + **x3 项目**权限，
> **beta 和 goldus3 两个环境都要**，**走钉钉审批申请**。提前办——没这个权限
> 打包能打、但 entrance 一条都改不了，等于发不出去。


TGS 通道：`update-dlc.js` → `scripts/tgs-mcp-call.js` → 用户级 MCP 配置里的 `mcp-tgs-<env>`（查找顺序：`TGS_MCP_CONFIG` 指定文件 → `~/.claude.json` → `~/.cursor/mcp.json`；`TGS_MCP_CLIENT=claude|cursor` 可强制其一）。对话里登录过，脚本就不用再登。

```bash
# beta 显式带 --dry-run，只查询不提交，用于验证通道和登录态
node {SKILL_DIR}/scripts/update-dlc.js --env beta --entrance-group mainline --main-android 1 --main-ios 1 --dry-run
```

返回 `TGS 未登录` 时，脚本会打印登录 URL，原样给用户，等其浏览器授权后再继续。
⚠️ 那个页面上有两个按钮，**要点「SSO 授权」**（不是「密码登录」）。
**登录有效期 3 天**（2026-09-20 平台把原来的几小时延长到 3 天），过期是常态不是故障，照上面处理即可。
只配要用的环境（X3 一般是 `mcp-tgs-beta` / `mcp-tgs-goldus3`），其余环境用到时再加；同一账号在多台机器用不同 key 登录同一环境，可能互相顶掉登录态。

## entrance 版本分组规则（2026-07-20 起，goldus3 实测口径）

### 🔴 构建分支与 entrance 分组已解耦（2026-08-21 用户定稿）

**`dev_merge_mj` 已合入主分支，git 侧不再存在分支差异**：构建 dlc 只用 **`master`**（qa 分支 2026-11-03 下线冻结，从 qa 打会拿到旧内容，脚本会拒绝）。
entrance 侧分组口径仍按主线。日常命令统一用 **`update-dlc.js --entrance-group mainline`**；脚本内部映射到
config.json 的历史键 `dev_merge_mj`，并据现网 channel 的历史备注纳入对应条目。这个键**不是 Git 分支**；旧 `--branch dev_merge_mj` 仅保留兼容，不能改成 Git 的 `qa` / `master`。

- 日常发 dlc **只刷 `0.10.*` 分组**；`default` 条目（老包线）2026-08-13 起停更，不动、不删；不要用历史版本号判断是否纳入
- 构建通知里 `0.9.4158` 这类数字 = 客户端线前缀（0.9=老包线 / 0.10=主线）+ 本次 DLC 版本号（末段 4158）

| 分组键（config.branches） | 归属条目 |
| ------ | --------- |
| `master`（老包线，**已停更**） | `default` 条目 |
| `dev_merge_mj`（主线，**键名是历史遗留**） | `0.10.*` 通配条目 + channel 备注含 `dev_merge_mj` 的条目 |

🔴 **`0.9.4058`（goldus3 id=106/107）跟着主线一起刷，不要每波都问**（2026-09-21 用户定稿，
原话「12条都刷，为什么要一直问」）。它 cv 不匹配 `0.10.*`、是靠 channel 备注纳入的，
但口径已定：**每波正常刷，与 `0.10.*` 同版本**。脚本只做一行 `ℹ️` 提示、不再要求单独确认。
（09-20 那波它落后三波被一并跟上，09-21 起与主线同步。）

**规则**：① 日常发 dlc **必须带主线入口分组键**（`--entrance-group mainline`）；`--branch master` 是已停更的 default 组，脚本会硬跳过；严禁无分组全量刷（确需全量显式加 `--all-versions` 并向用户说明风险）；
② **ondemand 与 main 同步更新**到同一版本（仅更新已存在的 ondemand 项，不补建；显式传 `--ondemand` 可覆盖）；
③ **条目缺 main 项时补建** `main=本次版本, update_type=3`；patch 项一律不动；
④ **`com.a3.tavernlegendmj1.googleplay`（安卓mj包）永久排除**（版本线冻结 4028）；
⑤ gold 排除规则优先：cv=0.5 patch 测试专用、iOS 提审条目（默认跳过，`--include-review` 才纳入；动前单独确认）；
⑥ 分组口径变化（如新增客户端线）时**先改 config.json 的 `branches` 再发**。

## 从构建通知截图提取字段

- 构建通知的 `分支` → 只用于确认实际 Git 提交来源（master；11/03 前的通知可能写 qa）；**不能**拿它决定 entrance 的 `--branch`。日常入口固定使用主线分组键 `dev_merge_mj`（仅是历史键名），再按当前条目核实目标范围
- `平台` → android / iOS；`版本号` 末尾数字 → hotfix；`Revision` → 完整 commit hash（填发布表 / Revision log 用）

## 构建正式 DLC（触发词："开始打正式dlc"）

`python {SKILL_DIR}/scripts/build-dlc.py`（默认 master 双平台入队 + 等结果取证；`--no-wait` 只入队）。
核心设计：一次性全点进 Jenkins FIFO 队列，不靠脚本常驻监控（2026-07-27 定稿，监控进程一断后续构建就再也不会被触发）。
**不是每版都打 res_bundle**——主线可能直接用整包版本号发 dlc（整包机见下注）。详见 references/build-dlc.md（含 jolt 取证、Unity 假成功、queue-404、单平台补打、整包线）。
自 2026-11-20 起，正式 DLC 固定在同一台机器打（即 29；31 是 29 的 mac-mini 节点，iOS 包跑在上面）：跨机 bundle 不一致（实测同提交 29 vs 75 差 314 个包约 740MiB，换机打玩家要重下未改动资源），跨机锁只保提交不保一致，Cache Server 未经 manifest 比对确认一致前不换机。上传时见 `already locked by '...'` 属正常跨机排队。

🔴 **构建成功后的两个动作是自动的，不等用户开口**（2026-09-21 用户定稿）：
① 四判据 + 三补核取证；② 紧接着跑 `collect-changes.py` 出本波改动清单（带提交者）并呈给用户逐条确认。
清单**只是呈给人过**，写不写进发布表要等用户点头 —— 见「Beta 环境」段的红框。

## 执行流程

### Beta 环境（两步，可直接执行）

#### 🔴 配 beta 前必须先问「母包版本 + 渠道」（2026-09-20 用户定稿）

**beta 没有通用的"固定几条"。** entrance 条目按 `client_version`（母包版本）分，
**每个人手上装的测试包不一样，要更的条目就不一样**——照抄别人的 id 必然配错条目。
所以每次配 beta 之前先问到这两件事，问到了再动：

1. **你手上装的母包版本是多少？**（游戏里的版本号 / `0.10.xxxx` 那个整包号）
2. **哪个渠道？**（安卓主包 / 安卓ru / iOS主包 / iOS ru）

拿到答案 → `客户端入口配置查询` 该 bundle_id → 找 `cv` 等于那个母包版本的条目 → 更它的 main/ondemand。
**安卓 + iOS 双端都要配**（2026-09-11 用户定稿：「每次安卓、iOS 双端都要配了先测」；
此前只配安卓两条、iOS 漏配，已被要求纠正）。beta 不走 `update-dlc.js` 的分组过滤，按 id 精确改。

> **示例（陈小丽本机当前在用的母包，别人不要照抄）**：安卓 0.10.4302 / iOS 0.10.3715 →
> `com.a3.tavernlegend.googleplay` id=84（另有 `patch 4312(ut2)` **一律不动**）、
> `com.tap4fun.x3.ru` id=139、`com.tap4fun.x3.ru.appstore` id=126。
> 换个人、或她自己换了测试包，这三个 id 就全变。

⚠️ **两端的 cv 往往不是同一批整包**（上例安卓 4302 属 0.28.0、iOS 3715 属 0.27.0），
**别想当然从安卓推 iOS 该配哪条**；iOS 主包上可能根本没有与 ru 对应的那个 cv。
⚠️ 有些条目**只有 ondemand、无 main**（如 0.32.0 那批 cv=0.10.3800 的），
按 `rules.append_missing_main` 补建 `main=<本次版本> ut3`。

配前必验：**该条目 `cdn_url` 里每个域名** × `{main,ondemand,hotfix}` × 本次版本号全部 200
（对照一个不存在的版本号应 404，否则探测无区分力）。beta 两渠道域名分别是
`7731f3f56f1090x3.cdn.a3games.com`（主包 / iOS）与 `24d2aa6adbbdlcx3.cdn.a3games.com`（安卓ru）。
⚠️ **SVN commit 完成后 CDN 还要 3~8 分钟才齐，且主包域先于 ru 域约 1~2 分钟到**（4448 / 4454 两波实证），
ru 域短暂 404 是同步时差、不是故障；用户明确说「先配」时可以不等 CDN，但要告知此刻重登会拉不到资源。


```text
□ 0. 【出包后自动做，不等用户开口】跑 collect-changes.py 出清单并呈给用户逐条确认（见下方红框）；
     用户点头后才写发布表（references/prefill-sop.md）
□ 1. 问到母包版本 + 渠道
□ 2. 按母包版本和渠道逐条更新 beta 入口的 main/ondemand
```

#### 🔴 出包即自动出清单；填表在配 beta 之前，且要逐条确认提交者（2026-09-21 用户定稿）

**顺序是硬的：出包 → 理内容 + 填表 → 配 beta 给人测。** 不是测完了再补表。
理由：包已经打出来、entrance 还没配的这个窗口，**是最后一个能把不该进的东西拦下来的位置**；
一旦配了 beta 甚至发了线上再发现有误提交，就只能回退。

🔴 **这一步不等用户开口。** 构建成功、四判据核过之后**立刻自动跑**
`python {SKILL_DIR}/scripts/collect-changes.py --from <上波commit>` 并把清单呈给用户 ——
用户不需要说「整理更新内容」。
🔴 **但填表要等用户确认。** 清单只是摆出来给人过，**AI 不得自行写进发布表**；
用户确认了哪些该记、措辞无误，说了「填表」才写。

清单出来后，**每一条都要落实到人**，逐条问清三件事（拿不准就直接去问提交者本人，不要替他假设）：

1. **提交者是谁** —— 清单里 `%an` 那列，AI 整理时必须原样带上，不许只给功能描述
2. **他自己验过没有** —— 本波 dlc 的负责人要挨个确认过；没验过的标出来，别默认"提了就是测过了"
3. **该不该进这一波** —— 误提交、没提测完、遴选错分支的，在这一步拦下

确认结果要**当面给用户看**（谁提的 / 验没验 / 要不要），不是 AI 自己判完就填表。

```bash
# beta 按查询得到的条目 ID 和渠道逐条操作；每个测试者先核对母包版本。
node {SKILL_DIR}/scripts/update-dlc.js --env beta --bundle-id <目标渠道bundle_id> --id <核对后的条目ID> --main <本端版本号> --dry-run
node {SKILL_DIR}/scripts/update-dlc.js --env beta --bundle-id <目标渠道bundle_id> --id <核对后的条目ID> --main <本端版本号>
```
安卓、iOS 按各自母包版本与渠道分别查询、分别操作；没有固定 ID，也不对 beta 用入口分组批量刷。

`update-dlc.js` 行为：遍历 config.channels（跳过 `excluded`；或 `--bundle-id` 指定单渠道）→ entrance-query 拉全部条目 →
按 `--branch` 只保留该分组归属条目 → gold 排除规则 → 替换 bundle_source 里的 main+ondemand（缺 main 补建 ut3；其余字段原样保留）→ 逐条提交。

### Gold 环境（计划经用户确认后执行；正式群通知预览后再确认）

```text
□ 0. 查当天是否已有他人波次（读 X3_2026 实时末行 + Revision log 安卓/iOS 各自最新行 + entrance 现值）
□ 1. 提取构建通知：分支 / 平台 / hotfix / Revision；整理更新内容先跑 `collect-changes.py`
□ 2. 查询目标渠道当前配置，核对主线入口分组的目标条目存在；构建 Git 分支不决定入口分组
□ 3. 写入「回退log」（更新前旧值）
□ 4. 列出操作计划（逐条 改前→改后），等用户明确确认
□ 5. 批量执行 hotfix 更新（gold 必须追加 --confirmed）
□ 6. 写入「Revision log」
□ 7. 发送钉钉通知（内容从发布表 G 列完整读取，不省略）
```

```bash
# 步骤 4 出操作计划（不带 --confirmed 只打印计划、不提交，直接拿它当计划用）
node {SKILL_DIR}/scripts/update-dlc.js --env goldus3 --entrance-group mainline --main-android <安卓号> --main-ios <iOS号>
# 步骤 5 用户确认后，加 --confirmed；分别给两端真实 Revision：相同则合一行，不同则拆两行
node {SKILL_DIR}/scripts/update-dlc.js --env goldus3 --entrance-group mainline   --main-android <安卓号> --main-ios <iOS号> --confirmed   --revision-android <安卓commit> --revision-ios <iOScommit> --git-branch master --operator <姓名> --note-android "Jenkins #<安卓>" --note-ios "Jenkins #<iOS>"
```

🔴 **双平台必须分别给号**（2026-09-20 新增守卫）：X3 安卓与 iOS 是独立号段（如安卓 4494 / iOS 3833），
此前只有一个 `--main`，不带 `--bundle-id` 跑一次就会**把 iOS 刷成安卓的号**——本节旧示例正是那种写法。
现在渠道跨平台却只给 `--main` 会被直接拒绝；单渠道场景仍可用 `--bundle-id <渠道> --main <该渠道的号>`。

**gold 的三道闸**（后两道 2026-09-20 新增，都在脚本里，不是文档约束）：
① 没有同参数的计划戳记就 `--confirmed` → exit 2 拒绝（计划落在临时目录，30 分钟有效，参数一变即失效）；
② 执行时逐条核对现值与计划里的改前值，不符就不动那一条并报告；
③ 每个渠道提交完重查一次回读核对，以线上事实判成功，不信返回文本里的 success 字样。

步骤 0 三查、改前/改中/改后自检、SSE-405 瞬时错误处理，详见 references/gold-release.md。

### 钉钉通知

```bash
# 预览（老包线停更，versions 只写 0.10 主线一块；完整版本号，标签用 hotfix+ondemand）
node {SKILL_DIR}/scripts/notify-dlc.js --env Gold \
  --versions "安卓 hotfix+ondemand：0.10.xxxx\niOS hotfix+ondemand：0.10.xxxx" \
  --content "线上bug修复：\n1、...\n2、..."
# 真正发送追加 --send
```

格式规则：版本号写**完整形式**（如 `0.10.4158`，与发布表一致），标签用 `hotfix+ondemand`（两者同步更新）；
`--content` **必须取自发布表 G 列原文**，禁止从 git log 自行归纳；text 禁 markdown（否则钉钉换行失效）；
正式群机器人关键词=`entrance`（不匹配报 310000）；**发正式群前必须先跑一次不带 `--send` 的预览，把全文给用户过目**，确认后再加 `--send`。
⚠️ 2026-09-20 口径变更：原来要求"先发测试群"，但**测试群是发布负责人的私人群、别人没有**，
那样对其他人就是死路。现在通行证是「预览过」——`--test-group` 仍保留给有测试群的人，但不是必经步骤。

### 这条 2026-09-18 起是代码级闸门，不再只是文档约束

```bash
# 7a 预览（不带 --send，全文打到终端并落戳记）
node scripts/notify-dlc.js --env goldus3 --versions "..." --content "..."
# 7b 把打印的全文给用户过目，确认后原样加 --send
node scripts/notify-dlc.js --env goldus3 --versions "..." --content "..." --send
```

7a 落一条 6 小时有效的内容戳记（系统临时目录 `x3-dlc-notify-teststamp.json`，hash = versions+content）。
7b 校验戳记存在、内容一致、未过期，任一不满足 **exit 2 拒发**并打印怎么补。**改一个字就要重新预览**。
加闸门的起因：当天只读了 `references/gold-release.md` 的步骤清单（那份清单里原本没有测试群这步），把消息直接打进正式群，不可撤回。

⚠️ **验闸门别拿正式群当靶子**：当天自测"戳记一致该放行"那条分支时带了 `--send` 走默认 webhook，
于是真往正式群发了一条 `V` / `C` 垃圾消息并 @ 了两位负责人（同一天第二次污染正式群）。
要验放行路径，用 `--test-group`，或 `--webhook` 指一个假地址看它是否走到网络请求那步。

⚠️ **抬头口径**：2026-08-21 起 git 上已无 `dev_merge_mj` 分支，抬头**别再写"dev_merge_mj分支——"**；
"master老包线不再更新"的附注只在停更首波（0.28.0）带过一次，2026-08-14 起用户定稿不再带。
首次改用新抬头前，先预览一次给用户看排版。

## 新增 hotfix / 新增版本配置

update_type 语义：`0` 关闭 / `1` 按需 / `2` 启动时 / `3` 游戏内（默认）/ `4` 应用商店。
新增条目或新版本配置走 mcp-tgs 的 `entrance-add` / `entrance-patch`，详见 references/entrance-ops.md。

## 安全边界（继承 mcp-tgs）

1. 环境、gameid 必须明确，缺则先问。
2. 生产环境写操作标【⚠️ 生产环境】，列改前→改后计划，用户确认后才执行。
3. 不在提示词里手拼 entrance payload —— 一律走 `update-dlc.js`，保留计划、现值核对和改后回读闸门。
4. 写操作失败如实报告错误，不伪造成功。

## Secrets 与本机配置（内网团队共用，config.json 明文即标准）

本 skill 按内网团队共用处理，不做保密：Jenkins 账号密码、钉钉 webhook/手机号等直接写在
`config.json`（即标准配置，随 git 共用），**脚本直接读它，clone 下来就能跑，正常不需要建 `.env`**。
本目录 `.env`（可选）仅用于本机临时覆盖（换机改路径、连别的 Jenkins 等）。
加载优先级（无三方依赖）：环境变量 > `.env` > `config.json` / 脚本默认值；可覆盖变量清单见 `.env.example`。

- Jenkins 凭据取 `config.json` 的 `jenkins.res_bundle.auth`（格式 `user / pass`）。
  ⚠️ **两台 Jenkins 凭据不同**：110.29 一套（admin）、78.75 另一套（tap4fun，见 `jenkins.full_package.auth`），别混用。
  ⚠️ **整包 job `x3-android-aab` / `x3-ios` 两台同名各有一套**：**正式提审包走 110.29**（2026-09-17 用户定稿，
  完整参数在 test-env-prepare-x3 skill 的「正式提审整包的固定参数」节）；78.75 上有历史构建（0.32.0 整包安卓 4459 = 其 #78），
  追溯旧 revision 可能仍需去那台，但它当前 Xcode license 未同意、新构建会在 prebuild 直接 FATAL。
- 钉钉 webhook 取 `dingtalk.webhook`（正式群）。用 `--webhook` 或 `.env` 覆盖到别的群时，脚本**不再自动补**
  机器人关键词，标题必须自带该群关键词（测试群=小写 `dlc`，正式群=`entrance`），否则回 310000 且消息不进群。
- 多个 @ 用逗号分隔（`dingtalk.at_mobile: "手机号1,手机号2"` 或 `--at`）。
- Python 侧共用 `scripts/dotenv_util.py`，JS 侧共用 `scripts/dotenv.js`，两边解析规则一致；
  `.env` 里**不要写行内注释**（`#` 后内容会被读进值里）。

## 发布表读写（Google Sheets）

通道 **`scripts/gsheet_rest.py`**（Sheets REST 直连）。⚠️ `gsheet_mcp.py` 的 `read_range`/`append_rows` 本机会撞 GBK 解码报错，**别用**；它的 OAuth / 上色 / SHEET_IDS 仍被 `gsheet_rest` 复用，别删。
铁律三条：**仅 `X3_回退log`、`X3_Revision log` 按批次交替底色，`X3_2026` 发布内容行不加批次底色**；**`X3_2026` 页签禁用 `append_rows`**（Row 1 是空行，用 `writeSpreadsheet` 精确写 `A<n>:H<n>`）；
上色行号以 append 返回的实际落行号为准（同事可能并发插行）。`invalid_grant` = 凭据过期，跑 `reauth_gsheet.py` 重授权。
⚠️ `X2_*` 页签绝对不碰。详见 references/gsheet.md。

## 参考文档

- `QUICKSTART.md` — **新人第一篇**：体检、术语、一条龙、报错分诊
- `scripts/doctor.py` — 环境体检（只读）：依赖 / 配置 / 登录态 / 连通 / 配置导表 / 与线上对账 / 口径漂移
- `scripts/collect-changes.py` — **填 G 列前先跑**：把版本间改动分成【要记】【待判】【不记（逐条写理由）】【可能重复】四栏，漏没漏扫一眼就知道
- `references/release-modes.md` — **三种发布模式对照（A 仅整包 / B 仅 dlc / C 整包+同号 dlc），新人先读这篇**
- `references/build-dlc.md` — 正式 DLC 构建（jolt 取证、Unity 假成功、queue-404、单平台补打、整包线发 dlc）
- `references/gold-release.md` — Gold 发布步骤 0 三查、执行自检规范、SSE 错误处理
- `references/gsheet.md` — 发布表读写、Row1 空行坑、并发插行、`invalid_grant` 重授权
- `references/prefill-sop.md` — 发布表预填（按平台对比 Revision、commit 整理、JIRA 补全、G 列措辞规则；旧标题文字上色仅供历史参考）
- `references/release-logs.md` — 回退log / Revision log 列结构
- `references/entrance-ops.md` — entrance 底层命令参考（⚠️ 改 entrance 一律走 update-dlc.js，本篇只作底层了解）
- `references/migration-notes.md` — 📦 历史存档（X2 迁移差异），日常用不到
