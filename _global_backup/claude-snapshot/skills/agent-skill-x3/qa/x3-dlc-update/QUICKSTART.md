# X3 发布上手（新人先读这篇）

这个 skill 管三件事：**打包 → 配 entrance（让玩家能更新到）→ 登记 + 通知**。
下面照着走一遍就能跑通，不需要先读 SKILL.md。

---

## 1. 先体检（一条命令）

```bash
cd {SKILL_DIR}/scripts
pip install -r ../requirements.txt        # 只需一次
python doctor.py --branch master          # 换成你要打的分支
```

它**只读**，不会改任何东西。输出长这样：

```
✗ 配置导表 (qa)：有 tsv 改动还没导进仓库
     tsv 5254746a77b 09-20 16:23 akedia「预设编队：确认转移不再当场改原编队存档」
    → 先跑 X3导配置（branch=qa）把产物导进来，再打包
✗ TGS beta 未登录
    → 浏览器打开：https://console.tap4hub.com/login?env=betaus2&...
⚠ Revision log 末行 ≠ 线上现值  R66 ... ← 线上是 安卓 4494 / iOS 3833
✓ 配置导表 (master)  最后一次 tsv 改动已被产物提交覆盖
✓ CDN 探测能力正常
```

🔴 **最要紧的是「配置导表」那条。** 策划改 tsv 和导表产出产物**是分开的两次提交**，
中间那段时间打包会**静默漏配置** —— 包能打成功、毫无异常，但游戏里文案空、数值旧。
报 ✗ 就先去跑 X3导配置。（只查 qa/dev/master 三条主线，别的分支显示"已跳过"。）

**把 ✗ 修完再开工**（照着 `→` 那行做就行）。⚠ 不阻断，但要看一眼。
赶时间可以 `python doctor.py --quick`（跳过和线上对账的部分）。

> **缺依赖不用自己装。** doctor 报「用户级 MCP 配置里没有 mcp-tgs-*」这类环境问题时，
> **直接跟 AI 说一声**，它问你一句就把配置写好（URL 固定，key 用 uuidgen 生成一次长期复用）。
> 2026-11 起**不再需要 mcporter**（mcp-tgs v0.0.9 移除），对话和脚本共用同一份用户级 MCP 配置。
>
> **配置也不用填。**`config.json` 里的渠道、Jenkins 账号、钉钉群、表格 id 都是内网共用的真实值，
> clone 下来就能用，也不需要建 `.env`。

---

## 2. 术语（不懂这几个词，后面看不懂）

| 词 | 是什么 |
|---|---|
| **整包** | 完整安装包（aab / ipa），要上商店、要过审 |
| **DLC** | 热更资源包。玩家不用重装，进游戏自动拉 —— 平时说的"发版本"多半指这个 |
| **entrance** | TGS 后台的一张表，告诉客户端"你这个包该去拉哪个版本的 DLC"。**改它才算真的发出去了** |
| **母包 / cv** | 玩家装的那个整包的版本号（`client_version`）。entrance 按它分条目：装 4302 的人读 4302 那条 |
| **main / ondemand** | entrance 条目里的两个版本号，日常两个一起更到同一个值 |
| **patch** | 同一条目里的第三个，**一般不动** |
| **0.10.\*** | 通配条目，所有 0.10 开头的母包都读它 —— 日常发版主要刷这条 |
| **老包线 / default** | 0.9.x 那批老客户端，2026-08-13 起冻结，不动不删 |
| **入口分组** | 日常用 `--entrance-group mainline`；内部历史键为 `dev_merge_mj`，与 Git 分支无关 |
| **四判据** | 判断包打成功没有的四个证据，出包后立刻核（见第 4 步） |

---

## 3. 这次要做哪种？

X3 前端更新常见的是这三种，**先认准再动手**，三种的命令和动作都不一样：

| 你要做的事 | 模式 |
|---|---|
| 出新包上商店 / 提审，不给老版本发热更 | **A 仅整包** |
| 不出新包，只给已装包的玩家推热更（日常最多） | **B 仅 dlc** |
| 出新包，过审后再用这个号给老版本发热更 | **C 整包 + 同号 dlc** |

完整对照（每种刷哪些条目、跳哪些、钉钉怎么写）→ **`references/release-modes.md`**

---

## 4. 一条龙：走一遍模式 B（日常热更）

### ① 打包

```bash
python build-dlc.py --branches master --env gold
```

双平台一起入队，Jenkins 排队跑完，脚本会打印版本号。

### ② 出包后立刻核（在测试之前！）

四判据 + 三补核：构建 SUCCESS、有 versionCode、build_info 与它一致、SVN 上传了 manifest；
零编译错误、零裸 `Exception:`、产物目录里是本次版本号。

**核不过就当场排查重打** —— 别让坏包进测试环节，更别带着疑问去发布。
核过之后这些取证就完成使命了，**不要誊进任何表里**。

### ③ 对一遍这波进了什么（在给人测之前）

**不用你开口** —— 包一打成功、判据核过，AI 会自动跑这条并把清单摆出来：

```bash
python collect-changes.py --from <上波commit>
```

输出分【要记】【待判】【不记（逐条写理由）】【可能重复】几栏，**每条都带提交者**。
清单出来后**你逐条过**，每条问三件事：

