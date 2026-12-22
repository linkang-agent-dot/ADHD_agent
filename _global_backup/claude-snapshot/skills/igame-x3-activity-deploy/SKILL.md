---
name: igame-x3-activity-deploy
description: X3 iGame 活动批量部署/下线 skill。把活动一次性 submit 到 iGame 后台,不用一组一组手动点。**自动聚合同 cfg+同时间的多组到 1 个活动 ID**(实战 17 条 → 8 条,节省 9 个 ID)。支持跨服+单服、prod/dev 双环境、dry-run 预览、批量下线。触发词: iGame 批量上活动、批量部署活动、批量上线、按 sheet 上活动、批量下活动、批量下线活动、跨服批量、单服批量、活动聚合、合并活动、submit 活动到 iGame、iGame 自动化、X3 活动批量、X3 跨服活动上线、活动批量提交、batch submit activity、batch offline activity、aggregate activities、deploy igame x3。当用户提到向 X3 iGame **一次性提交多个活动**、按 sheet/表格批量上线活动、合并多组到 1 个活动 ID、或批量下线一批活动 id 时,触发此 skill。

---

# X3 iGame 活动批量部署 skill

## 用户怎么用（同事看这一节）

跟 Claude 对话，把下面这些信息**给清楚**就能跑。Claude 缺啥会主动追问，但**一次性给齐最快**。

### 你要给 Claude 提供的信息（按重要性）

| # | 必填？ | 字段 | 取值 | 举例 |
|---|---|---|---|---|
| 1 | ✅ 必填 | **环境** | `prod`(生产) / `dev`(测试) | "生产服"、"线上"、"dev"、"测试服" |
| 2 | ✅ 必填 | **活动配置 ID** (configId) | iGame 上活动配置的 ID | `102001`(风暴)、`101901`(入侵)、`100702`(酒馆争霸)、`103001`(S1)、`300601`(S6) |
| 3 | ✅ 必填 | **是否跨服** | 跨服=acrossServer:1 / 单服=0 | "跨服活动"、"单服活动"、"按 sheet 走（跨服）" |
| 4 | ✅ 必填 | **服务器范围 + 分组** | 服 ID 列表，跨服多组用换行/分号分隔 | `1870/1880/1890 一组，1900/1910 一组`<br>或 `60 个全服：1170, 1270, …, 1970` |
| 5 | ✅ 必填 | **活动开始时间** | UTC 或北京时间都行（说明哪个），精度到分 | "6/29 00:00 UTC"、"北京时间 6/29 早上 8 点"、"sheet 上写的那个时间" |
| 6 | ✅ 必填 | **活动结束时间** | 同上 | "7/5 23:59:59 UTC"、"7 天" |
| 7 | 可选 | **活动名称** (name) | iGame 后台显示用 | 不给的话 Claude 按模板自动生成 `"风暴逐鹿OpenServer_1870,1880,1890"` |
| 8 | 可选 | **是否跨服排名** (acrossServerRank) | 一般跟 acrossServer 一样 | 不给的话默认跟 acrossServer 同值 |

### 触发样例

#### 样例 A：批量上跨服活动

> 帮我在 **X3 生产服**上 **6/29-7/5** 的**风暴逐鹿**（cfg=102001），分两组：
> **1870/1880/1890** 一组、**1900/1910** 一组

Claude 拿到：环境 prod ✓ / cfg 102001 ✓ / 跨服 ✓（风暴逐鹿默认跨服）/ 服分组 ✓ / 时间窗 6/29-7/5 ✓

→ 组装 payload → dry-run 预览 → 你说"发" → submit → 汇总返回的活动 id

#### 样例 B：按 sheet 一次性上多个活动

> 帮我把跨服匹配 sheet **6/29 那周**三线全上 X3 生产服：**风暴+S1+S6+酒馆**共 17 组

→ Claude 读 sheet 算 17 条 → **自动聚合** 17→8 → dry-run → 你确认 → 批量发

#### 样例 C：批量下架

> 把刚才那批活动下架，**id 13713-13729**

→ 17 个 id 逐个调 `batch_offline`

#### 样例 D：先在测试服跑通

