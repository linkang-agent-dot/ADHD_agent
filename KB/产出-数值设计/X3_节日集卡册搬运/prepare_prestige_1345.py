import json, shutil
from pathlib import Path
from datetime import datetime
root=Path(__file__).parent
case=root/'续册开发_20261120'
out=case/'定案_1345'
for name in ['CURRENT_TASK.md','README.md']:
    dest=out/('旧版_'+name)
    if not dest.exists():shutil.copyfile(case/name,dest)
for name in ['续册开发方案_20261120.md','续册开发方案_20261120.html','黑五续册2_3轮数值建议_20261120.md']:
    dest=out/('旧版_'+name)
    if not dest.exists():shutil.copyfile(root/name,dest)
(case/'CURRENT_TASK.md').write_text('''# 当前接管点：11-20 13:45 用户定案落实中

用户已定：总3轮；R2=R3=原A2档（2R），各轮酒4/信物2/蓝64/紫26/橙18/1小时加速4，自选券另4。
整本奖去掉82050铭牌、不重发151110首轮家具；新增家具待用户从候选挑。重复卡/自选券保留。
切换轮次推荐每种卡扣1张，余卡计入下一轮；已按推荐执行，可调。单卡首次及BP不重领。
master源分支feature/cardbook-prestige-master-20261120已获准push，只开Draft、不合入。df Draft !5948续用。
正式开关保持0、max3；家具未定之前册奖绑定保持[]，拒绝开启不完整续轮。
资源沿用原建议分配：页奖酒4/信物2/券4；整本蓝64/紫26/橙18/加速4，不把总量重复再发一遍。

本轮目录：定案_1345。13:23以前24测试/两条实机视频/GUI台账属于旧“消耗全部副本”版本，保留历史，不能作本轮保留余卡的通过证据。
共享Unity原owner为leader待分配，但handoff_to=linkang-a6；实机前须确认未被占用。先完成双支代码/数值/本地导表与独立核验。
''',encoding='utf-8')
old=json.loads((case/'inspection.json').read_text(encoding='utf-8'))
work=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
old['targets']=[str(work/'gdconfig/tsv/i18n/Text__Text.tsv'),str(work/'client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs')]
old['references'].append(str(case/'实机验收/README.md'))
old['nodes'].append({'path':'UICardBookFestival/Prestige confirmation via UIMessageBox',
 'parent_chain':['UICardBookFestival','UIMessageBox'], 'layout_owner':'Existing UIMessageBox text layout, no RectTransform or prefab changes',
 'layout':{'change':'Localization value only; no geometry changes','existing_key':'TXT_CardBook_Prestige_Confirm'},
 'binding_review':'UICardBookFestival existing prestige click resolves localization key, response CardNtf Num updates collection; state transition now subtracts 1 and preserves duplicates. Old confirm text falsely says all copies consumed; update all existing locales.'})
(out/'inspection.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=json.loads((out/'gui-evidence.json').read_text(encoding='utf-8'))
manifest['inspection']=str(out/'inspection.json')
manifest['recording_required']=True
(out/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(out)
