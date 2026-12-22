# 节日活动交叉 review 清单（type=festival-review）

> task-checker 跑 R2「交叉 review」时对照的**单一来源**。
> 规则根因与坑源不写在这里，写在 `C:\Users\linkang\.claude\skills\x3-festival-precheck\references\bug_library_by_type.md`。
> 本文只回答三件事：**查哪几条 / 每条怎么客观验 / 什么算 fail**。
>
> 定位：R1（配的人自查，含 precheck.py 机检）已经跑完，**你不重跑机检**。
> 你的价值＝查「机器判不了、且配的人自己容易看漏」的那层，以及**核对 R1 的报告有没有被跳过**。

## 产物位置（主 Claude 调用时应带）

- `groups`：本节日 ActvGroup 号，如 `147,148`
- `ref`：真源 ref，如 `origin/dev_festival`（**不读工作区**）
- `r1_report`：R1 机检报告路径（precheck.py 的 `--out` 产物）
- `prev_kw` / `prev_ids`：上期节日关键词与同位活动 cfgID
- `ticket_list`（可选）：本期上线提单清单文件路径

## 怎么读产物

- **配置真源**：`git -C C:\x3-project show <ref>:gdconfig/tsv/<表>.tsv`
  ⛔ 老仓 `C:\x3\gdconfig` 及 `gdcfg-*` 全面禁用，**连查询都别去**。
  ⚠️ `C:\x3-project\gdconfig` 目录本身是老仓 nested checkout，`git -C 它` 读到的是老仓 —— 必须用上面那条命令。
- **tsv 结构**：表头是 6 行块（**L5=英文字段名**，数据从 L6 起），`i18n/Text__Text.tsv` 数据从 L4 起。
  ☠ 表头块里有跨行 cell，**必须 csv-aware 读**（`csv.reader(..., delimiter='\t')`），裸 `split('\t')` 会散架。
- **代码**：`git -C C:\x3-project grep -nE '(^|[^0-9])<ID>([^0-9]|$)' <ref> -- client/Assets/Scripts server/GameServer.Hotfix`
  ☠ **必须带数字边界**，裸 grep `100600` 会命中 `1006001` 这类错误码，全是噪音。

---

## 客观项（直接判 pass/fail）

