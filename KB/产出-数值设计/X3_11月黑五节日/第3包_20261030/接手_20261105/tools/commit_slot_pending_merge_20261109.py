from pathlib import Path
import json,subprocess,os,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],env=env)
meta=json.loads((O/'开工基点.json').read_text(encoding='utf-8'));audit=json.loads((O/'旧合流_静态审计候选.json').read_text(encoding='utf-8'))
assert audit['official_static_exit']==0
current_tree=git('write-tree').decode().strip()
assert set(git('diff','--name-only',audit['tree'],current_tree).decode().splitlines()) <= {'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs','client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab'}, 'Source changed after static audit beyond isolated title GUID migration'
assert git('branch','--show-current').strip()==b'feature/bf-slot-v1-df-20261105';assert git('rev-parse','HEAD').decode().strip()==meta['HEAD'];assert git('rev-parse','MERGE_HEAD').decode().strip()==meta['pending_merge']
output=Path('D:/X3Export/slot-df-20261105/mr5230_merge_3cc_20261109/official_export/ProtoGen');assert (output/'ActvSlotMachine.bytes').is_file() and (output/'AllTableDataMd5.txt').is_file()
export={'tool_session':41044,'observed_exit_code':0,'InputPath':str(W/'gdconfig/tsv'),'output':str(output),'observed_signatures':['protoc 编译成功','generate localization bytes success.','MD5 values generated and written to file.'],'warnings':'unused proto imports; sparse checkout skipped HeroSkin-Club optional material validation; MemorialCard DK source is own WT'}
(O/'旧合流_ExportTable回执.json').write_text(json.dumps(export,ensure_ascii=False,indent=2),encoding='utf-8')
oldmsg=Path(git('rev-parse','--path-format=absolute','--git-path','MERGE_MSG').decode().strip()).read_text(encoding='utf-8');(O/'旧MERGE_MSG_原像.txt').write_text(oldmsg,encoding='utf-8')
msg='''Merge dev_festival 3cc61def0df into feature/bf-slot-v1-df-20261105

X3NEW-3791 保留双方正交变更，完成507/508和协议集成，纳入已实机验证v5界面。

冲突裁决：
- gdconfig/tsv/ActvOnline__ActvOnline.tsv：100652白名单保留双方删除并追加本期8包；slot迁507/508，服务器团购505保持。
- gdconfig/tsv/Item__Item.tsv：1230.ObtainID融合101914与slot965208。
- client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs、gdconfig/Tools/table_exporter/def/actvonline_def.py：保团购505与slot507/508。
- gdconfig/Tools/table_exporter/PostProcessData.py：保双方import与TimeCycle豁免。
- client/Assets/TFWConfig/Protobuf/activity.proto、gift.proto、msgid.def：保目标活动字段81/礼包字段15；slot82、coupon16；协议2655由官方生成。
- client/Assets/Editor/Config/DisplayKey/Display_Activity.asset、client/Assets/Res/Config/DisplayKey/Path_Activity.asset：双边DK并集。
- AutoScan、协议生成物与Config：按已整合源码/官方生成结果，保双方功能。

验证：L1双向丢行35表零丢；Reward按组136本期/15目标无双改；官方静态硬拦0。
Text宽行软警告24条为父版本并集，逐记录无新内容/无计数增加，见Text结构告警_父版本溯源.json。
本轮完整ExportTable exit0，protoc/i18n/MD5三签名齐。v5九项实机及七段连续录屏已交leader；不是合入或部署。
本次只完成在途旧目标合流；接着合最新dev_festival并独立摘除多倍券代码，WIP不合目标。
'''
message=O/'旧合流_commit_message.txt';message.write_text(msg,encoding='utf-8')
p=subprocess.run(['git','-C',str(W),'commit','-F',str(message)],env=env,capture_output=True);(O/'旧合流_commit.log').write_bytes(p.stdout+p.stderr);assert p.returncode==0,(p.stdout+p.stderr).decode('utf-8','replace')[-3000:]
sha=git('rev-parse','HEAD').decode().strip();parents=git('show','-s','--format=%P',sha).decode().split();assert parents==[meta['HEAD'],meta['pending_merge']]
(O/'旧合流_实际提交.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'commit':sha,'parents':parents,'tree':git('rev-parse','HEAD^{tree}').decode().strip()},ensure_ascii=False,indent=2),encoding='utf-8');print('ACTUAL_MERGE_COMMIT',sha,flush=True)
