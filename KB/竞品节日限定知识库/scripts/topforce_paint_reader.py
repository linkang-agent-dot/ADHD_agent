"""Check paint cost/level readers in downloaded managed IL, without executing the DLL."""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/Top-Force/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'TopForce'
def load(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
def methods(name,typename):
    d=load('derived/'+name)
    t=next(t for t in d['types'] if t['name']==typename)
    return {m['name']:m for m in t['methods']}
data=methods('building_skin_data_complete_il.json','BuildingSkinData')
panel=methods('building_skin_panel_il.json','BuildingSkinLevelUpPanel')
system=methods('building_skin_cost_il.json','GBuildingSkinSystem')
def text(m):
    assert len(m['il_candidates'])==1,'Ambiguous short-name method; resolve token before using'
    return '\n'.join(m['il_candidates'][0])
sha=hashlib.sha256((BASE/'HotUpdate.dll').read_bytes()).hexdigest()
entry=next(r for r in load('hotupdate_dll_decrypt.json') if r['file']=='HotUpdate.dll')
assert sha==entry['sha256'] and entry['dec_size']==(BASE/'HotUpdate.dll').stat().st_size
for file in ['building_skin_data_complete_il.json','building_skin_panel_il.json','building_skin_cost_il.json']:
    assert load('derived/'+file)['source_sha256']==sha
for name,needles in {
    'get_itfCostItemID':['BuildingSkin::ItemID'],
    'get_itfCostNum':['BuildingSkinData.m_curLevelCfg','BuildingSkinLevel::SkinCost'],
    'get_itfSplitExp':['BuildingSkinData.m_curLevelCfg','BuildingSkinLevel::SplitCondition'],
    'get_itfActive':['BuildingSkinData::get_itfLevel','ldc.i4 0','fe02'],
    'UpdateLevel':['BuildingSkinLevel::SkinLevel','BuildingSkinData::get_itfLevel','stfld BuildingSkinData.m_curLevelCfg'],
    'SyncDB':['UserBuildingSkin::Lvl','BuildingSkinData::set_itfLevel','BuildingSkinData::UpdateLevel'],
    'CheckCanUpgrade':['GItemSystem::GetItemCountEasy','BuildingSkinData::get_itfCostNum'],
    'GetCanUpgradeExp':['BuildingSkinData::get_itfIsSplit','Math::Min','BuildingSkinData::get_itfCostNum'],
}.items():
    assert all(n in text(data[name]) for n in needles),name
assert 'BuildingSkinServiceProxy::SendUnlockBuildingSkin' in text(panel['OnUnlockBtnClick'])
assert all(n in text(panel['OnUpgradeBtnClick']) for n in ['BuildingSkinData::GetCanUpgradeExp','UpgradeBuildingSkinReq::ItemNum','BuildingSkinServiceProxy::SendUpgradeBuildingSkin'])
assert 'UpgradeBuildingSkinReq::ItemNum' in text(system['ReqUpgradeBuildingSkin'])
with (BASE/'tables/BuildingSkinLevelConf.csv').open(encoding='utf-8-sig',newline='') as f:
    levels=[r for r in csv.DictReader(f) if r['ID']=='315']
by_level={r['SkinLevel']:r for r in levels}
assert by_level['0']['SkinCost']=='1' and by_level['1']['SkinCost']=='2'
assert by_level['0']['SplitCondition']==by_level['1']['SplitCondition']=='{}'
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'dll':{'path':str(BASE/'HotUpdate.dll'),'sha256':sha,'matches_gamelab_decrypt_manifest':True},
       'level_rows':levels,'data_methods':{n:data[n] for n in ['get_itfCostItemID','get_itfCostNum','get_itfSplitExp','get_itfActive','UpdateLevel','SyncDB','CheckCanUpgrade','GetCanUpgradeExp']},
       'panel_methods':{n:panel[n] for n in ['OnUnlockBtnClick','OnUpgradeBtnClick']},
       'system_upgrade':system['ReqUpgradeBuildingSkin'],
       'interpretation':['active iff level > 0; missing DB state initializes level to 0',
         'current-level SkinCost read for non-split cost; level0/1 rows are 1/2, not the two login copies as two level rewards',
         'upgrade request includes item count; unlock request includes config ID; actual deduction/level change server controlled'],
       'limitations':['gamelab DLL matches supplied decrypt digest; APK/table/DLL common build not independently established from original bundle in this pass',
         'minimal IL reader retains raw opcode labels and body bytes; no game-code execution',
         'no permanent duration, real free-level outcome, login receipt or server cost verification']}
(OUT/'paint_reader_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'PASS','dll_sha256':sha,'data_methods':len(proof['data_methods']),'level0_cost':1,'level1_cost':2,'runtime_upgrade_verified':False},ensure_ascii=False))
