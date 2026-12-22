---
name: x3-reward
description: X3 gdconfig/data/Reward.xlsx 新增行的字段必填约束与 reward_def.py 校验规则，避免导表报错
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9fa379f1-8095-4bed-9a37-401c299ba495
  modified: 2026-09-09T09:22:57.303Z
---

## Reward.xlsx 关键列

| Col | 字段 | 类型 | 必填 | 说明 |
|-----|------|------|------|------|
| 1 | seq (行编号) | int | ✅ | 表内唯一编号；同一 RewardID 内必须连续 |
| 2 | RewardID | int | ✅ | 关联键；Pack/活动等外部表引用此值 |

> ⚠️**查某 RewardID 是否存在，要 grep RewardID 列（tsv 0-indexed col1）不是行首 col0**（col0=seq 唯一行号，RewardID 几乎不在行首）。2026-06-23 排查拜访礼包用 `grep "^211020\t"`（查 col0）→ 0 行 → 虚报"Reward 211020 没了/拜访礼包搞挂"，实际 RewardID=211020 完整在（seq 40000-40004，门头三件套 152017/18/19+钻+VIP）。正确：`grep "\t211020\t"` 或 csv 读 col1==211020。
> **同源第二次翻车（2026-08-05 限时抢购）——这次不是"查不到"而是"只查到一部分，据此得出错误 ROI 结论"**：给马戏节限时抢购算 ROI 时只读到每包的金币行、漏了加速行，写出「档2/3/4 只剩金币填充 ROI 0.08 严重漏配 / 211105 空包」的诊断表并进了交接档案；重测发现钻石线四档**全是精确 ROI 2.00**、211105 也不空。**⇒ 算 ROI 前先按 RewardID 把该组所有行数出来（`grep -c`），行数和"这个包应该有几样东西"对不上就是漏读**；结论落档案前必须复算一遍总价值。教训：一张错的诊断表比没有诊断表更贵——它会被下一轮当既定事实照着改配置。
| 3 | ItemType | int | ✅ | 1=道具，其他类型见 def |
| 4 | ItemID | int | ✅ | 道具 ID |
| 5 | Note | string | — | 备注（道具中文名） |

> 🔴🔴**Note(col4/备注列)完全不可信，查奖励内容一律看 ItemID（2026-07-28 一天误判两次）**：
> 实测世界杯开箱榜 1005 的奖励行，备注写着「金币-推币机BP单服免费Lv9 / 稀有技能书-推币机BP单服免费Lv13 / 材料票…」，
> 而 ItemID 实际是 `5304001`(足球宝贝皮肤) + `11015/11025/11035`(三种加速)——**备注是从别处串行/覆写来的垃圾**。
> 我据此误判「世界杯发的是银币/材料票/技能书这类养成材料」，差点让马戏节跟着改品类；实际两边道具**本来就完全一致**。
> **铁律：对比/核对奖励内容时，只认 ItemID，把 Note 当噪音**；要人类可读的名字，去 `Item__Item.tsv` 按 ID 反查。

## 🪤 玩法返工后必须全库扫旧活动名（2026-07-28 马戏节实证）

活动**玩法/名称变更**（本案 07-10「转盘→开箱」）后，改了活动表还不够——**旧名会散落在下游多张表**，且不报错：

| 残留处 | 性质 | 危害 |
|---|---|---|
| `TXT_Item_Desc_<头衔道具id>` | **玩家可见** | 玩家照说明去找一个不存在的活动 |
| `TXT_ItemObtain_ObtainDesc_<道具id>` | **玩家可见** | 同上（点道具「+」就看到） |
| `PlayerTitle.TXT_获取方式` | 源文 | 同上 |
| `RankRewardSlotCfg` / `Reward` 备注列 | 内部 | 误导后来改配置的人 |

**做法**：改完活动名/玩法后跑一次 `grep -rn "<旧名>\|<旧名英文>" tsv/`（中英都要搜，英文常是 `Circus Wheel` 这类），
把玩家可见的（`TXT_` 开头的 i18n）优先修，英文用**活动的官方译名**（从 `TXT_ActvOnline_ActvName_<AO>` 取，别自己编）。
| 6 | Num | int | ✅ | 数量 |
| 8 | DropType | int | ✅ | 1=单独概率（必掉）等 |
| 9 | DropPara | int | ✅ | 概率参数，必掉时填 `10000` |