> **先在测试服 (dev)** 上跑一遍验证：风暴 cfg=102001 配两组 **100,220** 和 **400,440**，时间 6/29-7/5

→ 用测试服 host + 测试服 auth，不动线上

### 模糊语言 Claude 也能识别

不用说得很死板，下列说法 Claude 都能转成正确 payload：

- "风暴逐鹿" / "风暴" / "storm" → cfg=102001（跨服 7 天）
- "世界入侵" / "入侵" → cfg=101901（跨服 8 天）
- "酒馆争霸" / "跨服酒馆" → cfg=100702（跨服 6 天）
- "魔海回声 S6" / "S6" / "新赛季" → cfg=300601（跨服 28 天 KVK）
- "魔海回声 S1" / "S1 重开" → cfg=103001
- "60 个全服" / "全服活动" → 单服 acrossServer=0，所有服合 1 组
- "按 sheet 走" / "跨服匹配 sheet 那一套" → Claude 读 sheet 自己拼 payload
- "7 天后下架" / "明天下架" → 自动算 endTime
- "跟上周一样的服" / "上次那 5 组" → Claude 可以查 sheet 历史

### Claude 缺信息会主动问

少给了哪个 Claude 会主动问，不会瞎猜。比如：

> 用户：上一个风暴
> Claude：好的，我帮你上**风暴逐鹿**（cfg=102001）。请补充：
>   1. 哪个环境？(生产/测试)
>   2. 哪几个服？跨服分组怎么分？
>   3. 时间窗（开始/结束）



### 触发样例

#### 样例 A：批量上跨服活动

> 帮我在 X3 生产服上 6/29-7/5 的风暴逐鹿，分两组：1870/1880/1890 一组，1900/1910 一组

Claude 会：
1. 识别活动=`风暴逐鹿`（cfg=102001）、跨服 2 组、UTC 时间窗
2. 显示 payload 让你看
3. 你说"发"，它走 submit、汇总返回的活动 id
4. 失败/有问题随时让它下架

#### 样例 B：按 sheet 一次性上多个活动

> 帮我把跨服匹配 sheet 6/29 那周三线全上 X3 生产服：风暴+S1+S6+酒馆共 17 组

Claude 会：
1. 读 sheet 算出 17 条 payload
2. **自动聚合**：同活动同时间的多组合并 → 17 条变 8 条 submit（节省 9 个 ID）
3. dry-run 给你看预览
4. 你确认后批量发，每条间隔 200ms 防压库

#### 样例 C：批量下架

> 把刚才那批活动下架，id 是 13713-13729

Claude 会：
1. 拆分逗号/连续段 → 17 个 id
2. 逐个调 `batch_offline`
3. 汇总成功/失败

#### 样例 D：先在测试服跑通

> 先在测试服 (dev) 上跑一遍验证流程：风暴 cfg=102001 配两组 (100,220) 和 (400,440)

切 `--env dev`、用测试服 auth，**不动线上**。

## 触发词

跨服批量、单服批量、批量上活动、批量下活动、按 sheet 上活动、活动聚合、submit 活动、iGame 自动化、X3 活动批量、batch submit、batch offline、aggregate activities…

## 关键事实速查

- iGame X3 host: prod=`webgw-cn.tap4fun.com` / dev=`ms-inner-gateway-dev.tap4fun.com`
- payload 顶层是数组、时间用 UTC、servers 二维字符串
- gameId=1090, regionId=201, token 约 10 天过期
- **审批与否取决于提交账号权限**：龚亮 token 免审批直接生效（06-29 实证）；**林康(1957) 提交的单停在 status=2 待审核，需他人放行**（07-31 批=邹翰翎审的，2.5h 后过；08-06 两单同样卡 2）→ 用林康号提单后**必须提醒找审批人**，别当免审批。submit 前必须 dry-run 看一遍
- **活动单 status 码**（getActivityDetail/操作流水实证）：17=提交动作 · **2=待审核** · **4=已审核待生效** · **5=上线中** · 7=生效中 · 8=下线申请待审批 · **14=部署失败**（审批过了但下发游戏服挂了，≠卡审核）· **19=已撤回**（recall 后）
- **status=14 部署失败怎么处理**：`python query-activity.py <id>` 看逐服 `deploy/deployMsg`；全服齐挂同码=共性问题、零星几服挂=那几个服的问题。**先原样重提一次**（09-16 实证：14792 全 96 服 failed/1017011 → 原样重提 14824 全 success）。查重时 14 不算活跃单。