| rule | level | 怎么查 |
|---|---|---|
| `R1报告存在且新鲜` | block | `r1_report` 文件在、且 mtime 晚于 `<ref>` 上最后一笔配置提交时间。缺失或过期 → fail（说明 R1 没跑或跑在旧代码上） |
| `R1的BLOCK都有结论` | block | 逐条读 R1 报告里的 🔴 行，每条在报告或交接文档里必须有「已修 / 已确认接受(带理由)」二选一。**只要有一条既没修也没写理由 → fail** |
| `活动全集对得上` | block | 按 `groups` 从 ActvOnline 拉全部行，与策划案/`ticket_list` 三方对数量。少一个 = 那个模块不上线 |
| `奖励组不是借来的` | block | 对本节日每个活动的 Reward 组：`awk -F'\t' '$2=="<组号>"' Reward__Reward.tsv` dump 内容，看 ItemID。出现 `8xxxx`(外显)/`82xxx`(头衔)/`18xxxx`(纪念卡)/`53xxxxx`(英雄皮) 且该件**属于别的节日** → fail。☠ 这类错导表全绿、外键有效、静态扫不出，只有看内容才发现 |
| `BP逐轨无整段缺失` | block | ActvType=22/82 的活动：`BattlePassScoreReward` 的 Free/Advance/**Super** 三列各展开 Reward 组，与**它自己的换皮源**逐 ItemID 比。至尊轨的养成道具行整段消失 → fail。☠ 别拿两条新 BP 互相比 |
| `兑换表三元组` | block | ActvExchange 行与克隆源逐行比 `(ChangeItem, ChangeItemNum, NeedItemNum)`。**数量列**对不上 → fail（价格对数量错，零报错） |
| `上期ID硬编码已判` | block | 用 `prev_ids` 带数字边界 grep 代码。有命中且**不在 R1 报告的已判清单里** → fail。命中在注释里/`#if UNITY_EDITOR` 里 → 标 pass 并在 detail 写明 |
| `i18n无残留上期词` | block | 本节日活动/礼包的 `TXT_*` 全部语言列，grep `prev_kw`。命中 → fail。☠ Text 表 key 列用 `\|` 打包多 key，**必须拆开判**；☠ **key 只在 col0**（`gen_i18n.py:191` = `col_values(rows,0)`），col2 表头虽叫「中文修改备份」但存的是**旧 key 串**（5086 行有值）——按「col0 空则取 col2」读会把死 key 当活 key |
| `提单口径两分` | warn | 有 `ActvGroupSchedule` 绑定行的活动**不应**出现在 `ticket_list`（提了双开）；TC 空且无绑定行的**必须**在 `ticket_list` 里。给了 ticket_list 才判，没给标 skipped |
| `展示道具与实发一致` | warn | AO 的 `TopResource`(col33) 列的道具，与该活动实际发的 Reward 内容对一遍。显示有、实发没有 → warn |
| `永久售卖窗` | warn | 本节日**专属**包（非常驻复用）的 `Pack.TimeCycleID` 不应为 `6001`（活动窗外仍可买） |
| `多期时间窗重叠` | warn | 同 ActvType 多期活动，按 `ticket_list` 的时间窗看有没有真重叠。⚠️ **重叠才提**——`BaseActvID` 的工程惯例是跟**上一期同玩法**互斥（跨节日），不是同期多期之间互斥，**别报「多期没配互斥」** |

### 数值对账（2026-10-26 起必查，不再是主观项）
- `价值对账`（block）：**2026-10-26 加（万圣勋章回收多补 1.41 亿钻：结构审查全绿，数值从没人查；而且克隆源 101347 本身就是错值，「和来源一致」照样放行）。判的是「这东西本身值多少、给出去多少」，不是「和谁一致」**。凡改动会让玩家拿到东西的行（Reward 道具/数量、Pack 内容、ItemRecycle 补偿、兑换价/限购、BP/累充档位）逐行做三步：①**现算单价**：从这个道具的用途倒推它值多少钻——兑换币/勋章看它在兑换店能换到什么（换出物折钻÷消耗数），抽奖券/钥匙看锚点礼包售价÷张数，养成料查 memory reference_x3_roi_valuation；**不许拿克隆源或上一期的配置值当单价**。②**算给出去多少**：数量×单价折钻；回收补偿必须 ≤ 被回收道具的单价（勋章/兑换币配 Reward 2022=钻×100 一般远高于单价 ⇒ fail）。③**算总敞口**：会触发的人数×人均数量×单价（回收类用数仓余额快照 dl_active_user_asset_balance_d 现查持有量），写出量级；单项敞口 ≥1000 万钻或 ≥$1 万必须单列给用户过目。fail：补偿高于单价 / 单价算不出来（cannot_verify，不放行）/ 总敞口量级没算。和克隆源、上一期对比只作参考，**一致不能当通过的理由**
- 机检先跑 precheck.py 的 `AO-05b 回收补偿值`，再按上面逐行对账本节日组内全部奖励行。

## 主观项（标 level=human，不计 pass/fail）

- 奖池内容合不合理（骨架照抄≠内容合理：有没有零联动的死道具）
- 美术是不是本期主题（图得开图看，你只能提示"这几张需人工目检"并列出 DK 名）
- 数值曲线的**手感**（门槛÷奖励逐档顺不顺）；ROI/单价偏离基线已归入上面的「数值对账」客观项
- 真机表现（入口/红点/跳转/跨天）——**不归你**，那是 R3

## fail-closed

读不到配置 / git 报错 / R1 报告缺失 → 标 `passed:false` + detail「无法读取，需人工确认」，`blocking_failures` 带 `cannot_verify`。绝不静默放行。

## ☠ 三条最容易误判的（写在这里防你踩）

1. **别报「多期同玩法没配 BaseActvID」** —— 见上表最后一行，那不是工程惯例。
2. **`IsOn=0` 不等于漏配** —— ActvType=63「配好暂不上架」的正确做法就是留 IsOn=0 且**不建** `Pack__PackTypeInfo` 行。两者自洽就是对的。
3. **常驻复用包不按节日专属包的标准判** —— 存钱罐 `280002/04/05`、航海之路罗盘连锁 `207104-112` 这类跨节日一直在卖，挂永久窗、名字带上期节日词都要**单独判**，不能一律 fail。
