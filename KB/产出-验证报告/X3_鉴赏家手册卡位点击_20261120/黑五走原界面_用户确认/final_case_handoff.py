import json
from pathlib import Path
R=Path(__file__).parent;D=Path('D:/SeaCombinedRuntime_20261120_1555')
status=json.loads((R/'handoff-mr-status.json').read_text(encoding='utf-8'));review=json.loads((D/'runtime-review.json').read_text(encoding='utf-8'))
assert review['passed'] and not review['visual_review_pending']
mrrows='\n'.join(f'|!{m["iid"]}|{m["state"]}|{m["sha"][:12]}|{m["merge_user"] or "—"}|' for m in status)
text=f'''# FINAL 接管说明

接手人关心：用户定了哪条路、当前代码与平台状态、哪份录像可验收、共享Unity能否接手。

## 当前决策与模块边界

|模块|最终决定与原因|
|---|---|
|海域藏品入口|用户明确：海域里主动选黑五也走原主书架→原UICardBook；只修默认常驻册入口不够。KeepOriginalUI沿UIData及章节点击传递，默认false。|
|11-16分流51ee|保留既有独立入口分流、本地化与大奖预览修复；只对海域上下文抑制重定向，不全局回退。|
|原页展示|普通展示背景/章节牌避免黑字黑底，原标题框按实际字体宽度单行适配；实际册、组、卡、奖励、进度、时间不替换。卡包本地选册与可见册同步，回收币读当前册配置。|
|独立活动入口|106113活动页签仍Festival→Handbook；手册17行绑定仍有必要，不能因为海域不用手册就关掉资源MR。|
|手册首卡|序列化嵌套卡片自己的EventTriggerListener，保证模板Start前绑定。旧OnLoad补3行时机太晚；删3行与17行资源必须同MR原子生效，入口MR只4个C#。|

## 改动与换皮边界

|保留逻辑/骨架|可换数据/资源|
|---|---|
|原书架、原详情、实际卡位事件、章节左右翻页|海域选中的真实册/章配置；普通展示背景依现有常驻册解析，不能按某黑五ID特判。|
|独立Festival/Handbook与活动组宿主|活动106113只定位入口；解锁106911不是同一条活动。新节日继续沿活动配置解析节日册。|
|卡包页/回收页真实行为|卡包列表与回收币跟随实际选中册，不换回常驻币，不用GM伪造已拥有卡。|

## 最终代码与平台回读

入口master c24fd61b3bbd3f6b9362662112458d5763386f68、df 86482982f7dbfb9934203508e90cc29006ef80c9；净4个C#，最终冻结编译master-v2/df-v3均0错，正常push远端一致。

|MR|平台状态|候选SHA|平台合并人|
|---|---|---|---|
{mrrows}

master入口!5953于15:44、资源!5944于15:46由liyinghe合入，平台回读可核；本窗口未执行合并或发DLC。master新版AI note903811为“✅无问题”。df入口!5954已转正式审查并于16:13 close/reopen重触发新版机器人；旧13:56报告不能替代最新4文件审查，以handoff-mr-status.json后续回读为准。

## FINAL 产物与验证

- **最终成片**：`{review['video']}`，{review['duration']}秒连续真实GameView，左游戏右说明；约8.14fps原生采集，输出30fps，已全段解码并抽看20/55/74秒。
- **接触表与原图**：`{D}/接触表_完整实机.png`；screens目录26张1080×1920原图；steps-raw.json与交付片_steps.json保留步骤时间点。
- **机器断言**：flow-results.json；四入口C#+手册C#/prefab与对应候选文本相等：source-equivalence.json；本轮Editor编译CS错误0：runtime-review.json。
- **已覆盖**：海域原册首卡；原页选黑五六章→原详情首/二卡、六章翻页与末章首卡；黑五卡包与配置回收币230015；实际活动中心106113页签→Festival→手册普通/黑金首/二卡；再次海域仍原页。真实点击使用完整pointerDown/up/click。
- **边界**：QA32693/3080，实际卡数量0，原详情为未拥有态加号、卡名/ID正确；未验证已拥有立绘、真实交易、许愿提交或HUD组入口。活动组168宿主是准备动作，真正被点的入口是106113页签，没有直接Show卡册或手册冒充入口链。
- **还原**：`{D}/最终还原回执.json`九项true，6登记文件、HEAD/index/status逐字节一致，原MVID93900a16加载、helper不存在、Edit稳定、偏好/GameBoot复原；共享owner已交回leader。GUI finish/complete已通过。

## 历史与保留目录

|目录/版本|性质|
|---|---|
|D:/SeaCombinedRuntime_20261120_1555/*_交付.mp4、接触表、回执|FINAL，使用本份交接。|
|同目录未带_交付的组合MP4|同一原始连续片的早期说明排版；历史保留，最终用简化说明交付版。|
|D:/SeaOriginalRuntime_20261120_1524|27秒中断片，已被本轮完整实机替代，保留原始失败记录。|
|D:/SeaEntryRuntime_20261120_1412|旧50秒默认入口方案，用户扩大需求后仅历史，不用作新需求验收。|
|D:/SeaCombinedRuntime_20261120_1550|首次离线staging删除已不存在3行失败，主仓未写入；保留。|
|D:/SeaEntryOriginal_20261120|编译冻结；最终master-v2/df-v3，df-v2是旧tree历史，不引用其成功结果。|

本任务产物与编译均写D，文档写C；没有E盘渲染/导出目录或清理动作。不自行删除/搬迁任何历史文件。
'''
(R/'FINAL_接管说明.md').write_text(text,encoding='utf-8')
summary='> **最终平台状态**：master入口!5953和资源!5944已由liyinghe分别于15:44/15:46合入；本窗口未执行合并。df !5954/!5941为正式审查，!5954新版机器人已重触发，暂不拿旧报告作新版本结论。完整75秒录屏与逐字节还原已交leader，GUI finish/complete通过。详细决策、换皮边界和FINAL/历史产物见 [FINAL接管说明]('+str(R/'FINAL_接管说明.md')+')。\n\n'
for p in [R/'README.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:
    p.write_text(summary+p.read_text(encoding='utf-8'),encoding='utf-8')
memory=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');raw=memory.read_bytes();s=raw.decode('utf-8');lines=s.splitlines(keepends=True);key='../KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/'
entry='- [海域藏品原页选黑五 FINAL 11-20](../KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/FINAL_接管说明.md)：覆盖本案旧只读/2文件/27秒状态。用户手验OK，最终4C#传KeepOriginalUI保海域原书架/原详情，黑五真实数据/卡包/回收币跟随；独立106113仍Festival→Handbook，17行资源绑定与master旧3行删除原子MR。组合74.9秒26步全链实机：黑五6章/首二卡/末章首卡、独立页签→手册普通黑金首二卡、海域重进、卡包回收均过；QA32693数量0，未验已拥有态/交易/HUD组入口。6文件/HEAD/index/status/偏好/GameBoot和原MVID93900a16逐字节还原，owner交leader、GUI complete。master!5953/c24fd61及资源!5944/4245483已由liyinghe合；df!5954/8648298与!5941待leader审，5954新版AI重触发，不能认旧报告。FINAL=D:/SeaCombinedRuntime_20261120_1555；旧视频/失败staging保留，不删不挪。方法归KB/方法论/活动程序开发/X3客户端GUI知识.md。\n'
out=[];inserted=False
for line in lines:
    if key in line:
        if not inserted:out.append(entry);inserted=True
    else:out.append(line)
if not inserted:out.append('\n'+entry)
assert memory.read_bytes()==raw,'memory changed concurrently; reread instead of overwriting'
(R/'memory-before-final.bin').write_bytes(raw);memory.write_bytes(''.join(out).encode('utf-8'));print('FINAL decisions, copy/swap boundary, artifact directory and compact memory index saved')