## 文件清单

- `submit-cross-server.js` — 主脚本（单文件无依赖，140 行）
- `query-activity.py` — 查单/诊断（状态码 + 逐服部署结果 + 失败 deployMsg）
- `README.md` — 完整指南（部署/字段/坑/排错）
- `examples/0629-prod-batch17.json` — 17 条原始样例
- `examples/0629-aggregated.json` — 8 条聚合后样例
- `examples/single-server-template.json` — 单服 3 类样例

详细字段说明、踩坑记录、排错表见 `README.md`。

## ☠ 复刻上一期/上一轮时，只认 iGame 实际单（2026-09-24）
提单清单 ≠ 实际开的单（周年庆第一轮 W3 清单里有酒馆但实际没开，又多开了 100601，大富翁也是提前一天开的）。复刻前先把上一期的 iGame 单按 cfg 聚合出来，**剔掉 `status=19` 撤回和 `status=9` 已下线的**（第一轮 W3 的寻宝累充 14848 就是开出去后 09-21 被下线的，我照抄进第二轮被用户打回），拿剩下的当 PLAN。
撤回待审单（X3）＝`POST https://webgw-cn.tap4fun.com/ark/activity/recall/{id}`，body `{}`，一次一个 id（`/ark/activity/operation/recall` 是 404）。
多批次提单的模板脚本＝`deploy_anniv_w4_r2w3w4_20260924.py`（带 `--batch` 和 `--only`，内置绑定子活动黑名单、死服闸、查重闸）。

## ☠ 合服 × 活动单（2026-10-20 万圣之约双实例）
- 死服闸读 Server 表一律 **origin/master**（合服批次先落 master，df 会晚几天；10-19 第七批就是 df 没有导致漏检）。四个脚本已改。
- **每批合服执行前**跑 `python C:/ADHD_agent/KB/方法论/tools/x3_merge_ticket_audit.py --since "<合服UTC时刻>"`：命中的单（合服后才开始、源服+目标服同单）会让迁入玩家看到两个一样的活动 ⇒ 合服前把源服从单里剔掉。已开始的单只能逐服删源服实例，删前查 ActvType 的 OnRemoveActivity 是否回收共享道具。详见 memory `reference_x3_server_merge_shield`。

## ☠ 节日多批次提单坑（2026-10-23 万圣第二周实证）
- **后续批次别复用上一批写死的服列表**：节日中途会合服（万圣 10-19 合掉 20 服，W1 的 S102 里就有 20 个死服）。每批都按 x3-project `origin/master:gdconfig/tsv/Server__Server.tsv` 第 3 列 MergeTo 实时剔，范本=`deploy_halloween_w2_20261023.py`（S114 → S94）。
- **iGame `status` 码不刷新，别拿它判断上没上线**：预购 15239 放行 4 天后仍显示 2 待审核，其实早在跑。判上线看数仓 `ods_user_activity` 实例或 `query-activity.py` 的逐服部署结果。
- **配置改动在不在线上包**：用 `KB/方法论/tools/x3_dlc_has_fix.py --fix <提交>` 对最新 DLC 判；只合进 master 不等于客户端已经拿到。
- **判「某批服上的活动下没下线」**：iGame endTime 已过 + 数仓 `v1090.ods_user_activity` 按 `json_extract_scalar(attribute1,'$.activityCfgID')` 分组看 `max(created_at_str)`（北京时间，列名不是 event_time），最后记录停在 endTime 且 `etl_time` 已晚于它 = 确实停了（10-23 周年 R2 十二服 9 单实证：全停在 07:59:59）。
- **「随宿主」只认 `ActvOnline__ActvGroupSchedule.tsv` 的行，不认名字/备注**：猜酒杯通行证 109302 名字写「绑定109301」，表里没有绑定行 ⇒ 要单独提单（10-23 草稿差点漏）。每批提单前把活动组（col38）里 IsOn=1 的 AO 全拉出来，逐个标「随宿主 X / 单提」。

