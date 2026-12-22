from pathlib import Path
import json
root=Path(__file__).parent;case=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120')
backup=root/'entry-before-ready';backup.mkdir(exist_ok=True)
for p in [case/'README.md',case/'CURRENT_TASK.md',root.parent/'README.md']:
    dest=backup/(('KB_' if p.parent==case else 'D_')+p.name)
    assert not dest.exists();dest.write_bytes(p.read_bytes())
video='集卡册续册_三轮与关闭开关_连续实机_边界标注版.mp4'
text=f'''# 黑五集卡册续册：待审交接入口

受众关心：功能是否已验、两个MR当前状态、上线还缺什么。

**实现与实机补验已完成；!5948/!5957已去Draft，当前SHA的AI重审进行中。共享Unity已逐字节还原交回。正式开关0，未合入、未部署、未启用。**

| 目标 | MR | 远端与本地已核一致的源commit | 接管 |
|---|---|---|---|
| dev_festival | [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948) | `2e99c69f7f71b89e23a44f5a667db2839e0c458d` | AI过后leader合 |
| master | [!5957](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957) | `b6cc08d5580a1eada3bc7b3890c3e62527b6d3d7` | reviewer已指定zhangli(ID1518) |

AI状态：新占位[904305](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_904305) / [904306](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957#note_904306)，通过官方MR关闭再重开事件触发，源commit不变。要看同一note的编辑结果，不能沿用旧报告或只数新评论。机审未出结论前不称审过。

## 已定玩法与实现

黑五册1081002，总3轮含首轮；R2=R3同2R养成，无任何外显。六页合计酒4/信物2/自选券4；整本蓝64/紫26/橙18/1h加速4。六页GID826182～826187，整本826188。所有正式PrestigeOpen=0、最大轮数3。

主动确认后每种卡扣1，余卡结转；券/回收币/未开包保留，原限时券不延长。首次卡奖、BP、荣誉不重置。无轮次旧档=R1，已集齐玩家不自动清档。DB轮次/历史/截止新增，旧网络proto、旧字段号、MESSAGE_VERSION不变，复用现有互斥负值编码加expectedRound；旧客户端不发续册语义就不会扣卡。同星独立抽原API保持。

过期沿原AO106911/OpenReq截止清新增轮次，恢复首轮已领防重；AO106113为页签入口。服务端持久化canReward=true是已领，客户端DTO临时取反，不能按客户端含义把过期true改false。旧AI误报证据[903536](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_903536)。

## 新鲜验证与视频

[本轮连续实机MP4]({root.as_posix()}/{video})；[逐项数据与视频台账]({root.as_posix()}/README.md)；[最终还原回执]({root.as_posix()}/最终还原回执.json)。新QA32842，本地3080；MVID c3bf312a-7ed9-4e29-a778-86016212f163，25文件最小叠加，六个UI/prefab与交付源码一致。

实际R1→R2→R3：首卡5→4→3、其他每卡扣1；R2/R3七项真实净增完全一致；首次54/BP0、原券/币/未开包保留；确认原文与四资源/1h×4完整可读；第3轮不出现第4轮入口，重放请求无多发/多扣。本地开关1→0后服务端/客户端回读0，已续R3档和已领奖保留，册页无遮挡、无续册入口，重放仍无副作用。

358.167秒、7938连续原帧/22.2fps，左游戏右步骤，最终边界标注版自看及全片解码0；GUI finish/complete通过。22.9秒确认、46.3秒R2四资源、64.2秒R2到账、103.8秒续R3、105.5秒R3四资源、125秒R3到账、130秒上限、188秒关闭后存档、323.1秒无遮挡关闭页。233.7～323.1秒附加换号尝试复用同号且出现独立检疫开场，橙色标“不计验收”；不拿它当首轮关闭态新号通过。

首轮关闭态数据/实际断线重连引用[前轮同核心源码完整证据](D:/X3PrestigeCarryoverRuntime_20261120/README.md)，本片没有新跑；旧DLC二进制、已购BP、自然到期仍未新鲜实机。另保留[原书架/手册626秒合流回归](D:/X3PrestigeMerge_Handbook_20261120/runtime/集卡册续册_合流交叉点补验_阶段标注版.mp4)，普通背景与RewardsFollow共存、首卡详情和章奖绑定通过。

## 合流、离线检查与还原

两分支真3-way吸收df249ce08c与master1cf97a72；最终17行手册prefab绑定保留，旧OnLoad3行未恢复，海域KeepOriginalUI保留。两WT官方ExportTable exit0、客户端/服务端0错、各30/30测试、双向零丢行/值错0/未改行真变0/16语种无丢key。master四条目标新文案仅补9空尾列的软告警已逐格核实；全局452组键存量与目标blob相同，新增0。日志在D总目录df及master-refresh-1933/master。

20:46复查master已推进d479c051（英雄俱乐部预览按需下载+主城造型，94文件），与本功能变更路径交集0；两MR仍mergeable。未声称这94文件已并入源分支，也未为无交叉内容重跑全部导表；[目标增量证明]({root.as_posix()}/latest-master-target-delta.json)。

共享主仓9748项字节、HEAD/index/status、8016偏好、Boot和原MVID93900a16全部恢复；133个现有文件还原，8个临时新增叠加文件保留D。Game/Map恢复原DLL并按原cmd/cwd重启、Center未动；最终九项true，owner=leader。Unity 已还原交回。

## 发布和换册接管

当前精确SHA生效检查=**服务端部署重启 × 客户端DLC**。新增配置列及CSShared模型进入服务端主程序集，不能只热更Hotfix；网络消息版本未变。开关0状态部署→DLC覆盖并核验→用户另批服务端开关/服范围。df由leader合、master由zhangli审/合，本窗不自行合入部署。

换册骨架：DB轮次+expectedRound防重、局部扣1、首次/BP保留、到期防重；换皮字段：Book/AO/截止、六页与整本GID、轮数/数值/包装。先核卡/组不跨册共享；表现KeepOriginalUI与奖励轮次分开，手册使用prefab最终引用。详见[开发方案](../续册开发方案_20261120.md)、[数值定案](../黑五续册2_3轮数值建议_20261120.md)、[资源映射](定案_1345/资源配置映射.json)。

本README为唯一入口；旧录屏/旧“扣全副本”阶段只留历史，不能顶替当前余卡规则证据。旧入口已保留到本轮entry-before-ready。
'''
(case/'README.md').write_text(text,encoding='utf-8')
(case/'CURRENT_TASK.md').write_text('''# 当前接管点：Ready，等当前SHA AI重审

唯一入口README.md。df !5948 =2e99c69f7f71b89e23a44f5a667db2839e0c458d；master !5957 =b6cc08d5580a1eada3bc7b3890c3e62527b6d3d7，已去Draft，reviewer=zhangli。AI占位904305/904306进行中，要读同note原地编辑。

新QA32842三轮同奖/余卡/确认/四资源/关闭页补验、连续片358秒、GUI complete通过。共享Unity九项true逐字节还原交回leader，不再操作。正式开关0，未合入部署。

下一步：等AI原note结论，真问题自查修复，误报用源码/测试证据回复；df交leader合，master交zhangli。生产开关和服务器范围待leader问用户。本窗不合MR。
''',encoding='utf-8')
short=f'''# Ready前实机补验

受众关心：三轮养成与关闭开关是否实测、录像边界、共享环境是否恢复。

新QA32842/MVID c3bf312a，R1→R2→R3真实领奖，两续轮同2R养成无外显；余卡5→4→3，券/币/未开包/首次与BP保留。实际重放无多发，第3轮封顶。客户端和服务端本地开关1→0后已有R3档、奖励和限时券不变，无入口，关闭页无遮挡。

- [最终连续录像]({video})：358.167秒/7938连续原帧22.2fps；自看+全片解码0。
- [视频自验](video-review-v2.json)、[分步时间点](recording-timeline-v2.json)、[GUI台账](gui-evidence.json)。
- [R2净增](r2-reward-delta.json)、[R3净增](r3-reward-delta.json)、[关闭后状态](off-r3-after.json)、[服务端开关回读](server-book-off-dump.log)。
- [源指纹](tested-source-fingerprints.json)和录前overlay为实际被测源；tested-source是录后归档副本，不借其mtime当录前文件。
- [最终还原](最终还原回执.json)：9748文件/8016偏好/原MVID/HEAD/index/status等九项true，Game/Map原cmd重启，Center未动，owner=leader。
- [Ready回执](ready-receipt.json)、[AI重触](ai-retrigger-receipt.json)、[AI当前状态](ai-current-state.json)、[最新目标无交集证明](latest-master-target-delta.json)。

边界：233.7～323.1秒换号尝试仍复用QA32842，检疫开场明确橙色不计验收。首轮关闭态与重连引用前轮证据；旧DLC实包/已购BP/自然到期不冒称新验。领奖时同cfg/到期的旧11券+新4券聚为15，原断言误把“保留”写成数量完全相等；已用原始前后数据核实净增4、旧键非递减，不重发领奖请求。

原帧、原始片、首版视频、备份与过程全部保留。后续不再触共享环境。
'''
(root/'README.md').write_text(short,encoding='utf-8')
(root.parent/'README.md').write_text(f'''# 黑五续册交付

已去Draft，df !5948 / master !5957当前SHA AI重审进行中；master reviewer=zhangli。未合MR、未部署，正式开关0。

[唯一KB入口]({(case/'README.md').as_posix()})；[最新连续实机与还原](ready-runtime-2010/README.md)。

df2e99/masterb6cc合流离线检查完成：WT导表0、双端0错、各30测试全过、双向零丢行。master后续94文件与本功能路径无交集，MR仍可合。

上轮原书架/手册合流实机在runtime；本轮三轮同奖/余卡/确认/四资源/关闭页在ready-runtime-2010。两轮共享Unity均有独立新基线及最终九项true还原回执。
''',encoding='utf-8')
print('KB unique entry, current task and D readmes updated; earlier entries backed up')
