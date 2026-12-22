import json,subprocess
from pathlib import Path
R=Path(__file__).parent;repo=r'E:\x3p-wt-club-two-skins-df-20261119';src=R/'source';src.mkdir(exist_ok=True)
paths=['client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs','client/Assets/GameMainLogicEditor/AssetPostprocessor/CustomizeAssetPostprocessor.Texture.cs','client/Assets/Res/UI/Spirits/Club/images/mask/RoleF1036_103602_mask.png.meta','client/Assets/Res/Video/HeroClubVideo/RoleF1036_103602_idle_sbs.mp4.meta']
for p in paths:(src/Path(p).name).write_bytes(subprocess.check_output(['git','-C',repo,'show','HEAD:'+p]))
def oid(ref,p):return subprocess.check_output(['git','-C',repo,'rev-parse',ref+':'+p]).decode().strip()
code=paths[0];master=subprocess.check_output(['git','-C',repo,'rev-parse','origin/master']).decode().strip();df=subprocess.check_output(['git','-C',repo,'rev-parse','HEAD']).decode().strip();j={'df':df,'master':master,'runtime_path_code_identical':oid('HEAD',code)==oid('origin/master',code),'files_expected':40,'resource_only':True,'stage_gate':'先两支idle样片经leader确认，再批量余16支；不提前提交半套'}
(R/'merge_plan.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'master合入方案.md').write_text(f'''# 两款俱乐部基础资源 · master合入方案

交付目标：103603、101705各9支专用基础动作SBS和各自点击热区遮罩，俱乐部不再逐支回原皮；本次不做共饮/耳语/QTE。

当前隔离WT：`{repo}`，分支`fix/club-two-skins-df-20261119`；起点df `{df}`。master核对点 `{master}`。

1. 先各交idle样片和同英雄现役首帧并排图，待leader批准再批量余8支/款（合计余16支）。
2. 只新增`HeroClubVideo/RoleF1036_103603_{{动作}}_sbs.mp4`、`RoleF1017_101705_{{动作}}_sbs.mp4`，及`Spirits/Club/images/mask/RoleF1036_103603_mask.png`、`RoleF1017_101705_mask.png`；全部配独立GUID的.meta，合计40文件，LFS检查实际内容与pointer一致。
3. 现役加载代码`ResolveClubVideoPath`与`BuildMaskPath`在df/master对象一致（merge_plan.json），HeroSkin与互动行不改。目标目录已有按路径打包收集；最终须对新增清单复核，不只验工作区File.Exists。
4. 批量资源通过后在自己的df WT显式暂存这40文件，检查暂存清单、解码、透明/热区差分，再独立资源commit。其他在途/自动生成的.githooks文件不纳入、不还原。
5. 向最新df节日分支接入时先复核远端，若并发前进，保留独立资源commit再在本人WT重放并处理冲突；不得force，不碰dev。
6. master从最新origin/master新建独立稀疏WT和资源分支，将同一独立资源commit带入（本单无tsv，适用资源提交）。再跑40文件清单、LFS对象及路径收集核验，提master MR并附样片批准证据及离线加载日志。未经授权不把资源合入dev。

离线验证只证明资源索引/路径规则命中皮肤自己的文件、SBS可解码以及遮罩颜色热区有效。未操作共享Unity，正式AB与真机表现不冒称通过；需要运行时验收再向leader申请共享窗。
''',encoding='utf-8')
print(json.dumps(j,ensure_ascii=False))
