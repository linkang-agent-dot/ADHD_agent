"""One-page read-only feasibility note; source/config changes are recommendations only."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).parent;EV=ROOT/'最佳酒馆7天可行性_20261119_证据';c=json.loads((EV/'computed_feasibility.json').read_text(encoding='utf-8'));d=json.loads((EV/'selected_tables.json').read_text(encoding='utf-8'))
text='''# 圣诞最佳酒馆改7天可行性 · 2026-11-19

**结论：可以做7天，但不能只改iGame窗口；在圣诞换皮克隆基础上，必须额外改3个`StageDuration`字段（2→1），代码不用改。推荐12-08～12-14，12-15 00:00 UTC停止计分（可调）。**

负责人最关心：能不能7天、会不会少阶段/少奖励、最少要改哪里。

| 阶段 | content727当前天数 / 窗口 | 圣诞推荐 | 满档积分门槛 |
|---|---|---|---|
| 1 精英水手 | 1天 / D0 | 12-08，1天 | 70,000 |
| 2 城建加速 | 1天 / D1 | 12-09，1天 | 70,000 |
| 3 英雄晋升 | 2天 / D2～3 | 12-10，1天 | 70,000 |
| 4 研究加速 | 1天 / D4 | 12-11，1天 | 70,000 |
| 5 一掷千金 | 2天 / D5～6 | 12-12，1天 | 50,000 |
| 6 突发危机 | 1天 / D7 | 12-13，1天 | 20,000 |
| 7 声望提升 | 2天 / D8～9 | 12-14，1天 | 70,000 |

**为什么不能只缩窗口：**727是“7阶段、共10天”，不是每天固定一阶段。只把iGame收至D6，第6、7阶段根本开不出来；阶段榜结束时间仍按配置算至第8/10天。原排期写8天，也没有对齐这个10天模板。

**最小配置改动（两分支源行号一致）：**

| 表 / 源行ID / 物理行 | 字段 | 旧→新 |
|---|---|---|
| `ActvScore__ActvScoreMulti.tsv` / 7273 / 96行 | StageDuration | 2→1 |
| 同表 / 7275 / 98行 | StageDuration | 2→1 |
| 同表 / 7277 / 100行 | StageDuration | 2→1 |

这是**缩时额外3处**；实施时克隆圣诞新Content，**不要原地改黑五727**。圣诞AO→新Content的绑定、7条阶段记录及奖励/道具换皮属于原本要做的圣诞建配置工作；本轮未分配新ID。`ActvOnline__ActvOnline.tsv`源10071708在880行，TimeController=0保持不变；万圣10071707在879行同样为0。**不新增TimeCycle，不另改子活动StartTime/Duration**：这里阶段时长由上述StageDuration累计。导表自动重算StageEndDays；跨服阶段榜601～607随之结算，总榜131在iGame主窗口结束时结算。

**奖励与积分是否要跟着缩：推荐先保留（可调）。**

- 仍是7阶段×4档=28档阶段奖励；并没有“第8～10天额外日奖励”。不必删奖励、砍奖励量，也不必改Reward记录。
- 计分按资源消耗、招募、加速、战斗、充值等事件累加，代码为`Score × progress`。727所挂任务无每日发分/签到进度、每日积分上限或必须攒10天才能完成的解锁条件。少3天不等于系统必定少给30%积分；库存/集中消耗可当日计分。
- 跨服**总榜131无固定累计积分门槛**（RankCondition默认0）；阶段榜601～607各需1,000分，`Rank__RankCfg.tsv` 153～159行。积分变少会改变竞争结果，不会触发一个隐藏的“10天总分达标线”。
- 阶段积分奖门槛在`ActvScore__ActvScoreGroup.tsv`，72711～72774、630～657行。原2天的阶段3/5/7压成1天，完成压力会提高：70,000分可由24枚传奇信物计到（3,000/枚），一掷千金满档需50,000钻消费，或其他有效任务/充值组合。**机制上可达，不代表所有玩家自然供给7天必满档**；本轮未查玩家库存或实际7日积分分布。
- 不推荐全表乘7/10：只缩了阶段3/5/7，另外4阶段仍是原来的1天。若目标改为“保持原每日投入压力”，可另将3/5/7的12条AimScore减半（72731～34，638～641行；72751～54，646～649行；72771～74，654～657行）。这会降低满奖所需总投入，属于额外数值优惠，**不纳入本轮最低改动推荐**。

**证据 / 接管：**代码无写死10天：`MultiStageScoreRankCondition.cs:181～205`按StageDuration选阶段；`ActivityUtils.cs:95～106`按StageEndDays求结束时间；导表`actvscoremulti_def.py`逐阶段累加时长；`CrossServerActivityRankMeta.cs:47～49、145～156`按主窗/阶段结算。日期按代码UTC日界：`[2026-12-08 00:00Z, 2026-12-15 00:00Z)`恰好7天（北京时间12-08 08:00至12-15 08:00），不要把运营日期标签误当北京时间00点。

核对版本：dev_festival `f0414c9c337251954935fc2a2064f15261f83c57`；audit-2026-11-18 `4c1d969709cb2ee037d57feeeb3fc64450700851`。727阶段、门槛及5个关键代码/导表文件两分支一致；完整行和源码留在同名`_证据`目录的`selected_tables.json`、`computed_feasibility.json`、`source/`。**本轮只读，未改配置/排期/iGame、未提交、未进Unity。钓鱼第二轮已先前完成，不再重复执行。**
'''
p=ROOT/'最佳酒馆7天可行性_20261119.md';p.write_text(text,encoding='utf-8');(EV/'report_manifest.json').write_text(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'required_extra_changes':3,'recommended_window':'2026-12-08～14，12-15 00:00 UTC结束','recommend_threshold_scaling':False,'pins':c['pins']},ensure_ascii=False,indent=2),encoding='utf-8')
print('Wrote',p,'characters',len(text))