1. 这条是**谁**提交的？
2. 提交者**自己验过了吗**？没把握就去问他本人，别替他假设
3. 这条**该不该进这一波**？—— 误提交、没提测完、遴选错分支的，现在拦还来得及

🔴 包已经出了、entrance 还没配，**这是最后一个能拦住的位置**；走到发线上才发现有东西不该进，只能回退。

🔴 **填不填进表要你点头** —— AI 不会自己把清单写进发布表。你确认完，说一声「填表」它才在
`X3_2026` 写那一行（G 列只写玩家能看见的内容，别写服务端和实现细节）。

### ④ 配 beta 给人验

🔴 **先问两件事再动手**：
1. 你手上装的**母包版本**是多少？
2. 哪个**渠道**（安卓主包 / 安卓ru / iOS主包 / iOS ru）？

**没有"固定几条"可抄** —— entrance 按母包版本分条目，每个人装的包不一样，要改的条目就不一样。
拿到答案后查那个 bundle_id，找 `cv` 等于该母包版本的条目，改它的 main/ondemand。安卓 + iOS 都要配。

### ⑤ 发线上（三步，别跳）

```bash
# 出计划（不带 --confirmed 绝对不会写）
node update-dlc.js --env goldus3 --entrance-group mainline \
  --main-android <安卓号> --main-ios <iOS号>

# 把计划给负责人看，确认后 —— 同一条命令加 --confirmed
node update-dlc.js --env goldus3 --entrance-group mainline \
  --main-android <安卓号> --main-ios <iOS号> --confirmed \
  --revision-android <安卓commit> --revision-ios <iOScommit> \
  --git-branch master --operator <你的名字> \
  --note-android "Jenkins #<安卓>" --note-ios "Jenkins #<iOS>"
```

⚠️ **两端版本号必须分开给**（安卓 4494 / iOS 3833 是两套号段）。只给一个 `--main` 会被直接拒绝。
⚠️ 两端分别带上 `--revision-android` / `--revision-ios`，成功后会**自动写 Revision log**（同提交合一行，不同提交拆两行） —— TGS 没有操作审计，
这张表是唯一能查到"谁发的"的记录，漏了就永久查不回来。

### ⑥ 发钉钉通知

发布表第 ③ 步已填，回退log 记旧值，Revision log 上一步已自动写。最后发钉钉：

```bash
# 先预览（不带 --send，全文打到终端）
node notify-dlc.js --env goldus3 --versions "..." --content "..."
# 把全文给负责人过目，确认后原样加 --send
node notify-dlc.js --env goldus3 --versions "..." --content "..." --send
```

**发正式群前必须先预览、让人看过内容**，脚本有闸门拦着（改一个字就要重新预览）。
自测脚本逻辑用 `--self-test`（不出网），别拿正式群当靶子。

---

## 5. 报错了怎么办

| 看到什么 | 什么意思 | 怎么办 |
|---|---|---|
| **配置导表 ✗** | 有人改了配置表但还没导，**这时打包会静默漏配置** | 先跑 X3导配置（对应分支），导完再打 |
| `TGS 未登录` / `Login required` | 登录过期（有效期 3 天） | 打开它打印的 URL，点**「SSO 授权」**，再重跑 |
| `钉钉回 310000` | 标题少了机器人关键词 | 正式群的标题要含 `entrance` |
| `invalid_grant` | Google 凭据过期 | `python reauth_gsheet.py`，把 URL 给负责人点开 |
| `exit 2` + `拒绝执行` | 没先出计划 / 计划过期(30min) / 参数变了 | 重跑一次不带 `--confirmed` 的同参数命令 |
| 全是 `[SKIP] 非入口分组条目` | 入口分组选错了 | 日常用 `--entrance-group mainline`，不要用 Git 分支名 |
| `两个平台，但只给了一个 --main` | 少给了一端的版本号 | 用 `--main-android` + `--main-ios` |
| CDN 全返 `000` | 本机证书吊销检查离线 | `curl` 加 `-k --ssl-no-revoke` |
| `找不到 MCP 服务器 'mcp-tgs-xxx'` | 用户级 MCP 配置里没有该环境 | 按 mcp-tgs SKILL.md 步骤 2 添加（Claude Code `~/.claude.json` / Cursor `~/.cursor/mcp.json`） |
| `MCP transport: ... fetch failed` | 网络 / VPN 抖动 | 脚本已自动退避重试 3 次；仍失败检查网络 |
| 现值与计划不符，某条被跳过 | 线上被别人改过 | 重跑计划、重新确认，**别强发** |

---

## 6. 几条不能破的线

1. **填表在配 beta 之前做** —— 逐条确认提交者、确认他验过，误提交在这一步拦下来
2. **gold 写操作先出计划、等人确认**。脚本有三道闸，别手拼 MCP 调用绕开
3. **改前值只信执行当口拉到的 entrance** —— 不信发布表、不信 Revision log、不信记忆
4. **配 beta 前先问母包版本 + 渠道**，别抄任何人的 id
5. **钉钉先预览给人看过再发正式群**
6. **发布表 G 列只写玩家能看见的** —— 服务端改动、类名字段名、根因都不写
7. **Revision log 备注只写 Jenkins 构建号**，取证明细不进表

更细的规则在 `SKILL.md` 和 `references/` 里，遇到再查。
