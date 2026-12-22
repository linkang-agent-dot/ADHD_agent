from datetime import datetime,timezone
import json
from pathlib import Path
import re
root=Path(__file__).parent;case=root/'续册开发_20261120'
receipt=json.loads((case/'最终交付回执_20261120.json').read_text(encoding='utf-8'))
text=f'''# 当前接管点：续册已开发验证，master待推送确认

时间：{datetime.now().isoformat()}。唯一现役入口：[README.md](README.md)；[最终机器回执](最终交付回执_20261120.json)。旧“未实机／max0／待做三轮”阶段已结束，不重复执行。

## 当前状态

- df `{receipt['heads']['df']}` 已推且ls-remote精确一致；默认关闭 Draft !5948，未合入。WT `D:/X3Worktrees/cardbook-prestige-20261120`；仅一个本人旧日志未跟踪，保留不删。
- master `{receipt['heads']['master']}`，基于最新现查277e60170f7，独立按文件/字段搬，WT `D:/X3Worktrees/cardbook-prestige-master-20261120`，工作区干净。旧b1fe稿保存在backup/cardbook-prestige-master-pre-refresh-20261120，不是当前稿。
- 两支官方本地导表exit0、双端编译0错、各24/24测试；原TSV单元格保真；同星独立抽API未改；三张GUI规范化文本两支一致。master merge-tree无冲突。
- 本地实机已完成三轮/真实确认清册/防重/真实重连/关闭开关；资源大图问题已用原ItemUnitView修正，并补验三页。见`实机验收/README.md`，两段连续MP4都完整解码exit0。GUI finish/complete已过。
- **共享环境已完整归还，不再操作**：9721文件0不一致、HEAD/暂存/status全同；原MVID93900a16回归；Play/编译/录制/refresh hold均False；17偏好和5Boot字段匹配，8016注册表值还原；原Game/Map起服，Center未动，旧号32693只读GM成功。owner已交leader(linkang-25)待分配；最终回执同目录。D私密备份/登录信息不进KB，不清理。

## 唯一审批阻点

09:52要求push前报leader确认目标；10:38明确只批准 `origin/feature/cardbook-prestige-20261120`。master目标已多次具体报审，但未收到确认。因此 **master尚未push、尚未建MR**。

具体可批准动作：push `origin/feature/cardbook-prestige-master-20261120`，head `{receipt['heads']['master']}`；再开 `→ master` 的默认关闭 Draft，描述文件 `master-mr-description.md`。完整待审差异=`master_待确认推送_完整差异.patch`。未合任何MR、未部署、未启用生产开关。

确认到达后：先读最新授权，核目标master是否前进及两边改动；本分支无发布过历史可用。若目标已前进，保留旧commit后按本案fresh-master脚本逐文件搬，**TSV不cherry-pick/不盲目rebase**。push只命名该feature分支，ls-remote对SHA；用已有`prestige_mr_cli_20261120.py`建Draft并回读。别重开df MR。!5941/!5944若先合目标，再核手册最终17行prefab引用、撤掉旧3行OnLoad，去重而不整文件覆盖。

## 已定与未定

- 已定：总3轮，含首轮；黑五册1081002首发，入口AO106113。截止沿现役OpenReq AO106911/CardBookUnlockService，不另写结束日。
- 正式表全部开关0/max3/后续册奖[]；R2页奖读RewardsFollow，R3起RewardsFollowExtra[round-3]，册奖PrestigeBookRewards[round-2]。缺奖励不得续册。
- 新轮次字段DBOnly，旧登录BSON不加字段；新查询=-bookId，确认续册带expectedRound；无网络proto/MESSAGE_VERSION变更。首次/BP不重领，不全局清他册，不在登录自动清册。
- 数值A2R/3R或B3R/5R待用户；独立checker11/13、0block，已修字段表述warn。券单独每轮4，总3轮新发12，不随资源倍率乘。真实ROI/库存毕业人数未核。
- 未运行旧DLC实包、实购BP、快进到期或正式多资源奖最终排版；旧档/旧DTO/到期防重有单测，不能冒称这些完整场景实测。

## 关键文件

- 玩家方案：`../续册开发方案_20261120.md`及同名HTML，最新截图新鲜渲染通过。
- 数值：`../黑五续册2_3轮数值建议_20261120.md`；`数值独立验收_20261120.json`。
- 原始运行与私密备份：`D:/X3PrestigeRuntime_20261120`；原片592秒，GUI补验99秒。
- 日志：最终机器回执`logs`字段；df最终客户端v5、master当前v3，别拿旧阶段A的max0/14测试`offline-evidence.json`替代。
- 派送报告：`C:/ADHD_agent/CodexDispatch/reports/01a1f1a8-9113-7120-acd3-c9bf2246cb81.md`。
'''
(case/'CURRENT_TASK.md').write_text(text,encoding='utf-8')
plan=root/'续册开发方案_20261120.md';content=plan.read_text(encoding='utf-8').replace('master 源分支准备中，push 仍待 leader 确认','master 源分支已就绪，push 仍待 leader 确认');plan.write_text(content,encoding='utf-8')
# Keep the shared owner's legacy snapshot keys consistent only if no later owner has taken it.
ownerpath=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json')
owner=json.loads(ownerpath.read_text(encoding='utf-8-sig'))
if owner.get('state')=='cardbook_prestige_restored_handed_to_leader' and owner.get('current_owner')=='leader(linkang-25) 待分配':
    owner['last_observed_editor']={'pid':45612,'project':'C:/x3-project/client','play':False,'http':21891,'tcp':6401,'qa_uid':0,'native_ready':True,'login_preferences_restored':True}
    owner['last_observed_editor_is_historical']=False
    ownerpath.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
checkpoint=Path(r'C:\ADHD_agent\CodexMemory\CLAUDE_REVIEW_CHECKPOINT.md')
value=checkpoint.read_text(encoding='utf-8-sig');value=re.sub(r'(?m)^last_reviewed_utc:.*$','last_reviewed_utc: 2026-11-20T03:13:01Z',value)
note='\n2026-11-20 cardbook Prestige: reviewed leader/AWM/skin-feedback increments; adopted only delivered 3-round/Black-Friday/push and shared-Unity grants. AWM remains no-worker-Editor, not used; unrelated skin facts not copied. Current project evidence and module decisions are KB/产出-数值设计/X3_节日集卡册搬运/README.md.\n'
if '2026-11-20 cardbook Prestige:' not in value:value+=note
checkpoint.write_text(value,encoding='utf-8')
memory=Path(r'C:\ADHD_agent\CodexMemory\MEMORY.md');value=memory.read_text(encoding='utf-8-sig')
line='- [集卡册续册受控开发与还原](../KB/产出-数值设计/X3_节日集卡册搬运/续册开发_20261120/README.md)：三轮骨架、DBOnly兼容、双支本地导表/24测试、连续桥录屏、精确还原；df Draft !5948，master push待leader确认。源分支SHA与实编译三方叠加SHA分开记录；项目事实在KB，不复制Claude memory。\n'
if line not in value:value=value.replace('## 工具与运行时\n','## 工具与运行时\n'+line,1)
memory.write_text(value,encoding='utf-8')
print('Current handoff/entry and memory checkpoint updated; no Unity operation.')
