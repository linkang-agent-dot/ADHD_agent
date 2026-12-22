import json
from pathlib import Path
import runtime_session4 as rs
R=Path(__file__).parent;S=R/'补充验收_1524';S.mkdir(exist_ok=True)
mfile=S/'gui-evidence.json';m=json.loads(mfile.read_text(encoding='utf-8'));base=json.loads((R/'gui-evidence.json').read_text(encoding='utf-8'));m.update(inspection=str(S/'inspection.json'),targets=base['targets'],build=base['build'],runtime=[],recording_required=True,runtime_status='只读链路与三点脚本准备完成；尚未接管B现场')
inspection=json.loads((R/'inspection.json').read_text(encoding='utf-8'));inspection['references'].append(str(R/'补充验收_1524指令.md'))
inspection['nodes'] += [
 {'path':'UICardBookEntrance/Content/ContTop/Bk/award/CD/ContBuild/BuildIcon','parent_chain':['UICardBookEntrance','Content','ContTop','Bk','award','CD','ContBuild'],'layout_owner':'Existing serialized TFWImage m_SkinImg; no layout mutation.','layout':{'binding':'Auto_UICardBookEntrance:40; Entrance:313 UIBubbleTip.ShowItemTips','expected_preview':'UISkinPreview.Data.cfgId matches current book reward; no UIItemInfo'},'binding_review':'Native existing pointer listener on m_SkinImg; close UISkinPreview through Root/BG/Close.'},
 {'path':'UICardBookEntrance/Content/BottomUI/Buttons/Btn2','parent_chain':['UICardBookEntrance','Content','BottomUI','Buttons'],'layout_owner':'Existing original bottom layout; no mutation.','layout':{'binding':'OnBtnWishTrigger → UICardMakeWish','return':'CentreOther/PublicBg/Common_btn_PageTab1/Return'},'binding_review':'Read-only visit; do not donate or submit wishes.'},
 {'path':'UIPlayerInfo/Root/BgDown/BtnGroup/Btn_CardBook','parent_chain':['UIPlayerInfo','Root','BgDown','BtnGroup'],'layout_owner':'Existing profile button and original switch modal; test local-state side effect only.','layout':{'selected':'CardMgr.LocalSaveSelectCardBook','prompt':'LocalSaveCardBookSwitchPrompt + book + _ + endTime','new':'LocalSaveNewCardBook + book + endTime'},'binding_review':'Back up role-specific keys, first close prompt without selecting new book; repeat real entrance twice, verify new sign unchanged and prompt not repeated.'}
]
(S/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8');mfile.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
if (rs.ROOT/'prepare_flow.cs').exists():
    original=(rs.ROOT/'prepare_flow.cs').read_text(encoding='utf-8');anchor='UI.WndMgr.ClearPushes();'
    assert original.count(anchor)==1
    setup='long festivalEnd;var suffix=times.TryGetValue(1081002,out festivalEnd)?festivalEnd.ToString():"";UnityEngine.PlayerPrefs.SetInt(selected,1081002);UnityEngine.PlayerPrefs.SetInt(newPrefix+1081002+suffix,1);UnityEngine.PlayerPrefs.SetInt(promptPrefix+1081002+"_"+suffix,0);UnityEngine.PlayerPrefs.Save();\n'
    guard='if(System.IO.File.Exists(@"'+(rs.ROOT/'book-prefs-before.json').as_posix()+'"))return "ERROR role preference baseline already exists; do not overwrite";\n'
    (rs.ROOT/'prepare_supplement.cs').write_text(guard+original.replace(anchor,setup+anchor),encoding='utf-8')
print('supplement inspection prepared; role keys only altered by later explicit Play preparation call')
