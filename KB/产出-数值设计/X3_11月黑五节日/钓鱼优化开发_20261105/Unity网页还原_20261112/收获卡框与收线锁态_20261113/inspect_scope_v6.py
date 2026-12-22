import sys,json
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
case=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/Unity网页还原_20261112/收获卡框与收线锁态_20261113')
b=Bridge(port=6401,timeout=40)
code='''var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var ids=new long[]{7707554821141954561L,7707554821141954565L,7707554821932318722L,7707554821932318723L,7707554821932318724L};return Newtonsoft.Json.JsonConvert.SerializeObject(ids.Select(id=>new{id=id,data=m.GetActivityData(id)}));'''
r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'safety_checks':False}});b.close()
assert r['result']['success'],r
(case/'qa-puzzle/host-identities.json').write_text(r['result']['data']['result'],encoding='utf-8')
rows=json.loads(r['result']['data']['result']);print(json.dumps([{'id':v['id'],'start':v['data']['startTime'],'ark':v['data']['arkData']}for v in rows],ensure_ascii=False))
p=case/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'))
target='E:/x3p-wt-fishing-review-fixes-20261113/client/Assets/Scripts/UI/Actv/UIActvMainPanel.FishingMaster.cs'
if target not in d['targets']:d['targets'].append(target)
d['references'].append(str(case/'qa-puzzle/host-identities.json'))
d['nodes'].append({'path':'UIActvMainPanel/Panel/TitleList','parent_chain':['UIRoot','UIActvMainPanel','Panel'],'layout_owner':'Native ScrollRect tab layout / mActivityDatas','layout':{'data_filter':'ApplyFishingMasterScope compares exact start/end; delayed Ark child puzzle starts later than host','native_reference':'UIActvMainPanel.DealNormalData(true) collects all real group178; puzzle already exists and is visible in activity meta'},'binding_review':'Main 10072106 and puzzle10072111 share Ark7707554821141954560; filter must compare Ark identity before timestamp fallback, avoiding prior-period duplicate tabs.'})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
