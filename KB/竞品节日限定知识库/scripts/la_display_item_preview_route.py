"""Append only the bounded independent item-preview route proof to LA entry notes."""
import csv,json,hashlib
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117\original_client_gate')
L=P/'lua/luascript'
OUT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_游戏展示资源链')
def proof(path,needle,count):
    lines=path.read_text(encoding='utf8').splitlines();i=next(i for i,l in enumerate(lines) if needle in l)
    return {'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'line':i+1,'excerpt':'\n'.join(lines[i:i+count])}
def main():
    target=OUT/'原客户端入口续查.json';data=json.loads(target.read_text(encoding='utf8'))
    items_path=Path(r'D:\gamelab_cache\last_asylum\probe_20261116\tables/item.csv')
    items={r['id']:r for r in csv.DictReader(items_path.open(encoding='utf8'))};rows=[]
    for skin in data['skin_rows']:
        raw=json.loads(skin['unlockItem']);item_id=raw['1']['id'];r=items[item_id]
        assert r['typeSub']=='hqSkin';rows.append({'skin_id':skin['id'],'skin_name':skin['name'],'model_id':skin['model'],'item_row':{k:r[k] for k in ['id','name','type','typeSub','value','drop']}})
    specs=[(L/'uis/common/griditem/griditembase.lua','function GridItemBase:OnClickItem()',32),(L/'uis/common/griditem/griditembase.lua','function GridItemBase:DoClickItem()',29),(L/'uis/common/griditem/griditembase_itemflagglass.lua','function GridItemBase_ItemFlagGlass:OnClickBtnPreview()',21),(L/'logic/datas/item/itemtype.lua','HqSkin = "hqSkin"',3),(L/'logic/datas/item/itemtype.lua','hqSkin = "hqSkin"',2),(L/'logic/datas/appearance/appearancedata.lua','function AppearanceData:InitConfig()',16),(L/'logic/datas/appearance/appearancedata.lua','function AppearanceData:GetSkinIdByItemId',3),(L/'logic/ui/panel/common/uicommoncastleskintipspanel.lua','function UICommonCastleSkinTipsPanel:InitField()',10),(L/'logic/ui/panel/common/uicommoncastleskintipspanel.lua','function UICommonCastleSkinTipsPanel:InitShow()',10),(L/'ability/tools/ugui/uipaneltype.lua','CommonCastleSkinTipsPanel = UIPanelTypeObj',1),(L/'logic/ui/panel/appearance/uiappearcommoncell.lua','function UIAppearCommonCell:Refresh(data)',14),(L/'logic/ui/panel/appearance/uiappearcommoncell.lua','function UIAppearCommonCell:RefreshModelCastleSkin',18),(L/'logic/ui/panel/appearance/uiappearcommoncell.lua','function UIAppearCommonCell:_loadModel(modelID)',5),(L/'logic/ui/panel/appearance/uiappearcommoncell.lua','local playable = gameObject:GetComponentInChildren(typeof(UnityEngine.Playables.PlayableDirector))',7),(L/'logic/ui/panel/bag/uibagitemdescpanel.lua','elseif self.itemObj.configData.typeSub == ItemType.ItemSubType.HqSkin',8),(L/'logic/datas/item/itemobject.lua','elseif self.itemObg.configData.typeSub == ItemType.ItemSubType.HqSkin',9)]
    excerpts=[proof(*s) for s in specs]
    popup=L/'logic/ui/panel/common/uicommoncastleskintipspanel.lua';text=popup.read_text(encoding='utf8')
    assert 'FunctionUnlock' not in text and 'unlockTypes' not in text and 'IsSkinActive' not in text
    result={'conclusion':'An independent normal reward-item preview source route exists and does not terminate at CastleSkinMainPanel/FunctionUnlock183. This is not proof that a target reward is visible in the current church1/clinic7-star client.','routes':[{'entry':'normal default GridItemBase click on a skin reward grid','guards':'ignoreClick must be false; callback and k3callback must not override; displayMode must not be Cost; resType ITEM and existing Item.typeSub=hqSkin; known itemSkinPair mapping','path':'OnClickItem→DoClickItem→AppearanceData:GetSkinIdByItemId→UIManager.PushPanel(CommonCastleSkinTipsPanel,{skinId,itemCfgId})','function183_check_in_this_route':False},{'entry':'normal visible reward-grid preview magnifier','guards':'preview button must actually be rendered and clickable, gridData ITEM, Item.typeSub=hqSkin and skin mapping present','path':'GridItemBase_ItemFlagGlass.OnClickBtnPreview→CommonCastleSkinTipsPanel','function183_check_in_this_route':False},{'entry':'bag item use/details HqSkin branch','path':'ItemObject/UIBagItemDescPanel→FunctionUnlock.CastleSkin183→CastleSkinMainPanel','function183_check_in_this_route':True,'before_church3':False}],'independent_popup':{'asset_path':'UI/UIModules/Common/CommonCastleSkinTipsPanel.prefab','class':'UICommonCastleSkinTipsPanel','InitField':'Reads paramTable.skinId; requires MapSkinInfo to exist; GetSub(s_skin)','InitShow':'skinCellLua:Refresh(mapSkinCfg), then title and owned/equipped attribute lists','no_FunctionUnlock_or_unlockTypes_or_IsSkinActive_in_popup_source':True,'dynamic_component_source':'Existing UIAppearCommonCell.Refresh(explicitMapSkinCfg) handles CASTLESKIN using data.id, loads ModelConfigLv1 assetPath _ui.prefab, Evaluate and Play original PlayableDirector without MainPanel state gate.','s_skin_actual_prefab_script_binding':'NOT independently verified from the original CommonCastleSkinTipsPanel Prefab in this pass; source contract fits UIAppearCommonCell, do not substitute that inference for actual popup render evidence.'},'target_items':rows,'item_csv_proof':{'path':str(items_path),'sha256':hashlib.sha256(items_path.read_bytes()).hexdigest()},'function_source_proof':excerpts,'current_client_visibility':'NOT VERIFIED: no target item/reward/shop instance has been observed on current church1/clinic7-star screen; cannot infer availability from source route. Custom Shop/Reward callbacks may override default grid behavior.','authorized_next_step':'Only if the actual unmodified client already exposes a target skin reward icon or its preview magnifier, normal click can test this independent route. Do not inject a panel, construct a reward, alter state, unlock paid menus, or call hidden functions. Otherwise continue current normal task.','version_boundary':'decoded_v1.0.108 Lua and existing package_tables Item rows; live resource1.0.789 not byte-compared.','read_only_boundary':'No network download, Editor/device call or client/save modification.'}
    data['independent_item_reward_preview_followup']=result
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    section='''
## 追加窄查：奖励格有独立皮肤预览源码路线

**发现独立入口，不能再把“所有皮肤预览都必须教堂3”作为通用结论。** 此前3/4级结论仍适用于完整CastleSkinMainPanel页签；默认奖励格/可见放大镜另开CommonCastleSkinTipsPanel，不走它的unlockTypes。

| 正常点击来源 | 原代码终点 | 此链是否检查183 | 当前设备可见性 |
|---|---|---|---|
| 默认皮肤奖励格点击 | GridItemBase.OnClickItem→DoClickItem→CommonCastleSkinTipsPanel | 没有 | 未核 |
| 奖励格实际显示的预览放大镜 | ItemFlagGlass.OnClickBtnPreview→同一独立弹窗 | 没有 | 未核 |
| 背包皮肤道具使用/说明分支 | ItemObject/UIBagItemDescPanel→CastleSkinMainPanel | 有，仍需教堂3 | 不提供提前入口 |

默认奖励格有明确前提：ignoreClick=false、没有自定义callback/k3callback抢先处理、不是Cost格、资源类型ITEM、Item.typeSub=hqSkin且itemSkinPair存在。不能把所有商店或奖励格一概认作走默认分支。

四永久物品均已从现成Item表核为type=Skin/typeSub=hqSkin；ItemType.HqSkin和ItemType.hqSkin都映射相同字符串：

- 1002→item_cityskin_milkyway_permanent。
- 1005→RNS_item_cityskin_tianqiongyoujing_permanent。
- 1013→item_cityskin_huanxiangzhicheng_permanent。
- 1017→item_pirate_permanent。

AppearanceData.InitConfig按MapSkinInfo.unlockItem建立itemSkinPair；这四物品都能精确回到目标skinId。独立原弹窗路径为`UI/UIModules/Common/CommonCastleSkinTipsPanel.prefab`；其InitField仅查MapSkinInfo存在，InitShow直接`s_skin.Refresh(mapSkinCfg)`，源码未调用FunctionUnlock、unlockTypes或IsSkinActive。

现成UIAppearCommonCell对显式mapSkinCfg参数的Refresh会按data.id取得model，加载原`_ui.prefab`并Evaluate/Play原Timeline，本身不需MainPanel页签。**但本轮没有原CommonCastleSkinTipsPanel Prefab可核其s_skin实际脚本绑定**，因此独立正常源码入口已找到，完整动态子组件装配及原客户端可见画面尚未验，不能把接口吻合当成实拍。

当前教堂1/诊所7星是否已经有四款任一皮肤的正常可见奖励/商店格，未核。只有当前未修改客户端确实露出该奖励图标或放大镜时，才适合正常点击取证；不构造奖励、不注入打开弹窗、不改存档、不为预览购买。若没有可见项，就继续当前正常医院任务。

16处确切函数行号/摘录、四Item原行和SHA已追加到同名JSON的`independent_item_reward_preview_followup`。仅现有decoded108 Lua和原表静态核对，仍未对在线789热更逐字节比对；未下载、未运行设备/Editor。
'''
    md=OUT/'原客户端入口续查.md';old=md.read_text(encoding='utf8');marker='## 追加窄查：奖励格有独立皮肤预览源码路线'
    if marker in old:old=old.split(marker)[0].rstrip()+'\n'
    md.write_text(old+section,encoding='utf8')
    print('VERIFIED independent normal reward popup source,4 exact hqSkin Items,16 source excerpts; current visibility and native popup binding unverified')
if __name__=='__main__':main()
