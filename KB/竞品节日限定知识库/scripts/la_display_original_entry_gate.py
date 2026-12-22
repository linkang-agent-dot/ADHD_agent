"""Persist the narrow original-client entry findings, with exact source lines."""
import json,csv,hashlib
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117\original_client_gate')
ORIG=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation\code\lua\luascript')
GATE=Path(r'D:\gamelab_cache\la_device_presentation_20261117\source_gate')
OUT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_游戏展示资源链')
def rows(name):return list(csv.DictReader((P/(name+'.csv')).open(encoding='utf8')))
def evidence(path,needle,after=12):
    lines=path.read_text(encoding='utf8').splitlines();i=next(i for i,l in enumerate(lines) if needle in l)
    return {'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'line':i+1,'excerpt':'\n'.join(lines[i:i+after])}
def main():
    building=next(r for r in rows('building') if r['id']=='1001')
    lv=[r for r in rows('buildinglevel') if r['buildingId']=='1001' and r['level'] in ['2','3','4']]
    up={r['id']:r for r in rows('buildingupgrade')};levels=[{'level':int(r['level']),'level_row':r,'target_level_upgrade_row':up[r['id']]} for r in lv]
    names={r['id']:r['name'] for r in rows('building')}
    warehouse=[{'id':r['buildingId'],'name':names[r['buildingId']],'level_row':r,'original_row':next(o for o in rows('originalbuilding') if o['buildingId']==r['buildingId'])} for r in rows('buildinglevel') if r['buildingId'] in ['5023','5024','5025'] and r['level']=='1']
    unlock=[r for r in csv.DictReader((GATE/'functionunlock.csv').open(encoding='utf8')) if r['id'] in ['130','147','183','184','185','186','210','219']]
    skins=[r for r in rows('mapskininfo') if r['id'] in ['1002','1005','1013','1017']]
    assert building['name']=='教堂' and all(json.loads(r['condition'])=={} for r in skins)
    tasks=[{k:r[k] for k in ['id','desc1','preTaskId','target','functionId','versionType']} for r in rows('task') if r['id'] in ['1001310','1001360','1001460','1001470','1001530','1001540','1001570','1001590','1001610','1001620','1001680']]
    lua=P/'lua/luascript';panel=ORIG/'logic/ui/panel/appearance/uicastleskinmainpanel.lua';app=lua/'logic/datas/appearance/appearancedata.lua';cond=GATE/'lua/luascript/logic/function/condition/conditionmeet.lua'
    specs=[(panel,'function UICastleSkinMainPanel:InitAllUnlockType()',12),(panel,'self:InitAllUnlockType()',10),(panel,'self.toggles:RefreshItemsData(self.unlockTypes)',3),(panel,'function UICastleSkinMainPanel:OnToggleGroupActive',11),(app,'function AppearanceData:InitConfig()',14),(app,'function AppearanceData:GetShowSkinIdsWithType',23),(lua/'logic/ui/panel/appearance/uicastleskinmainpanelcell.lua','function UICastleSkinMainPanelCell:OnClick()',5),(panel,'function UICastleSkinMainPanel:RefreshUseBtn()',9),(ORIG/'logic/ui/panel/appearance/uiappearcommoncell.lua','function UIAppearCommonCell:RefreshModelCastleSkin',18),(cond,'function ConditionMeet.Condition_20103',4),(cond,'function ConditionMeet.Condition_900109',4),(lua/'logic/datas/building/buildingdata.lua','function BuildingData:GetCostTimeWithoutFree',6),(lua/'logic/datas/building/buildingdata.lua','function BuildingData:IsCanUpgradeByBuildingUuid',9),(lua/'logic/datas/building/buildingconfigobject.lua','function BuildingConfigObject:SetBuildingLevel',12),(lua/'logic/ui/panel/commander/uicommanderrename.lua','UIEvent.AddListener(self, self.m_btn_frame',2),(lua/'logic/ui/panel/commander/uicommanderrename.lua','function UICommanderReName:OnClickFrame()',5),(lua/'scenes/cityscene/menu/citybuildingmenubtntype.lua','function CityMapFunctionMenu:Get1001Btns',13),(GATE/'lua/luascript/logic/function/functionunlock/functionunlock.lua','function FunctionUnlock.IsFunctionUnlock',24),(lua/'managers/unlocksystemmanager.lua','function UnlockSystemManager:HasPlayedUnlockSystem',27)]
    proof=[evidence(*s) for s in specs]
    tar=Path(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz');receipt=json.loads(tar.with_suffix(tar.suffix+'.receipt.json').read_text(encoding='utf8'))
    config_files=[P/(x+'.csv') for x in ['building','buildinglevel','buildingupgrade','originalbuilding','task','mapskininfo','unlocksystem']]+[GATE/'functionunlock.csv']
    cfgproof=[{'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'row_count':sum(1 for _ in csv.DictReader(f.open(encoding='utf8')))} for f in config_files]
    result={'goal':'Shortest normal free original-client route to preview four unowned LA city skins, no GM/save editing/payment bypass','building1001':building,'levels':levels,'warehouse_dependencies':warehouse,'function_unlock_rows':unlock,'skin_rows':skins,'relevant_main_tasks':tasks,'conclusions':{'unowned_preview':'Allowed by this source: list is built from all MapSkinInfo configs; IsSkinCanShow checks only config.condition; all four conditions empty. Locked card OnClick still selects and refreshes original model. Ownership only affects use/activate UI.','normal_building_menu':'Get1001Btns inserts Appearance only if effective IdType.Appearance=210 is unlocked: church level4.','normal_frame_route':'Commander rename/profile Frame callback pushes same panel without a check in that callback. OnEnter still builds actual clickable tab list from FunctionUnlock; CASTLESKIN=183 requires church3. Before3 all six panel types locked and panel Pops. Thus normal Frame route can at most reduce4 to3, never prove earlier access.','frame_visibility_boundary':'No Frame visibility/FunctionUnlock test exists in UICommanderReName.lua itself; prefab active state, parent profile access and current guide overlay not inspected. Must verify normal visible clickable button on device.','guide_gate':'IsFunctionUnlock first asks HasPlayedUnlockSystem. Downloaded UnlockSystem has no row for130/183/210/147; this source therefore adds no mandatory unlock animation gate for them. Other current tutorial overlays remain a device fact.','server_activity_filter':'No server age/activity/ownership checks in list or IsSkinCanShow beyond general config.condition. Four rows have seasonId0/empty condition. goTo=Activity is acquisition navigation, not the preview list predicate. Hotfix replacement of config/code remains possible.'},'recommended_free_click_path':['Follow current hospital repair/urgent-care tutorial, use normal task prompts and collect progress until ClinicData star>=17.','Use main task church2/3 (1001360/1001530 → Build_1001) or normally tap church and choose upgrade. Required ordinary resources and base timers are recorded; no paid specialCost in target rows.','At church3, only if profile Frame button is normally visible/clickable, open it and select generated city-skin tab; click locked skin cards1002/1005/1013/1017 to preview. Do not press activate/use/acquisition for this capture.','If no normal Frame route is available, continue clinic star19; farm1016/lumber1017/herb1019 eachLv2 → warehouses5023/5024/5025 eachLv1 → church4, then normal church Appearance menu.'],'source_version':{'lua_archive':str(tar),'lua_archive_sha256':hashlib.sha256(tar.read_bytes()).hexdigest(),'lua_receipt_source':receipt.get('project_or_file'),'lua_http':receipt.get('http'),'csv_source':'Observed gamelab root package_tables; relevant decoded_v1.0.108 Lua archive already present, not a new large download.','runtime_boundary':'Do not assert the live108 resource hotfix1.0.789 has been byte-compared against these decoded sources. Follow actual device current task and UI.'},'function_source_proof':proof,'config_source_proof':cfgproof,'validation':{'all_four_condition_empty':True,'normal_city_tab_requires183':True,'target_cost_lookup':'BuildingData uses next level BuildingConfigObject; BuildingConfigObject uses target BuildingLevel.id to read BuildingUpgrade.','no_Editor_device_or_large_download':True}}
    (OUT/'原客户端入口续查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    text='''# LA 原客户端入口续查

设备组关心：如何通过正常免费入口尽快拍到四款未拥有主城皮肤。

**建筑1001的中文配置名是“教堂”。四款未拥有皮肤可以预览；普通教堂“外观”按钮要教堂4，正常资料头像框路径至多提前到教堂3，不能提前到3级之前。** 当前实机任务优先，不能把源配置直接当作当前热更状态。

| 目标 | 原硬前置 | 原普通资源成本 | 原基础时间 |
|---|---|---|---|
| 教堂2 | 无额外BuildingLevel前置 | 粮32、木32 | 2秒 |
| 教堂3 / 主城皮肤页签183 | 诊所星级≥17 | 粮983、木983 | 3秒 |
| 教堂4 / Appearance210 | 诊所星级≥19；粮食仓库5023、木材仓库5024、药材仓库5025各Lv1 | 粮2598、木2598 | 300秒 |

星级是`Condition_900109 → ClinicData:GetStar()`，不是通关17/19关。三个仓库又分别要求农场1016、伐木场1017、药园1019各Lv2；其OriginalBuilding前置为空。上述升级specialCost为空，正常资源/等待链路没有必须付费项；实际资源余额、福利减时、建造队列和医院引导以实机为准，不承诺总耗时。BuildingData取level+1的BuildingConfigObject，再按目标BuildingLevel.id查BuildingUpgrade，故表内成本对应目标等级。

最短正常点击方向：继续当前“修建病房”等免费医院引导→解锁/升级病房与急诊，升星到17→点主线“教堂升至2/3级”定位教堂并普通升级。相关任务1001360/1001530的functionId是Build_1001。教堂3后可查看正常资料/改名页的头像框按钮；按钮确实可见可点击时，进入同一外观面板再点“主城”页签，逐个点锁定皮肤卡拍预览。若当前引导/界面没有这条正常入口，继续星19和三资源建筑Lv2→三仓库Lv1→教堂4，主线1001680可跳教堂；再点教堂菜单的外观按钮。不调用内部PushPanel、不改存档、不点激活/购买来取预览。

## Frame路径仍受页签门槛限制

- `UICommanderReName.InitEvent`无条件把m_btn_frame绑定OnClickFrame；该回调直接Push CastleSkinMainPanel(type=HEADFRAME)。该Lua本身没有Frame显隐或FunctionUnlock检查，但Prefab默认、父资料页开放和当前引导遮挡未查，不能据此声称当前新手一定能点。
- 面板OnEnter先InitAllUnlockType，再用unlockTypes生成toggles。主城CASTLESKIN映射183，必须教堂3；头像框147要教堂4。3级前六类都锁，unlockTypes为空会PopPanel。
- OnToggleGroupActive没有二次判断，但可点按钮只从已解锁数组生成；不能把“能Push同面板”推成“提前得到主城页签”。Frame路线只提供正常UI下4→3的候选，不提供3之前入口。
- `FunctionUnlockDefines`同表Appearance被定义两次，后写210为有效值；130和210均配置教堂4，183为教堂3。普通教堂Get1001Btns明确检查IdType.Appearance后才添加按钮。IsFunctionUnlock还先查HasPlayedUnlockSystem；本份UnlockSystem无上述相关Id记录，不新增必播动画门槛。

## 四款未拥有的列表与预览

| MapSkinInfo id | 名称 | model | condition | seasonId | 获取跳转 |
|---|---|---|---|---|---|
| 1002 | 黑鸦堡垒 | 202 | 空 | 0 | Activity |
| 1005 | 诡奇小屋 | 205 | 空 | 0 | 空 |
| 1013 | 幻想之城 | 213 | 空 | 0 | Activity |
| 1017 | 惊魂号 | 217 | 空 | 0 | 空 |

`AppearanceData.InitConfig`把全部配置加入allConfigs；`GetShowSkinIdsWithType → IsSkinCanShow`只按config.condition过滤，空条件直接true。此处没有额外拥有/服务器天数/活动开放判断；`goTo=Activity`是获取途径，不是列表过滤条件。

卡片`OnUpdateCell`把未拥有显示为lock，`OnClick`仍直接设置selectedIdsTable并发OnAppearanceSelect；主面板Refresh先刷新模型，`UIAppearCommonCell.RefreshModelCastleSkin`按所选MapSkinInfo.model加载原模型。只有底部RefreshUseBtn按拥有切activate/use，故无需先拿到皮肤。不能把“可预览”写成“可免费获得”。

## 出处和版本边界

原函数路径、行号、精确摘录、文件SHA及配置原行全部在[原客户端入口续查.json](原客户端入口续查.json)。Lua归档现成下载receipt明确来自`decoded_v1.0.108/lua_src.tgz`；CSV来自已观察root package_tables。实机108的资源1.0.789尚未与这些静态原件逐字节对版，因此最终入口/任务以设备正常可见状态取证。

本次只读取现成Lua并下载少量CSV，未运行Editor/设备、未下载新大包，未改共享图库或设备组目录。
'''
    (OUT/'原客户端入口续查.md').write_text(text,encoding='utf8')
    print('VERIFIED church1001; gates183=3/210=4; four empty skin conditions; source proofs',len(proof))
if __name__=='__main__':main()
