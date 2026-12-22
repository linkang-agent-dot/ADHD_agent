from pathlib import Path
from datetime import datetime
import json,shutil,subprocess
root=Path(__file__).parent;run=root/'runtime'
case=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120')
restore=json.loads((run/'最终还原回执.json').read_text(encoding='utf-8'));assert all(restore['checks'].values())
gui=json.loads((root/'gui-evidence.json').read_text(encoding='utf-8'));assert gui['recording']['reviewed']
video=json.loads((run/'video-review-v2.json').read_text(encoding='utf-8'));assert video['reviewed'] and video['full_decode_exit']==0
mr=json.loads((root/'mr-readback.json').read_text(encoding='utf-8'))
ctx=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']
commits={}
for name,c in ctx.items():
    evidence=root/name if name=='df' else root/'master-refresh-1933/master'
    receipt=json.loads((evidence/'push-receipt.json').read_text(encoding='utf-8'))
    current=subprocess.check_output(['git','-C',c['worktree'],'rev-parse','HEAD']).decode().strip()
    assert current==receipt['local_sha']==receipt['ls_remote_sha']==mr[str(c['mr']['iid'])]['sha']
    assert not mr[str(c['mr']['iid'])]['has_conflicts']
    commits[name]=current
stamp=datetime.now().strftime('%H%M%S')
for name in ['README.md','CURRENT_TASK.md']:
    shutil.copyfile(case/name,root/('入口历史_'+stamp+'_'+name))
