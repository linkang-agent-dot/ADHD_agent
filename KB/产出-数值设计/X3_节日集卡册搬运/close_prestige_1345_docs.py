from pathlib import Path
import os,sys,json,subprocess,hashlib,winreg
from datetime import datetime
root=Path(__file__).parent;case=root/'续册开发_20261120';out=case/'定案_1345'
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
mrs={}
for label,iid in [('df',5948),('master',5957)]:
    m=gitlab_mr._req('GET',gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid))
    mrs[label]={k:m.get(k) for k in ['iid','web_url','source_branch','target_branch','sha','state','draft','has_conflicts','detailed_merge_status','merge_commit_sha','merged_at']}
    assert m['state']=='opened' and m['draft'] and not m.get('merged_at')
    w=Path(r'D:\X3Worktrees')/('cardbook-prestige-20261120' if label=='df' else 'cardbook-prestige-master-20261120')
    local=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
    remote=subprocess.check_output(['git','-C',str(w),'ls-remote','--heads','origin','refs/heads/'+m['source_branch']],text=True).split()[0]
    assert local==remote==m['sha'],(label,local,remote,m['sha'])
    mrs[label]['remote_sha_exact']=True
(out/'MR与远端核实.json').write_text(json.dumps({'at':datetime.now().isoformat(),'mrs':mrs,'push_verify_hook':'Automatic PUSH-VERIFY could not locate repo; manual ls-remote exact SHA verification performed'},ensure_ascii=False,indent=2),encoding='utf-8')
df=mrs['df'];master=mrs['master']
readme=f'''# 集卡册续册：现役开发交付入口（11-20定案）

受众关心：已配什么、代码在哪里、哪些验证能信、上线还差什么。

**数值与余卡实现已提交双Draft；全部正式开关仍0，没有合入、部署或启用。新版GUI实机仍待共享Unity交接，df目标更新产生冲突、等待手册修复合入通知后一次合流。**

- df [!5948]({df['web_url']})：`{df['sha']}`，WT `D:/X3Worktrees/cardbook-prestige-20261120`；GitLab现查conflicts={df['has_conflicts']}。
- master [!5957]({master['web_url']})：`{master['sha']}`，WT `D:/X3Worktrees/cardbook-prestige-master-20261120`；GitLab现查conflicts={master['has_conflicts']}。
- 两支手工ls-remote与本地/平台source SHA精确一致。自动PUSH-VERIFY未定位仓库，已用此机器验证补证。[MR回读与远端回执](定案_1345/MR与远端核实.json)。
- [玩家方案MD](../续册开发方案_20261120.md) / [单文件HTML](../续册开发方案_20261120.html)；[数值定案](../黑五续册2_3轮数值建议_20261120.md)。

## 已定规则与配置

总3轮含首轮，首发黑五1081002 / 入口AO106113。第2、3轮完全相同：酒4/信物2/蓝64/紫26/橙18/1小时加速4，自选券独立4。**用户本会话确认：本轮不做新家具，整本只资源；续轮没有铭牌82050或首轮家具151110。** 旧家具候选任务已被替代，审计草稿仅历史。

页奖合计酒4/信物2/券4，六页R2 RewardsFollow=826182～826187，R3 RewardsFollowExtra[0]逐页相同；册奖资源826188（蓝64/紫26/橙18/加速4），Book.PrestigeBookRewards=[826188,826188]。总量只发一遍，三轮免费资源5R+新发自选券12，BP与首轮外显各原次数。全部册PrestigeOpen=0/max3。

玩家确认续册每种卡扣1张，余卡直接计入下一轮，自选券、未开包、已有回收币保留（每种扣1已按推荐执行，可调）。页奖/当前册奖状态重开；已领荣誉、单卡首次和BP已领集合不重置，不影响他册，不因清册再给币。拥有3套的玩家可连续完成3轮，原限时物品期限不延长。

## 代码骨架与兼容

配置Book尾列Open/MaxRounds/BookRewards，Group尾列RewardsFollowExtra；配置协议仅尾追加，网络proto/MESSAGE_VERSION不变。轮次/历史/期限仅DB，旧档=R1；复用原消息互斥负值语义，续册带expectedRound，旧DLC不会主动发新请求、旧正值首轮领奖保持。登录不自动扣卡。

服务端活动开放/领完当前页册及首得和已购BP/上限/非跨册共享等全部检查后再每种扣1，缺卡或重复ID不会部分扣。CardBookPrestigeState、ShopCardGalleryMeta.Prestige/PrestigePeriod为主入口。沿Book.OpenReq AO106911现役截止清新增轮次、保首轮领奖防重，不扩大删除旧藏品。抽卡API保持现役同星独立抽。

客户端由服务端许可显示轮次/入口，16语种确认写明每种扣1、余卡保留。UICardBook/UICardBookFestival/UICardBookHandbook/CardMgr按当轮奖显示；资源走原ItemUnitView，家具才走3D。手册带最终17行prefab TriggerListener引用，撤旧3行OnLoad，不整文件覆盖同事。

## 本轮新证据

双支官方本人WT ExportTable exit0，客户端和服务端均0错，各30/30测试。新增测试覆盖1→0、5→4、余卡连开两次续轮、陈旧重放不多扣、缺卡/0张/重复ID原子拒绝；旧档/DTO/到期防重也在测试内。独立数值12/12、双WT底层46/46、0 blocker/0 warn。[离线回执与日志](定案_1345/离线验证回执.json) / [独立验收](定案_1345/数值独立验收.json) / [配置映射](定案_1345/资源配置映射.json) / [原值保真与阶段差异](定案_1345/配置增量核查.json)。

master无关导表输出570项已还原；均非C#源，导表原文件保留本人D盘输出，无删除。两WT本轮已提交内容无未提交修改；df仅原有prestige-export.log未跟踪保留。push全量i18n软告警2类（Text已有29处格式、AchievePack缺10个key，0硬阻塞），本次只改既有确认key及新续册key，相关告警源行未改；[告警回读](定案_1345/push_i18n告警.json)。

**GUI新规则未验**：共享归属current_owner=leader待分配但handoff_to=linkang-a6，已异步核交接，未接管。新版确认、余卡进度、正式四资源奖排版还需连续实机补录；[本轮GUI台账](定案_1345/gui-evidence.json)只登记已做排查/编译，未finish，不冒称GUI完成。本轮没有写主仓、没有改本地服/Unity，亦不拿旧还原回执充作新还原证据。

旧592秒三轮录屏与99秒资源展示属于“全部副本清零”旧版本，保留[历史实机目录](实机验收/README.md)，不能证明本轮余卡规则。旧DLC实包、实购BP、快进到期、真实ROI/库存毕业人数仍未核。

## 外部待办与下一步

1. leader确认共享Unity仍可分给本窗口，登记新基线后最小叠加，补录每种1/多份卡、券库存、R2/R3/上限/重放重连和正式资源显示，最后逐字节还原归还。
2. df刚入星辉礼堡a176f65/2e0d029，目标变更与本分支Text/Reward/i18n缓存/MD5相交，GitLab报冲突；!5941仍opened。遵11:28等手册合入通知后统一逐文件/TSV逐字段合流并重导表，不盲rebase/cherry-pick TSV。[目标增量](定案_1345/df目标增量.json)。
3. 两Draft继续审，不自行合入。服务端共享模型/配置类需要部署重启，Hotfix单独不足；客户端DLC。先关闭部署+DLC覆盖，再批准服务端开关。

## 换皮／冷启动接管

骨：DBOnly轮次、负值请求与expectedRound、局部扣1/余卡结转、到期防重、客户端许可/确认/当轮奖。
皮：Book/AO/原截止时间、六页及整本GID、轮数、奖励数量与投放包装。每次换册先核卡/组不跨册共享；不猜外显价格、不连乘倍率、不重置首次/BP。
本README与定案_1345为现役；旧版_*.md、offline-evidence.json、最终交付回执_20261120.json和旧实机目录是历史阶段，不作当前新规则证据。主仓旧还原9721项证明仅归旧实机阶段。
'''
(case/'README.md').write_text(readme,encoding='utf-8')
(case/'CURRENT_TASK.md').write_text(f'''# 当前接管点：双Draft已推，新GUI与df合流待外部条件

唯一现役入口README.md，定案/新证据在定案_1345。
用户已定3轮、R2=R3同2R、余卡/券保留；本轮取消新家具、册奖只资源。全开关0。
df!5948={df['sha']} / master!5957={master['sha']}，远端精确一致，均Draft未合。
双支官方导表exit0、客户端/服务端0错，各30/30，独立数值12/12、底层46/46。
新版GUI未验，旧扣全副本视频不作新规则证据；本轮GUI台账尚未finish。等已呈现的共享Unity交接回复，再按新目录登记/最小叠加/录屏/逐字节还原，不覆盖旧备份。
df GitLabconflicts={df['has_conflicts']}，因目标星辉礼堡更新与Text/Reward/i18n/MD5相交；!5941仍opened，按11:28等待合入通知再统一合流。masterconflicts={master['has_conflicts']}。
已完成允许推送，不再问master推送许可；不部署、不合入、不开关。
两WT提交内容干净，df旧日志不删。家具候选任务已取消，别继续找图或提美需。
''',encoding='utf-8')
p=root/'续册开发方案_20261120.md';s=p.read_text(encoding='utf-8')
s+='\n当前送审：[df Draft !5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948) / [master Draft !5957](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957)，已手工核远端SHA。两支各30测试、双端0错和导表exit0；新GUI待交接，df目标更新冲突待手册合入通知后统一合流。均未部署启用。\n'
assert '!5957' not in p.read_text(encoding='utf-8');p.write_text(s,encoding='utf-8')
print(json.dumps(mrs,ensure_ascii=False,indent=2))