| 15 | DisplayOrder | int | ✅ | **组内展示顺序,必填且组内唯一**——惯例=直接填 Col1 行编号(尼罗210612等模板都这么填)。**留空按0解析→组内多行全是0→reward_def 拦截 `DisplayOrder 重复: 0`导表FAILURE**(2026-07-02 深海锚点包13021-024踩坑,jolt #1495)。tsv_edit 0-indexed=col14 |

## 硬约束规则

### 规则-1：★新增 Reward 行落笔后必须逐列 diff 克隆源模板（2026-07-02 连踩两坑的总教训）
- 深海锚点包13021-024共12行，一次克隆连出两错、烧了两次导表构建：①DisplayOrder(col15)漏填→组内重复0 ②ItemType(col3)误当组内序号填2/3→钻石被当蓝图 depend 报错。
- **收尾动作**：加完行，用 awk 把新行和克隆源模板行**同列并排打出来逐列比**（`awk -F'\t' '$2==<新组>||$2==<模板组>{...}'`），除 ItemID/Num/备注/DisplayOrder 这些"应当不同"的列外，**其余列必须一字不差**；有差就是错。别凭记忆填列。

### 规则0：★别把 ItemType(Col3/idx2) 当序号填递增！（2026-06-16 世界杯签到day7踩坑）
- 「同 RewardID 内必须连续」的递增编号是 **Col1=行编号(idx0,全表唯一RowID)**，**不是 ItemType**。
- 多道具同组时 **ItemType(Col3/idx2) 全填 1**(都是道具)，靠 Col1 RowID 区分各行；**误把 idx2 填成 1/2/3** → 导表把 ItemType=3 当**嵌套奖励包**去找 ItemID 对应的 Reward 组(找不到就 `depend not existed` 报错)，ItemType=2 当蓝图。
- tsv_edit 是 **0-indexed**：idx0=行编号 / idx1=RewardID / idx2=ItemType / idx3=ItemID / idx5=Num / idx7=DropPara。（上表是 1-indexed Col，对应 -1）
- 实例：签到 day7 Reward 59812 三行(券1146/加速11003/资源袋3101)误填 idx2=1/2/3 → 导表报 `key:... not existed`/把3101当奖励包；修=全改 1(commit 7ea0a10)。

### 规则1：DropPara 必填（导表 `int('')` 报错根因）

- 即使 DropType=1（单独概率/必掉），DropPara 也**不能为空**
- 通用值：`10000`（同 RewardID 内其他行的取值，表示必掉）
- 报错信号：`reward_def.py line 31, in user_convert_func: item.DropParaVal = int(item.DropPara) ValueError: invalid literal for int() with base 10: ''`

### 规则2：同 RewardID 内 col1 seq 必须连续

- `reward_def.py:139` 强校验 `rewardIds[-1] != rewardIds[0] + len(rewardIds) - 1` → `Exception: rewardID:X ID不连续, minID:.. maxID:..`
- 不要求全表 seq 无空洞，只要求**单个 RewardID 内**连续
- 不要求物理 Excel 行连续，但物理连续是惯例做法

#### ★给**已有组**追加行：必须把原行的 seq 一起挪进新连续段（2026-09-16 挖孔 A 方案实摔）
新增**整组**只要找空闲段（见下「新增行的正确流程」）；但**往已有组里加行**时，原行 seq 的后继号
几乎总被相邻组占死（Reward 表同段的组是逐号紧挨的，如 85306=41003742、85311=41003743…）
⇒ 把新行接到表尾 = 该组 seq 跳号 = 直接导表失败。
**正解**：`col0` 是纯内部序号（外部表一律引 `col1` RewardID，`actv_lookup.py` 注释也写明"col0 是 seq，防拿错行"），
所以**可以安全改 col0** —— 把原行的 seq 一并挪到新的连续 N 连号段：
```
组X: 原行 seq 旧号 → set col0 = NEW     # NEW 取表尾空闲段
     新行1 clonerow --new-id NEW+1
     新行2 clonerow --new-id NEW+2
```
每组占 `1+新增行数` 个连号，组与组之间的段首递增即可。**落盘后必跑全表校验**：
按 col1 分组，`max(seq) == min(seq)+len-1` 必须对所有组成立（我这次 23 组×3 行，一次过）。
☠ 教训：我先把 46 行接在表尾 → 导表 Exception → 全删重做。**改 Reward 表前先读本文件的规则段**，别凭手感。
⚠️ 另注意 `ExportTable.py` 失败时**退出码仍是 0**，必须看输出尾部有没有 `Exception`，别信 exit code。

## 新增行的正确流程

1. **找空闲 seq 段**：扫描 Reward.xlsx col1，找一段长度 ≥ 待插行数的连续空号（一般在表尾 max(seq) 之后）
2. **物理行写入**：在该 RewardID 的现有行紧邻处插入（用 openpyxl 改字面值即可；Reward.xlsx 没有 ListObject 结构）
3. **每行必填**：seq（取自空闲段，连续递增）+ RewardID + ItemType + ItemID + Num + DropType + DropPara=10000
4. **校验**：保存后用脚本反查 → (a) 同 RewardID 的所有 seq 升序排列后是连续整数 (b) 每行 DropPara 非空

## 实战案例：夏日恋语 210921 拜访礼包

- **背景**：在 RewardID=210921（4 行）中补钻石 + VIP 点数 2 行
- **第一次错误**（commit 92e85ff）：写了 RewardID/ItemType/ItemID/Num，但 col1 自动分配到 24157/24158（跳号 24115→24157），col9 DropPara 留空
- **修复1**（commit 6806603）：补 DropPara=10000
- **修复2**（commit 497da29）：4 行 seq 整段改为 24159-24162（空闲段），同 RewardID 内连续

## 删行操作

### 规则3：删行后剩余 seq 不需要前移
- 删除某 RewardID 内的一行 seq 后，剩余行天然相邻（如 [a,b,c] 删 a 剩 [b,c] 连续不断号），**不需要重排**
- "seq 必须连续" 只指**同 RewardID 内不断号**，不要求从特定值（如 1）起步
- 验证依据：扫描现有 RewardID 发现 2544 个仅 2 行的 RewardID 中**没有一个**从 seq=1 起步，跨 RewardID 跳号普遍存在
- 删行时务必倒序删（先删大行号），避免行号位移错位

## 模板换皮的占位行陷阱

### 现象：客户端面板显示数量 ×0 的空 ICON
节日换皮活动（如 26情人节→夏日恋语、26情人节→尼罗）的累充奖励/任务奖励面板里第一个 ICON 显示 `×0`。

### 根因
- 模板奖励里有一行 `ItemID=52003 (通用传奇英雄信物) MinNum=0` 的**占位行**
- 换皮时这行占位没有清掉
- 客户端按 "有 seq 就渲染一个 ICON 位" 处理，MinNum=0 → 显示 ×0

### 实战修复（2026-05-25/26 尼罗+夏日累充 ICON ×0 两轮）

**第一轮**（commit 3de76da）：删 20 行 ItemID=**52003**（通用传奇英雄信物）MinNum=0
**第二轮**（commit 32195be）：又发现每个 RewardID 还藏一行 ItemID=**11002**（5 分钟通用加速）MinNum=0，再删 20 行

涉及 RewardID：59401-59410（尼罗 10 档）+ 59501-59510（夏日 10 档）。两轮删完每档只剩 1 个 ICON（女武神勋章 1128 / 抽奖券 1134 等主题道具）。

**教训**：模板换皮的占位**不止一种 ItemID**，至少有两种「装饰性占位」（52003 + 11002）。每次只扫一种很容易漏掉另一种。

### 换皮 checklist 必检项（更新版）

新增/复用 RewardID 后，**扫所有 MinNum=0 的行**（不要按特定 ItemID 扫），如：

```python
for row in ws.iter_rows(min_row=7, values_only=True):
    if row[5] == 0 or row[5] is None:  # col6 = MinNum
        print(f'占位嫌疑 RewardID={row[1]} ItemID={row[3]} Note={row[4]}')
```

观察到的占位 ItemID 段（持续扩充）：
- `52003` — 通用传奇英雄信物
- `11002` — 5分钟通用加速

**架构层修复建议**：在客户端 ICON 渲染逻辑加 `MinNum>0 才渲染 ICON`，可一劳永逸避免每期换皮踩坑。属于后端/客户端代码改动，需立项。

## 直接改 tsv 的两个易错坑（2026-06-04 夏日装饰礼包补钻石/VIP 踩坑）

### 坑A：tsv_edit.py 是 0-based，列含义别记错（把 ItemType 当 seq 改了，酿成大错）
`tsv_edit.py show` 输出 `[0]..[13]` 是 **0-based**，但本文上方字段表是 **1-based xlsx 列**，错位 1。0-based 对照：
- `[0]` = ID（行编号/本文"seq"）　`[1]` = RewardID　**`[2]` = ItemType（道具=1）** ← 不是 seq！
- `[3]` = ItemID　`[4]` = Note　`[5]` = Num/MinNum　`[7]` = DropType　`[8]` = DropPara
- 教训：曾把 `[2]`(ItemType) 当 seq 从 1 改成 2/3/4 → 道具类型坏了游戏不发奖；且 ItemType=3/4 的异常行被旁人当垃圾误删。**改前先 `show` 看清，钻石/VIP/券都是普通道具 ItemType 必须=1。**

### 坑B：导表硬校验"同 RewardID 内 ID(col[0]) 连续"，报错信号明确
- 报错：`rewardID:210917 ID不连续, minID:24114 maxID:24297`（reward_def 强校验，build FAILURE 但 gate_rc=0）
- 根因：给 RewardID 补行时用了表尾空闲号(24296)，与原行(24114/24115)断号。
- 修法：**把该 RewardID 的所有行 col[0] 整组重排到一段连续空闲号**（如三礼包各4行 → 24302-24305/24306-24309/24310-24313），物理也挪到表尾连续。col[0] 只是 Reward 内部行号，外部按 col[1] RewardID 引用，改 col[0] 不影响引用。
- ⚠️ 之前误以为跳号没事（被旧导表 SUCCESS 误导）——实际现在强校验，必须连续。
- 改完别忘 [[reference_x3_tsv_export_migration]] 顶部的 xlsx-tsv gate：只改 tsv 会触发 gate 两步同步。

## 坑C：假道具不能投放进 Reward（2026-06-15 世界杯商会赠礼踩坑）
- 报错：`Exception: ID: <rowID> 不能投放预览道具 <itemID>`，build FAILURE。
- 根因：该 item 的 **Item 表 col2(0-based)= "假道具"** —— 是某系统的**展示/预览用占位道具**，不可作奖励发放。典型：**商会赠礼I~V (12101-12105)**(col2=假道具,图标DK_Icon_guild_gift_purchase1)=公会赠礼**购买界面展示图标**，不是真道具。
- 商会赠礼的真相：是「买礼包→给公会送礼」的**系统特权**(UnionGift)，按 IAP 价格档自动挂(UnionGiftCfg 编号201-205,类型2=商会礼物)；公会成员实收=Reward 404001-404005=钻×1+5分钟加速×N。**整套不在礼包 Reward 里配**，礼包侧无需配它。
- **配 Reward 前先验**：`awk -F'\t' '$1==<item>{print $2}' Item__Item.tsv`，col2 是"假道具"的一律不能进 Reward。

## ⚠️改 Reward 表的正确姿势(2026-06-15 血泪：别裸 python 整组重写)
- **单格改(换item/改数量)→ 用 `tsv_edit.py set`**(保LF、单格、不动行结构)，`git add tsv` 后 **pre-commit gate 自动同步 xlsx**(显示"auto action staged"+mismatch=0)，一次过。
- **裸 python 整组重写行(加/删行+重排ID)→ 翻车**：split('\n')/join 易破坏行尾→引入 CRLF(gate crlf≠0 拒)+round-trip 不稳(mismatch),手动 `--from-tsv`/`--from-xlsx` 反复同步只会越弄越糟(mismatch 0→3)。
- 真要加/删行：能用单格替换达成目的就别加减行(如把第5物换成另一道具,而非删行重排)；非加行不可时，**改完用全仓 `python scripts/sync_xlsx_tsv.py` 验 mismatch=0 且 crlf=0 再提交**，崩了立刻 `git reset --hard origin/<branch>` 回纯净态别硬怼。

## ⚠️备注列(Note·idx4/col5)是 stale 垃圾，判道具真身必须查 ItemID(2026-06-29 深海BP差点误改一片好奖励)
- **Note 列(0-based idx4)= 纯人类备注·克隆行时不更新·与真实 ItemID 大面积对不上**。换皮/克隆来的 Reward 组，Note 留着源节日的旧名（如深海BP组142里 item154001 Note 写「争霸奖券」实际=自选家具木匣·item11004 Note「10 Vip点数」实际=1小时通用加速·一片 item 都挂着「一封情书」其实是钻石/加速/技能书）。
- **铁律：判断某奖励格"是不是串味/外来道具"，一律 `awk -F'\t' '$1==<ItemID>{print $2}' Item__Item.tsv` 查真名，绝不信 Reward 的 Note 列**。我曾按 Note 列向用户 flag「BP里有GvG争霸奖券/情人节遗留」→用户授权全改→查真身才发现奖励其实全是正常通用资源(加速/技能书/钻石/信物)+深海藏宝图，**唯一真外来物是表情item15418**(客户端只读 ItemID 渲染·玩家游戏里看到的是真道具图标·Note 不进客户端)。险些把一套合理BP砸成清一色藏宝图。
- **可选清理**：Note 全刷成真名脚本=遍历目标组行·`Note=Item[ItemID].name`·只改 idx4·字节安全(io utf-8 newline=''·split/join '\n')。纯可读性、不影响导表/发奖。深海BP组142(4034101-120/201-220/301-320共80行)已刷43处真名(commit abf25bb·jolt#1370 SUCCESS)。

## 🔁「整组复制翻倍」bug 识别 + 去重修法(2026-06-26 节日礼包翻倍事故·MR!43)
master 上一批奖励组被同一 bug **整组复制**(组内所有行整块复制一份→玩家实得2倍),团队分轮修。识别+修法可复用：
- **识别 signature(比"组内同道具≥2次"更稳)**：`组内每个道具都出现偶数次` → awk 按 RewardID 聚合,某组所有 ItemID 计数全偶=整组复制嫌疑。`{grp[$2]=grp[$2]" "$4;it[$2"|"$4]++} END{逐组判所有item计数%2==0}`。再按 id 段(节日=210xxx/211xxx)过滤。⚠️ "完全相同行(组+item+num+DropPara)重复"扫法**偏保守会漏**(非字节级复制的漏掉),实测 23 vs 团队基线法 106。
- **🔴正确目标来源=该表自己的 git 历史(铁律,2026-06-26 翻车纠正)**：去重要还原到「翻倍前的单份态」，**必须查该表本身的提交历史**找翻倍 commit 前一版(`for c in $(git log origin/master -15 -- Reward.tsv); do git show $c:..|awk '组行数'; done` 看行数 5↔10 震荡,取 5 的那版逐行内容)。**绝不能拿落后主干一大截的旁支当"正确态"**——`master_fix_fes_pack` 落后 1366 提交,它的 210919=4行 是「×10 券还没合进来的远古态」,我误信它把**合法的 ×10 券当脏数据删了**(10→4)，AI 审 MR 抓出，纯去重应是 10→**5**(保留 ×10)。
- **★纯去重原则=只撤销复制,不做"这行像脏数据"的额外判断**：整组复制=`[N行单份]×2`,正确修=**只删后半 N 行**(前半已是连续 seq 块→**不用重排**,更简单)。210632/210919 单份就是 5 行(含 1134/1128 的 ×10 **和** ×80 两条券,合法),别因为"和 tier1/2 单条券不同构"就删 ×10——tier3 本就允许多档券。**少动=安全**。
- **共享组坑**：210521/210632/210919 等组 id 与 `Route__RouteLevels`(海域航线掉落)/UnitConfigMonster 撞车共享(同 RewardID 被礼包+航线掉落都引用)→ 去重是干净2×时,删复制块对两个消费方都对;但务必先确认非"两消费方各自的真实行被合到一组"。
- **WC 不在 master**：世界杯 894/211 全套只在 dev_festival,master=0,故 master 的翻倍 bug 不碰 WC(查 `git show origin/master:tsv/Pack__Pack.tsv|awk '$1+0>=894010'`=0)。

## 🔢 Reward seq(col0) 连续性铁律(2026-06-26 复核确认,改/删行前必读)
- **表头注释自带规则**：Reward__Reward.tsv **第4行 col0 注释=「该列仅保证不重复即可」**,col1=「相同ID为同一个掉落包」;第5-7行是 seq 段位分配注释(8000付费/9000每日特惠/10000治疗)。即 **col0 硬规则=全局唯一(允许空洞)**。
- **叠加 reward_def 强校验**：**同 RewardID 内 seq 必须连续**(max-min+1==count,断号报 `rewardID:X ID不连续`)。
- **删行修法(不全局重排,省巨大diff)**：删组内部分行后若断号,**只把该组保留行 col0 重排回本组自己的连续低位**(如210632删后保留4行→25192-25195),其余全局留空洞=合规(表规则允许)。**别全局renumber**(会动几千行+可能破坏段位语义)。
- **字节安全删行**：读 bytes→`split(b"\n")`→处理→`join(b"\n")`→写 bytes,**绝不 decode/re-encode 行尾**(防 CRLF)。删行+改col0 后必验:①各组组内连续 ②全局无重复 seq ③`grep -c $'\r'`=0。
- **终极校验=本地 `cd Tools/table_exporter && python ExportTable.py`**(纯Python,跑真 reward_def),尾部 `protoc编译成功+bytes生成+MD5`=过。**当前仓 xlsx 已基本退役(git tracked xlsx仅2个,Reward.xlsx不在内)→ Reward 改动纯 tsv commit,无需同步 xlsx**。

### ★最常见触发源=给「已有组」追加道具行时把新 id 追到文件末尾(2026-06-30 深海累充骰子事故)
- **场景**：要给已存在的 reward 组补一种道具(如给累充档加骰子),图省事把新行**追到文件末尾取 全表max+1**→新行 id 落在远离原组其它行的号段→**组内 id 一下从 25488 跳到 15904123 = 断号** → `rewardID:X ID不连续`。
- **正确姿势**：给已有组加行,新行 id **必须紧贴该组现有行(连续)**;原组号段没相邻空位就**整组重排到一段干净连续空号**(每组成连续块),别只图新行取 max+1。
- **实例(深海累充 59850-59858)**：某 agent 给 9 个累充档(原各发 1200券·id 25488-496)追加 9 行骰子 1057(追到末尾 id 15904123-131·复用组号)→ 每组 2 行 id 断号 → 9 组全违规。修=18 行重排进 15904163-180·每组配连续对(commit X3NEW-·feature/reward-seq→dev_festival)。
- **★jolt 绿 ≠ 安全(关键·别被骗)**：此校验在 origin 的 `reward_def.py` 里(commit 70e5013),但**Jenkins jolt 构建机的 exporter 快照可能旧、漏跑这条**——实测坏行在 dev_festival 上 jolt #1400 仍 SUCCESS,而本地 ExportTable(当前代码)必挂。**结论：配完 reward(尤其多道具组/追加行)别只看 jolt 绿,本地按"组内 max==min+count-1"自查或跑本地 ExportTable**。

### 🔀 奖励展示顺序 = 组内行(seq col0)升序(2026-06-30 用户截图"顺序反了")
- 客户端面板里多道具的**显示左右顺序 = 该 RewardID 组内行按 seq(col0) 升序**。要调展示顺序=**调组内两行的 seq 相对大小**(谁想排前给谁小 seq),**不改 item/数量**,seq 仍保持组内连续。
- **多档活动新加档位必须对齐既有档位的 item 排列**:实例深海累充 59859(20000档)罗盘1057/券1200 顺序与其它9档(59850-858=券前罗盘后)相反→把券800排小seq(25496)、罗盘45排大seq(25497)对齐(commit a1cebce)。根因=累充agent加第10档时两行顺序填反。**接管累充/多档奖励改顺序先比对兄弟档,别孤立判断。**

## 🚪 master 受保护→走 MR(2026-06-26 实操路径)
- worktree 隔离: `git worktree add ../gdconfig-<名> -b fix/<名> origin/master`(基于 master 不是 dev_festival);改完 commit(`X3NEW` 前缀)+`git push -u origin <分支>`;完事 `git worktree remove ../gdconfig-<名> --force`(改动已推送则安全),主仓 dev_festival 不受扰。
- **建 MR = GitLab API**(项目 `x3/gdconfig` id=**4454**)：`POST /projects/4454/merge_requests` source/target=master/title。🔴**坑：title/description 含中文走 `--data-urlencode`(form)会 500 Internal Server Error**;先用**纯英文 title** POST 建出 MR,再 **PUT 用 JSON body(`Content-Type: application/json`, utf-8)** 补中文 title+description=成功。Token=`$GITLAB_TAP4FUN_TOKEN`(len20)+`PRIVATE-TOKEN` header。

## 相关

- 改 tsv 不碰 xlsx（导入只认 tsv）见 [[reference_x3_tsv_export_migration]]
- Pack ID 段分配见 [[reference_x3_config]]
- 配置写完必须反查见 [[feedback_plan_index_must_be_fixed]]
- 节日换皮完整工作流 [[reference_reskin_workflow]]

## ★两条会卡导表的硬约束（2026-07-28 马戏纪念卡实战，往现有包加行必踩）
校验代码＝`Tools/table_exporter/def/reward_def.py`。**往任何已有 Reward 包追加行之前先读这两条**，否则本地 ExportTable 直接 Exception。

### ① 同一 RewardID 内 `DisplayOrder`(col14) 不能重复
`reward_def.py:70` — 报错文案 `rewardID:%s DisplayOrder 重复: %s (ID=%s 与 ID=%s)`。
🪤**克隆现有行来加内容时最容易中招**：col14 被一起抄下来 → 同组两行同序。**新增行必须给组内唯一的 DisplayOrder**（取该组现有 max+1）。

### ② 同一 RewardID 内 `ID`(col0) 必须是**连续区间**
`reward_def.py:136-142` — `rewardIds[-1] != rewardIds[0]+len-1` 即报 `rewardID:%s ID不连续, minID:%s maxID:%s`。
🪤**这条最反直觉**：不能像别的表那样"取全表 max+1 追加到末尾"，因为新 ID 跟原包的 ID 段隔了十万八千里。
**正确姿势**：
- 给**现有包加行** → 要么用该包 `maxID+1`（须确认没被别的行占用），要么**整包搬到一段全新的连续 ID 区间**（原行改 col0 + 新行接尾）。col0 只是行唯一号、不被外部引用（外部引用的是 col1 RewardID），**改它是安全的**。
- **新建包** → 整包分配一段连续 ID 即可，天然满足。
- 分配连续段的做法：从一个高位起点扫，找长度 k 的全空闲连续块，边分配边记进 avoid 集防同批互撞。

### ③ 换皮加东西前必查「这个包被几个组共用」
马戏大富翁累计的 8 个包 `4200001-4200008` **同时被组 100(深海)/101(马戏)/102(常驻航海之路) 引用** → 直接往包里加纪念卡＝深海和常驻也跟着发。**必须克隆出专属包再改指向**（本次 → 4200014-4200021，改 `ActvVoyageOtherReward` 组 101 的 8 行 col3）。
反例对照：开箱累计 `30940-30946` 只被组 1016 用＝马戏专属，可直接加行。
**查法**：按引用表的「组列」聚合，看同一个 RewardID 出现在几个组下。

## 🔧 别再手工数连号了：`KB\方法论\tools\x3_reward_group_fix.py`（2026-08-26 固化）
本篇「两条会卡导表的硬约束」已被工具化，往现有组加行**前后各跑一次**：
```bash
python x3_reward_group_fix.py --repo <gdconfig工作区>                    # 只读体检
python x3_reward_group_fix.py --repo <...> --fix                         # 自动整组挪号（优先原地保号，最小 diff）
python x3_reward_group_fix.py --repo <...> --fix --front 62201=5304302   # 顺便把头奖排到组首
```
四项一次查完：①同组 `ID(col0)` 连号 ②组内 `DisplayOrder(col14)` 不重复
③`DropType(col7)`/`DropPara(col8)` 非空 ④全表行 ID 不重复。挪号后自带自检，不过就不写回。
- 安全依据：`ID(col0)` 是纯内部列（表 row4 原话「该列仅保证不重复即可」），全仓无外部引用 ⇒ 可挪；
  `RewardID(col1)` 是外部引用键，工具**绝不改它**。
- 反向验证过：拿它修 2026-08-26 周年纪念卡那 17 个组，产出与手工改的结果**逐字节一致**。
- ⚠️ 挪号目标段先用 `x3_id_crossbranch_check.py` 双查 dev + dev_festival 空闲（本工具只看当前工作区）。
- ⚠️ 修完仍必须跑 `Tools/table_exporter/ExportTable.py`（exit 0 + 三行成功标识）兜底。

## 跨分支传播 Reward 改动：禁 cherry-pick，改用「按各分支基线重跑脚本」（2026-08-27 实证）

CLAUDE.md 的「单改动传播 dev→qa→master 配方」默认走 cherry-pick，但**对 Reward 表不适用**：

- Reward 有两层硬约束：**组内行 ID 必须连号** + **全表行 ID 唯一**（`x3_reward_group_fix.py` 就是为此存在）；
- 各分支的行 ID 空间早就分叉了（同一改动在 dev_festival 挪到 `16104770`，在 dev 可能是别的号）；
- cherry-pick 会把「源分支算出来的具体行号」硬搬过去 ⇒ **撞号 / 断连号**，导表拦。

**正确姿势**：不搬结果，搬**做法**——在每条目标分支的基线上**重跑同一套脚本**，让挪号工具按该分支的现状各算各的。
无需为此新建 worktree，用「临时替换单文件 + 造 blob」即可，全程不碰工作区：

```bash
git show origin/<目标分支>:tsv/Reward__Reward.tsv > tsv/Reward__Reward.tsv   # 临时换成目标分支的
python <改动脚本>              # 重跑，脚本内部会调 x3_reward_group_fix.py --fix
# 断言：目标状态对 + `git status --porcelain | wc -l` == 1（只动这一个文件）
git hash-object -w --path tsv/Reward__Reward.tsv tsv/Reward__Reward.tsv     # 造 blob
git checkout -- tsv/Reward__Reward.tsv                                       # 立刻还原
```
再用 `git read-tree origin/<分支>` + `update-index --cacheinfo` + `commit-tree` 造提交推分支提 MR
（姿势同 [[workflow_x3_protected_branch_mr]] 的零接触提交法）。
⚠️ 先确认 `x3_reward_group_fix.py` 只碰 `Reward__Reward.tsv` 这一张表（实测是），否则临时替换法会污染别的表。

## 查「某道具还有没有别的投放渠道」：别只 grep Reward（2026-08-27 踩坑）

判断「删了这处投放会不会导致零渠道」时，**只在 `Reward__Reward.tsv` 里 grep 会漏**——
集市/兑换类投放走 **Exchange 表**，不进 Reward。本次 `5304312 主题头像框` 在 Reward 里 0 命中，
实际在珍宝集市 Exchange 组 1346/1347 好好地投着，差点误判成「没配」。

⇒ 一律用 `KB\方法论\tools\x3_item_drop_map.py --repo <worktree> <道具ID...>`，它覆盖六个渠道
并会单列「集市兑换（不走 Reward 组）」，还顺带算「人人可得总量 / 榜奖单人最多 / 全服实发」。

## ☠ 两条「组内」硬约束：ID 必须连续 + DisplayOrder 必须唯一（2026-09-02 实证，导表硬拦/静默挂）

给已有奖励组**追加行**时最容易同时踩这两条：

### ① 组内 ID 必须连续（导表**硬报错**，好在拦得住）
```
Exception: rewardID:15901343 ID不连续, minID:16104821 maxID:16104838
```
`Reward.ID` 虽然只是行序号（**外键是 `RewardID` 组号**，见本文前段），但导表校验要求
**同一 `RewardID` 的所有行 ID 连成一段**。所以「在表尾取个空号插进老组」必挂 ——
老组占 `...821~825`，而 `...831~836` 早被别人的组占了，新号只能是 `837+`，于是不连续。

✅ **正解：把整组搬到一段全新的连续号里**（改号安全，因为无人按行 ID 引用）：
```
组A 5行 + 新增2行 -> 重排为 16104837..16104843 (7个连号)
组B 5行 + 新增2行 -> 重排为 16104844..16104850 (7个连号)
```
顺带把行**物理位置**也挪到该号段该在的地方（保持文件 ID 大致升序），别让号段跳来跳去。
`DisplayOrder` 本表惯例 = 自己的 ID，改号时**两列一起改**。

### ② 组内 DisplayOrder 必须唯一（导表也硬拦，但**跨分支合并时会静默挂**）
```
Exception: rewardID:2075 DisplayOrder 重复: 1 (ID=16010110 与 ID=41001300)
```
往组**头部**插行、却没重排老行的 DisplayOrder ⇒ 组内出现两个 `DisplayOrder=1`。
☠ 这条在「A 分支把新行搬到 B 分支」时特别阴：单看两边各自都合法，合完才炸，
而 pre-push 钩子只审改动行、审不出「新行和没动过的老行撞」（2026-09-02 把 qa 干挂过，见
[[workflow_x3_config_merge_truth]] 第四层）。

### 收工自查（改完 Reward 必跑，比等导表快）
```python
byg=defaultdict(list)                       # RewardID -> [ID...]
for r in rows: byg[r[GI]].append(int(r[0]))
for g,v in byg.items():
    v=sorted(v); assert v==list(range(v[0],v[0]+len(v))), ('ID不连续',g)
seen=defaultdict(set)                        # 组内 DisplayOrder 唯一
for r in rows:
    assert r[DO] not in seen[r[GI]], ('DisplayOrder重复',r[GI],r[DO]); seen[r[GI]].add(r[DO])
```

## ☠ 删 Reward 行必须顺移补号：同一 RewardID 组内 col0(ID) 必须连续（2026-09-02 周年福箱榜奖实证）

- 导表器 `Tools/table_exporter/def/reward_def.py` 有硬校验：把同一 `RewardID` 组的所有 `ID`(col0) 排序后，
  必须满足 `max == min + 行数 - 1`，否则 **导表直接抛 Exception**：
  `Exception: rewardID:62211 ID不连续, minID:16104500 maxID:16104507`
- ⇒ **从奖励组里删掉一行，不能只删**，要把该组剩余行的 col0 重新顺移成 min..min+n-1（组的行可能分散在文件多处，别只改邻近块）。
- ☠ **表头注释「该列仅保证不重复即可」是过时的**，别信；连续性约束是后加的兜底，只在 reward_def.py 里。
- `col14 = DisplayOrder` 才是显示顺序，与 col0 解耦（`# col0 连续性: 内部兜底约束，与显示顺序解耦`）。
  顺移 col0 时 **DisplayOrder 不要动**，显示顺序就不变。col0 无外部引用（其它表引用的是 RewardID 组号，不是行号）。
- ⇒ 判「删行改对没有」的唯一硬标准 = **本地 `python Tools/table_exporter/ExportTable.py` exit 0 且无 Exception**；
  只看 git diff 干净是查不出这个的（10 行纯删除看起来完全正常，一导表就炸）。

## 「x0 占位行」= 界面显示但不发放（同案）

奖励行写成 `MinNum=0 / DropType=2 / DropPara=0` 时，客户端奖励预览**照样把这个道具画出来、显示 x0**，
但实际发放为空 → 玩家看到"榜奖有勋章"其实拿不到。周年福箱世界榜 62211-62215 / 62311-62315 各有一行这种
1227 周年纪念勋章占位（gdconfig MR !568→dev_festival / !569→qa 已删）。
⇒ **巡检榜奖/礼包时，凡 MinNum=0 或 DropPara=0 的行都当红旗**，不是"配了但给0"，是"白显示一格"。

## ☠ 组内行 id 必须**严格连续**（2026-09-04 周年表情礼包实踩，导表当场 raise）

`Tools/table_exporter/def/reward_def.py` 尾部有一道硬校验：把同一 RewardID 的所有 col0 行 id 排序后，
`if rewardIds[-1] != rewardIds[0] + len(rewardIds) - 1: raise Exception("rewardID:%s ID不连续, minID:.. maxID:..")`。

⇒ **往已有组追加行时，新行 id 只能紧接该组现有 id 往下排，不能另开号段。**
实踩：给签到组 `62904`（现有唯一行 `16103505`）追加一行，我按"新号段不撞车"的习惯开了 `16105001+`，
导表直接 `rewardID:62904 ID不连续, minID:16103505 maxID:16105008`。改成 **`16103506`** 才过。

**和 DisplayOrder 是两回事，别混**：
- **col0 行 id** → 组内必须连续（本条，内部兜底约束）
- **col14 DisplayOrder** → 组内唯一即可，习惯写成 = 行 id（管显示顺序）

**How to apply**：
- 新建组：随便挑一段连续号（如 `16105001-16105007` 分给 3 个组，每组内部自己连续）✅
- 追加到旧组：先 `awk -F'\t' '$2=="<组号>"{print $1}'` 看现有 id，**取 max+1**；被占了就整组挪到新的连续空段。
- **★整组挪位已实操验证（2026-09-07 周年巡游）**：给组 `62641`（现有行 16103120/16103121）加一行，
  下一个号 `16103122` **被组 62642 占了** ⇒ 把 62641 的 2 行 + 新行整体重排到 `16106001-16106003`。
  **组号不变，所以引用方完全不受影响**（本案引用方＝`BattlePassScoreReward` 组164 的 Lv1 `SuperReward`=62641）——
  行 id 只是行号、`DisplayOrder` 跟着改成新行 id 即可，`RewardID`（组号）才是外键。
  ⇒ **别为了「避免动老行」去硬塞一个不连续的号**，导表会 raise；整组重排才是正解。
- 本地 `ExportTable.py` 能抓到这条，**jolt 也能，但先本地跑省一轮**。

## 道具真名走 i18n `TXT_Item_Name_<id>`，别信表里的「道具名」列（2026-09-08/09 连踩两次）

`Item.tsv` 和 `Reward.tsv` 的「道具名」列都是**给策划看的可选注释列**：
`Reward` 表 34601 行里 **3386 行（9.8%）为空**，`Item` 表空得更多。
按它查/筛会两头出错——查不到（空行），或按关键字筛出一堆假阳性。

**正解**：

```bash
# 按 id 查名（$4 = 中文列）—— 这里的 tab 必须是真 tab，写法见下面的坑
grep -m1 "^TXT_Item_Name_<id>	" tsv/i18n/Text__Text.tsv | awk -F'\t' '{print $4}'

# ★按中文名反查 id —— 一律用 awk，别用 grep
awk -F'\t' '$1 ~ /^TXT_Item_Name_[0-9]+$/ && $4 ~ /关键字/ \
    {id=$1; sub("TXT_Item_Name_","",id); printf "%-9s %s\n", id, $4}' tsv/i18n/Text__Text.tsv
```

### ☠☠ `grep -E` 里的 `\t` **不是制表符** —— 静默返回空，最坑的假阴性（2026-09-09 实撞）

我写过 `grep -E '^TXT_Item_Name_[0-9]+\t' ...`，**GNU grep 的 ERE 不认 `\t`**（当成字面 `t`），
结果**一条都匹配不到、还不报错**。据此我一度判定「周年兑换店里没有『万能传奇信物』这东西」——
实际它明明存在，纯属搜法坏了。

**规避**：
- 反查一律走 **`awk -F'\t'`**（awk 的 `-F'\t'` 认真 tab）
- 非要用 grep 就写 `grep -P '\t'`（PCRE）或 shell 的 `$'\t'`：`grep "^KEY$(printf '\t')"`
  - ☠️ **本机 Git Bash 的 `grep -P` 在中文项目里直接报废**：`grep: -P supports only unibyte and UTF-8 locales`（2026-09-21 Unity 诊断实证，locale 非 UTF-8）。它**报错 + 返回空**，极易被当成「没搜到」而下错结论。替代：PowerShell `Select-String -Pattern '<正则>'`（原生 .NET 正则，中文无碍）或 `awk`。
- ⚠️ **通用教训**：一个「按名字/关键字反查」返回 0 结果时，**先拿一个已知一定存在的值自测搜法**，
  再下「不存在」的结论。本次若先搜一下 `万能传奇信物` 就能立刻发现搜法坏了。

⚠️ **有些道具连 `TXT_Item_Name_` 行都没有**（实测 `1057` 航海罗盘、`1214` 庆典弹珠 都没有）。
这时只能回落到 `Reward` 表里别人填过注释的那些行去认名字。
⇒ **「查不到 i18n 名」不等于道具不存在**，别据此判缺配。

### 按**英文名**反查：`$4`=中文 `$5`=英文，且用户口头给的英文名常常不准（2026-09-09）

用户问「phantom gold 这张纪念卡是啥」，直接搜 `Phantom Gold` **零命中** ——
配置里真名是 **`Phantom in Gold`**（多了个 in）。

```bash
# ① 英文列($5)只搜单个词，别搜整个短语
awk -F'\t' '$1 ~ /^TXT_Item_Name_[0-9]+$/ && $5 ~ /[Pp]hantom/ \
    {id=$1; sub("TXT_Item_Name_","",id); printf "%-9s %-18s %s\n", id, $4, $5}' tsv/i18n/Text__Text.tsv
# ② 从中文侧反推：把英文词拆成中文语素猜(gold→鎏金/金, phantom→魅影/幻影)，再拿 $4 搜
```
本次靠 ②「鎏金=gold、魅影=phantom」先命中 `180084 鎏金魅影`，再用 ① 复核英文名坐实。

⇒ **口头英文名只当线索、不当关键字**；搜不到先拆词/换中文侧，别下「这东西不存在」的结论
（同族教训＝上文 `grep -E \t` 那条：反查返回 0 先自测搜法）。

已落实的周年庆道具 id（省得下次再查）：

| id | 名称 | id | 名称 |
|---|---|---|---|
| `1057` | 航海罗盘 | `1226` | 周年庆典钥匙 |
| **`1058`** | **海神罗盘** | `1228` | 周年寻宝券 |
| `1214` | 庆典弹珠 | `1230` | 万能互动信物 |
| `52003` | 万能传奇信物 | | |

## ☠☠ 挑新奖励组号：「Pack 表没这个号」**不等于**「组号空闲」（2026-09-09 差点冲掉 ROI 锚包）

给周年三条连锁加档时，罗盘线下一个空号是 `207114`/`207115`，**Pack 表里确实没这两行** ——
但 `Reward` 里 `组207114`/`组207115` 各有 3 行，且被 **Pack `13017`/`13018`（航海罗盘纯直购包）** 引用，
正是 `reference_x3_roi_valuation` 里当 ROI 锚的那批（1.00 个/$）。占用它们＝直接冲掉锚包。
实测 `207114`–`207129` **整段**都是这种情况，`207130` 起才空。

**根因**：很多模块的惯例是「奖励组号 = Pack 号」，但**反过来不成立** ——
组号可以被**别的 Pack** 借用（`13017` 的组就叫 `207114`）。

⇒ **挑新号的正确姿势**（三查，缺一不可）：
```bash
awk -F'\t' -v P=<号> 'NR>4 && $1==P{n++} END{print n+0}' tsv/Pack__Pack.tsv     # Pack 表有没有这行
awk -F'\t' -v P=<号> '$2==P{n++} END{print n+0}' tsv/Reward__Reward.tsv          # 有没有人拿它当组号
for f in tsv/*.tsv; do ... done                                                  # 稳妥起见全表 grep 一遍
```
本次最后是**全 tsv 扫零命中**才敢用 `207130`/`207131`。

## ☠ Reward 表的备注列是 **0基11（col12）**，0基10 是 int 列（2026-09-09 导表被拦）

我把备注写进 0基10，导表直接
`ValueError: could not convert string to float: '26周年庆-罗盘连锁新增免费档'`。

| 0基 | 内容 |
|---|---|
| 0 | 行 id |
| 1 | **奖励组 id**（Pack 引用的就是它） |
| 3 | 道具 id |
| 4 | 道具名（**可选注释列**，可空，见上文 i18n 那段） |
| 5 | 数量 |
| 10 | `cs\|int` —— **不是备注**，塞字符串会 ValueError |
| **11** | **备注列**（无类型标记的注释列） |
| 14 | DisplayOrder（习惯 = 行 id） |

⇒ 新增行别凭印象填列，**先 `show` 一个同族老行**看每列样例值再照着填。

---

## ☠ Reward__Reward.tsv 不能按行 split 后再 join 重排（2026-09-22 实证）

表头前几行有**带换行的引号单元格**（`"8000-付费使用\n9000-每日特惠礼包占用..."` 这种注释列），
所以：
- `txt.split('\n')` 会把一个表头单元格拆成十几条"假行"；
- 用 `csv` 读进来再 `csv.writer` 写回去，引号/转义会被重新规格化，**整表 diff 爆炸**。

**安全改法 = 只动目标物理行，别碰其余字节**：按「物理行首 = `<ID>\t<RewardID>\t`」精确定位，
整行删除或整行替换，其余行原样保留再 `'\n'.join`。改完必须断言：
① 命中行数 == 预期；② 命中行的 ItemID/数量与预期一致（防 ID 漂移改错行）；
③ 改完该组剩下的行是你要的那几行。

**删行不用重编号**：同组 ID 要求连续，一组两行删掉一行后只剩一行，连续性天然成立。
（要**加**行才需要 `reward_group_migrate.py --start-seq` 挪号。）

## ☠ 新建 Reward 行 id 别用「当前分支全表 max+1」（2026-09-24 万圣福箱实证）
dev_festival 的 max=41005465，但 41xxxxxx 段在 dev（21 行）/ dev_festival_10（100 行）上已被别的提交占 ⇒ max+1 必撞。
做法＝选一段**所有在途分支并集都空**的固定段专用（万圣福箱=16107000-16107999），`x3_id_crossbranch_check.py --branches` 带全在途分支验。


## ☠ 同组行号必须连续（导表硬校验，2026-10-12 事故）
往已有 Reward 组加一行时，新行 ID 必须和该组现有行**连号**（导表报 `rewardID:<组> ID不连续, minID:… maxID:…`）。组后一个号被别的组占了 ⇒ 把整组搬到新的连续空号段（三分支 dev/df/qa 查空），不要插个远处的空号。
☠ 机检必须在合 MR **之前**：本地 ExportTable 非 exit0 就停，别和 push/merge 串在一条命令里（!3537 就是这样把 df 导表弄挂、靠 !3538 修回）。

## ☠ 同一个 RewardID 组内的行 ID 必须连续（10-14 实证）
- 导表报 `rewardID:<组> ID不连续, minID:.. maxID:..`。往已有组里追加行时，不能拿空闲号段里的 max+1，要把相关组整段按文件顺序重排 ID（组内显示序号第 15 列也跟着重排）。

## DropType=2 是相对权重，不要求总和 10000（10-14 核代码）
- `EndowHelper.DoEndowReward`：DropType=1 是逐行万分比；随机组（RandomIDs）走 `GetWeightRandom(Weights)`，按比例抽。
- pf-robot 会把「权重和≠10000」报成「有概率什么都不掉」，这是误报。为了过审，补齐时把差额加到最常见的那行，别动稀有件的权重。

## ☠ 同一 RewardID 的行号必须连续（2026-10-20 远航赛实撞）
导表 `gdconfig/Tools/table_exporter/def/reward_def.py` 校验：同一 RewardID 的所有行，行号（col0）必须是连续区间，否则报 `rewardID:<组> ID不连续, minID:.. maxID:..`，整次导表失败。
⇒ 给已有奖励组「补一行」不能随手取空号插进去；做法 = 新建一个组（新 RewardID + 一段连续行号，把原组内容连同新行一起写进去），再把引用方（如 Pass.CaptainReward）改指新组，旧组留着不引用。

- ☠11-10（钓鱼，e8 实测 pre-push 硬拦）：**同一 RewardID 组的行号必须连续**。往已有组「追加一行」时，新行号接不上原段就会被拦 ⇒ 方案里要按「整组搬到新的连续号段（组号、内容、顺序不变）」预留行号，不能只给一个新行号。先确认原行号没被其他表引用。

**单格奖励位只显示组里 DisplayOrder 最小的那一项（2026-11-11 钓鱼图鉴）**：`ItemUnitView.Refresh(rewardID)` 这类单格控件（钓鱼图鉴 MilestoneWidget 等）只露奖励组的第 1 项，其余要领奖时才看得到。一个组里放多样东西时，把**主奖（卡 / 皮肤 / 外显）的 DisplayOrder 设成 1**；只改 DisplayOrder 不影响发放。

- ☠(11-13 e9) **同一 RewardID 的行 ID（col0 seq）必须连续**：导表报 `Exception: rewardID:40530 ID不连续, minID:.. maxID:..`。给已有奖励组加行时，新 seq 要紧贴组的 min-1 或 max+1；后面号被别的组占了就用 min-1（先查 df/master/dev 三分支都空）。排序列 col14 可重复，填新 seq 即排序值（小=靠前）。