## 部署前两道人工检查（用户 10-23 定）
1. **查已存在的节日单**：提单前拉 iGame 活动列表，把该节日所有 cfg 的在途/待审/上线单（status 2/4/5/7/9）列出来逐张核对，防之前提错的单误上线；可疑的先报用户。
2. **合服重筛**：服列表除 Server 表 MergeTo 判活外，再用用户提供的合服列表交叉一遍（没给就先要）。
- 第 2 条的「合服列表」＝iGame 提单页服务器下拉框，接口 `_common/global_game_info/getServers`（`GET /ark/game_info/brief_maps`）：`node C:/x3-project/.agents/skills/igame-skill/scripts/igame-query.js --game x3 read "_common/global_game_info/getServers" '{}'`。☠ 不是 `serverMgr/serverList/getServerList`（导量表，只有 1980 以后的服）。
- 一条命令跑完两道检查：`python igame_festival_precheck.py --keyword <节日名> [--servers <本次服,逗号分隔>] [--all]`（只读）。
  - ⚠️ 它按**单名关键词**筛（11-12 黑五跑出 0 张）：历史单名没写该关键词就会漏，「0 张」要再按本次 cfg 列表查一遍才算数。

## ☠ 改已提单窗口前先分清「待审」还是「已下发」（2026-10-26 万圣第三周实证）
- status=2 待审：`/ark/activity/recall/{id}` 有效 → 19，原样或改窗口重提即可（15321~15330 → 15331~15339）。
- status=4 且 `query-activity.py` 显示逐服 `部署结果 success`：**已下发到游戏服**，recall 返回 success 但状态不变、实例还在；要改只能 cancel（要审批），用户 10-26 定**不走取消**。
- 撤回/重提前先跟用户说清楚影响哪几张、哪些动不了；用户改主意时，已撤回的按原窗口重提（这些都还没下发，零线上影响）。

## ☠ 带预告期的活动：用户说的「开始时间」= 比赛开始，iGame 开始要提前（2026-10-28 远航赛实证）
- 公会远航赛（cfg 109401 / ActvType 93）：iGame 开始后有 `ActvGuildRegatta.PreviewMinutes`(60) 分钟预告期，到点 Center 才分组、任务板才开。用户说「周四 UTC0 开始」= 比赛 UTC0 开 ⇒ **iGame startTime = UTC0 − 60min**。10-28 我按字面填了 00:00（15385），被用户抓到后撤回重提 15386（23:00）。
- 提单前对每个 cfg 查一遍主表有没有 Preview/预告类列；有就把「iGame 开始 / 比赛开始」两个时间都写进 dry-run 汇报让用户确认。
- 同 cfg 连续两期：下一期提前量会和上一期尾巴重叠 ⇒ Center 拒部署（同 cfg + 时间重叠 + 服交集）；两期之间至少隔「提前量」那么久。
- 展示期 `endShowTime` 填 0 即可：服务端按 ActvOnline 有 RankID 且 NoShowRank 空 ⇒ 自动 `endTime + ConstCfg.ActvEndShowTime(24h)`，iGame 字段不生效。

## 黑五第一周范本（2026-11-12，单号 15456~15465 除 15461）
- 脚本 `deploy_blackfriday_w1_20261113.py`：由万圣 W1 脚本改出，9 单 × 93 服。服口径＝Server 表 OpenTime ≤ D0−35 天 + MergeTo 空 + ∩ getServers 下拉框，再剔 9998（iOS 提审服，下拉框里有、Server 表备注「ios提审服」）和不在下拉框的测试服 100/102/400/410。
- ac/rk 照上节日同类 AO：福箱/酒馆 1/1（ActvOnline.CrossServerRank=1），许愿池 1/0，其余 0/0。
- 「随宿主自动带开的子活动有新档、线上 DLC 没有」怎么判拦不拦：看老客户端渲染是否判空（ActvType 39 的 TaskItem 全 `?.`，只是多一行空奖励）+ 奖励道具 DLC 里有没有；道具客户端不认才算事故（103911 的 180200 是，103912 的 1243 不是）。记录见 KB `X3_11月黑五节日/第一周×今日合入_审查_20261112/iGame第一周提单_dryrun_20261112.md`。
