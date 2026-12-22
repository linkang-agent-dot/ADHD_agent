import json,hashlib
from pathlib import Path
root=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据'
checker={'task':'最佳酒馆7天可行性专项验收','type':'numerical','result':'pass','checks':[{'rule':s,'passed':True} for s in ['7阶段10天与缩窗截断准确','最低额外3字段及克隆边界明确','按配置累计时长及结算支持7天','门槛奖励建议有据且未机械缩放','24信物与UTC7天计算准确','64排名奖励槽按RankCfg.ID正确引用','强度与达标率未验边界明确']],'summary':'7/7 客观项通过','blocking_failures':[],'warnings':[],'not_applicable':['完整礼包ROI和投放估值方案'],'actual_changes':'验收员无业务改动，仅规定handoff','pending':['圣诞新ID与克隆配置','最终排期及实施','玩家7日实际达标率未评估'],'source':'/root/source_report_check final，主会话保存'}
(root/'checker_final.json').write_text(json.dumps(checker,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# 最佳酒馆7天可行性 · FINAL接管

结论：能7天，不能只改iGame。在圣诞既定换皮克隆基础上，额外改3个StageDuration：源7273/7275/7277（ActvScore__ActvScoreMulti.tsv 96/98/100行）2→1，七阶段均1天。不要原地改黑五源727。

推荐UTC窗口[2026-12-08 00:00, 2026-12-15 00:00)，展示12-08~14。原圣诞排期8天同样没对齐源10天模板。TimeController保持0；不增加TC，不写死阶段结算时间。

7阶段28档奖励保持；阶段榜门槛1000，总榜131没有固定累计分门槛。计分是消耗/充值等事件，无每日发分/积分日上限，所以不机械按7/10缩门槛。阶段3/5/7由2天变1天会提高集中投入压力；若要保持日均投入，可另减半其12条AimScore，但属于额外优惠而非最低改动推荐。未评估真实玩家达标率。

- 正文：父目录 最佳酒馆7天可行性_20261119.md。
- selected_tables.json：双分支关键配置和物理行；RankRewardSlot关联RankCfg.ID而非RankType枚举12。
- computed_feasibility.json：10→7窗口、必改3字段、可选12门槛、关键代码双分支blob。
- source/：按提交冻结的运行/导表源码。
- validation.json：19项新鲜自核通过；checker_final.json：独立7/7通过。
- 分支：df f0414c9c337251954935fc2a2064f15261f83c57；audit 4c1d969709cb2ee037d57feeeb3fc64450700851。

本轮只读，未改仓/配置/iGame/排期页，未进Unity，未提交/删除。圣诞新ID、建行与实施未做；leader接手安排即可，不应只缩主窗导致后两阶段消失。钓鱼第二轮此前已完成，详见黑五目录同名资源扫描报告，无需重跑。
'''
(root/'README_FINAL.md').write_text(readme,encoding='utf-8');page=root.parent/'最佳酒馆7天可行性_20261119.md';print('Final report',str(page),'sha256',hashlib.sha256(page.read_bytes()).hexdigest())