steps=json.loads((run/'recording-timeline-v2.json').read_text(encoding='utf-8'))['steps']
lines='\n'.join(f"| {s['t']:.1f}秒 | {s['state']} |" for s in steps)
body=f'''# 黑五集卡册续册：合流交付与验收入口

受众关心：两条MR能否继续审、同事修复是否保住、实机证据及共享环境是否已交回。

**两条正常双父合流commit已推回原源分支，MR冲突清除；导表0、双端0错、各30/30测试、双向零丢行。合流交叉点实机通过，Unity已还原交回leader。仍为Draft，全部正式续册开关0，本窗未合MR、未部署或启用。**

| 目标 | MR | 源commit |
|---|---|---|
| dev_festival | [!5948](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948) | `{commits['df']}` |
| master | [!5957](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5957) | `{commits['master']}` |

[离线审计与实机总目录](D:/X3PrestigeMerge_Handbook_20261120/README.md)；[最新连续视频](D:/X3PrestigeMerge_Handbook_20261120/runtime/集卡册续册_合流交叉点补验_阶段标注版.mp4)；[实机逐项回执](D:/X3PrestigeMerge_Handbook_20261120/runtime/合流实机回执.json)；[最终还原回执](D:/X3PrestigeMerge_Handbook_20261120/runtime/最终还原回执.json)。

## 已定规则与骨架

11-20用户定：总3轮含首轮；首发黑五1081002 / 入口AO106113；R2=R3同2R养成资源，无任何外显。页奖合计酒4/信物2/券4；整本资源蓝64/紫26/橙18/1h加速4。每种卡扣1，余卡、自选券、未开包及回收币保留；不延长限时物品期限；首次/BP/已领荣誉不重置。正式所有PrestigeOpen=0，MaxRounds=3。

配置Book尾列Open/MaxRounds/BookRewards，Group尾列RewardsFollowExtra；六页826182—826187，册奖826188，两续轮同值。轮次/历史/截止仅DB，旧档R1；登录不自动续册，须新客户端主动确认且带expectedRound，现役同星独立抽不变。网络proto/MESSAGE_VERSION未修改。服务端过期恢复已领true是保防重，AI误报澄清仍见[原证据回复](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_903536)。

## 合流保真与新证据

分别真3-way吸收固定目标df249ce08c39c / master544216904a0；master在验收期间继续推进后，再真3-way吸收1cf97a72aa8。未cherry-pick、未批量选边。17行prefab绑定与目标一致去重，旧OnLoad3行没有恢复。海域Entrance/CardGroupItem原样保留，UICardBook样式仍走KeepOriginalUI；只叠按轮次页奖。手册仅叠当轮章奖预览。后一次追加合流的6个被测UI文件及卡册模块源码均无变化，见master-refresh-1933/gui-source-retained.json；不重占Unity。

两WT官方ExportTable均exit0；客户端/服务端0错；各30/30测试；首轮8/5张表及master追加合流的变更表双向零丢行、值错0，两方向未改行按精确merge对象审计真变0，16语种逐key保留、末行空覆盖0。静态pre-push无冲突，新ID撞号0；全局扫描452处为3张未改表的存量，已与目标blob逐字节对照，本次新增0。master最新导表/编译/测试与审计日志在master-refresh-1933/master，原master目录保留第一次合流证据。

本次新QA32840 / 候选MVID `{restore['tested_mvid']}`：原书架实际章节点击→真实首轮领奖→原生确认续R2；普通背景Album_bg_Normal02保留，首章页奖826155→826182，第三章826184券1+酒2；首卡5→4，首次54/BP0不变；手册9格监听正常、首格实际打开详情x4，原生章奖弹窗Data.rewardID=826182。实际25文件叠加，6个UI源码/prefab与交付源码一致；精确被测源码已冻结，主仓还原后不借旧截图证明新版本。

视频626.633秒，10785连续原帧/实采17.2fps，输出H264/2000×1740/30fps，整片解码0，最终画面与说明自验通过，GUI finish/complete通过。阶段时间点见D盘入口。

## 还原与未核范围

本轮9748项原始备份，已还原133个现有文件、8个临时新增文件保留D；原代码Game/Map重编0，重编改写17项再次恢复；全量字节复核通过。原MVID `{restore['original_mvid']}` 恢复，HEAD/index/status、Boot和8016项偏好精确，Game/Map原命令/cwd已重启，Center原PID未动，owner=leader。QA32840测试档保留，不复用它作原始新号。

合流片只补R1→R2和交叉界面；完整R2/R3同奖、重放、重连和关闭开关的数据流程见[前一轮完整录像与回执](D:/X3PrestigeCarryoverRuntime_20261120/README.md)，本片没有重跑。前一轮关闭后册页曾被FTE遮挡，画面仍未核；老DLC二进制、已购BP与自然到期仍未新鲜实机验证。独立检疫开场在录前关闭，不把本片当新手引导完成验收。

## 上线与接管

两Draft由leader继续审，不自行合；服务端共享模型/配置须部署重启并配客户端DLC，先DLC覆盖再批准开服务端开关，不能只热更Hotfix。方案详见[开发方案](../续册开发方案_20261120.md)，[数值定案](../黑五续册2_3轮数值建议_20261120.md)，[精确资源映射](定案_1345/资源配置映射.json)。

换皮的骨：DB轮次、expectedRound防重、局部扣1、首次/BP保留与到期防重；皮：Book/AO/截止、六页和整本GID、轮数/数值/包装。换册先核卡/组不跨册共享。呈现逻辑与奖励逻辑分开保留，手册绑定用prefab最终引用，不恢复旧OnLoad兜底。

当前唯一入口是本README。合流前入口已逐字节归档到D盘“入口历史”文件；定案_1345、旧实机目录和旧合流_df_tip仅保留各自历史证据，不覆盖本轮回执。
'''
body=body.replace('静态pre-push无冲突，新ID撞号0','静态pre-push0硬阻塞；master一条空尾列软告警已逐格核实（19列值不变、仅补9空尾列），见master-refresh-1933/master/structure-warning-classification.json；新ID撞号0')
(case/'README.md').write_text(body,encoding='utf-8')
(case/'CURRENT_TASK.md').write_text(f'''# 当前接管点：合流已推，Unity已还原交回

唯一入口：[README](README.md)。df `{commits['df']}` / master `{commits['master']}`，原Draft !5948/!5957冲突清除，未自行合入部署，正式开关0。

本次新QA32840完成R1→R2与原书架/手册交叉点，626秒连续片、最终解码0及GUI门禁通过。所有未重跑/未实机范围在README列明。

共享Unity最终还原9项true、原MVID恢复、9748项字节/HEAD/index/status/8016偏好精确，GameMap原命令重启，Center不动，owner=leader；不要继续操作共享环境。证据 D:/X3PrestigeMerge_Handbook_20261120。

下一步由leader审两Draft并安排部署/DLC/启用；本窗不自行合MR。媒体圣诞v2仍归新D窗，不要重开那单。
''',encoding='utf-8')
(root/'README.md').write_text(f'''# 续册与已合手册/海域修复：合流验收

**已推两原分支、冲突清除；导表0、双端0错、各30测试全过、双向零丢行。合流交叉点实机通过，Unity已还原交回。正式开关仍0，两MR仍由leader审，本窗未合入部署。**

完整接管说明：[KB现役入口]({(case/'README.md').as_posix()})。

- df `{commits['df']}` / !5948；master `{commits['master']}` / !5957。
- 各分支目录含stage/commit/push回执、pre-push、threeway、value、loss、i18n、未改行核对、双端编译和30测试日志。candidate对象仅供提交前校验，真实commit树相同且正常双父。
- 全局组键扫描452处均在3张与目标blob一致的未改表，本次新增0（group-key-baseline.json）。
- [最终连续视频](runtime/集卡册续册_合流交叉点补验_阶段标注版.mp4) / [视频自验](runtime/video-review-v2.json) / [GUI台账](gui-evidence.json)。
- [实机回执](runtime/合流实机回执.json) / [被测源码](runtime/tested-source-fingerprints.json) / [最终还原回执](runtime/最终还原回执.json)。

## 视频时间点

| 时间 | 步骤 |
|---|---|
{lines}

## 验证边界

本次只补R1→R2与合流界面；R3、防重、重连、关开关完整流程引用前一轮独立录像和本轮30测试，本片不冒称重跑。旧DLC实包、已购BP、自然到期未新实机；前一轮关开关后册页画面仍有FTE未核。原帧、原始片、第一版合成片、备份和过程脚本均保留，只有临时叠加文件按授权从主仓保留到D。
''',encoding='utf-8')
j=json.loads((run/'合流实机回执.json').read_text(encoding='utf-8'));j['main_restoration_pending']=False;j['restoration_receipt']=str(run/'最终还原回执.json');(run/'合流实机回执.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
print('Current KB entries and D artifact README updated; old entries preserved; all claims gated by actual receipts')
