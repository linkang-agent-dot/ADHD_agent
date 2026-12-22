from dw_native_fetch import fetch,ROOT
import json
plans={'lua_src/listing/Scene/WorldTroopManager':['Const.lst','WorldTroop.lst','WorldTroopModel.lst','WorldTroopModel2D.lst','WorldTroopNormalCtrl.lst','WorldTroopStateMachine.lst'],'lua_src/listing/Scene/WorldTroopManager/TroopState':['WorldTroopStateMove.lst','WorldTroopStateIdle.lst','WorldTroopStateBase.lst'],'lua_src/listing/DataCenter/WorldCameraManager':['WorldCameraManager.lst'],'lua_src/listing/DataCenter/DecorationDataManager':['DecorationTemplateManager.lst'],'lua_src/listing/UI/UIDecoration':['DecorationUtil.lst','PrefabSkinHost.lst']}
for directory,names in plans.items():
 d=json.loads((ROOT/'directories'/(directory.replace('/','__')+'.json')).read_text(encoding='utf-8'))
 for name in names:
  f=next(x for x in d['items'] if x['name']==name);p=fetch('download','code/'+directory.removeprefix('lua_src/listing/')+'/'+name,parse=False,url=f['url']);print(name,p.stat().st_size)
