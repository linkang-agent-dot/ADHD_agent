"""导表结束后反读新增每日奖励及所有234包索引，并核美术双向保留与官方白名单。"""
from pathlib import Path
import hashlib,importlib,json,re,subprocess,sys

ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'D:\X3Export\daily-recharge-df-20261112')
BASE='892730d087aa2f88c06da8e631cf0bbef1e44673'
ART='bb296a052b0a49a892cdf394df1ed72406cff10e'
DK='DK_icon_memorial_card_choice_chest'
OBJ='Assets/Res/UI/Spirits/ItemIcons/icon_memorial_card_choice_chest.png'
def blob(ref,path):return subprocess.check_output(['git','-C',str(ROOT),'show',ref+':'+path])
def text(path):return (ROOT/path).read_text(encoding='utf-8-sig')
def old(path):return blob(BASE,path).decode('utf-8-sig')
png=(ROOT/'client'/OBJ).read_bytes()
assert hashlib.sha256(png).hexdigest()=='b791f02b4532619a9b850d5537be51e15b93128fbdb634b6661d3a46a02de706'
meta='client/'+OBJ+'.meta'
assert (ROOT/meta).read_bytes()==blob(ART,meta)
guid=re.search(r'^guid: (\w+)',text(meta),re.M).group(1)
dp='client/Assets/Editor/Config/DisplayKey/Display_Chest&Key.asset'
block=f'  - key: {DK[3:]}\n    type: Chest&Key\n    desc: \n    guid: {guid}\n    exportCode: 0\n'
assert text(dp).count(block)==1 and text(dp).replace(block,'').rstrip()==old(dp).rstrip()
pp='client/Assets/Res/Config/DisplayKey/Path_Chest&Key.asset'
k=f'    - {DK}\n';v=f'    - key: {DK}\n      objPath: {OBJ}\n'
assert text(pp).count(k)==1 and text(pp).count(v)==1
assert text(pp).replace(k,'').replace(v,'')==old(pp)
keys=re.findall(r'^    - (DK_\S+)$',text(pp),re.M)
values=re.findall(r'^    - key: (DK_\S+)$',text(pp),re.M)
assert keys==values and len(keys)==len(set(keys))
atlas='client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P6.spriteatlas'
remaining=text(atlas)
for entry in json.loads((HERE.parent/'美术_spriteatlas_插入项_20261111.json').read_text(encoding='utf-8')):
    line=entry['insert']+'\n';assert remaining.count(line)==1;remaining=remaining.replace(line,'')
assert remaining==old(atlas)
log_name=sys.argv[2] if len(sys.argv)>2 else 'ExportTable.log'
log=(HERE/log_name).read_text(encoding='utf-8-sig')
assert 'generate localization bytes success.' in log and 'MD5 values generated' in log
assert not [line for line in log.splitlines() if '] ERROR:' in line or 'Traceback' in line]
sys.path.insert(0,str(OUT/'official_export/python_pb'))
def load(name):
    message=getattr(importlib.import_module(name+'_pb2'),'C'+name)()
    message.ParseFromString((OUT/'official_export/ProtoGen'/(name+'.bytes')).read_bytes());return message
ao,kvk,item,reward=[load(name) for name in ('ActvOnline','ActvKvkTask','Item','Reward')]
packs=set(ao.Configs[100652].RechargePointPackWhitelist)
assert len(packs)==234
assert not packs.intersection(range(5050101,5050107))
for ident in (100653,100654,100655,100656,103911,103912):
    assert set(ao.Configs[ident].RechargePointPackWhitelist)==packs
cids={ao.Configs[i].ContentID for i in (100652,100653,100654,100655,100656,103911,103912)}
assert cids=={629,633,630,631,632,3912,3908}
assert all(cids<=set(ao.RechargePointPackToContentIds[pack].Vals) for pack in packs)
assert set(kvk.GroupIds[3908].Vals)=={119,121} and set(kvk.GroupIds[3912].Vals)=={122,123}
assert kvk.Configs[121].Count==500 and kvk.Configs[123].Count==200
assert reward.Configs[16120300].ItemID==1243 and list(reward.Configs[16120300].NumList)==[1500]
assert reward.Configs[16120301].ItemID==180200 and list(reward.Configs[16120301].NumList)==[1]
assert len(reward.RewardInfos[67132].IDs)==81
assert {reward.Configs[i].ItemID for i in reward.RewardInfos[67132].IDs}==set(range(180001,180083))-{180019}
assert item.Configs[180200].DKIcon==DK
white='client/Assets/Editor/Config/tableResInfo.txt'
generated=(OUT/'tableResInfo.txt').read_bytes()
before=set(old(white).splitlines());after=set(generated.decode('utf-8-sig').splitlines())
extra={'DK_icon_global_GiftCoupon_x2_sq','DK_img_Activity_bf_bg_18','DK_img_Activity_bf_bg_19','DK_img_Activity_bf_icon_3'}
assert after-before=={DK}|extra and not before-after,{'added':sorted(after-before),'removed':sorted(before-after)}
args=['git','-C',str(ROOT),'grep','-l','-F']
for key in sorted(extra):args+=['-e',key]
refs=subprocess.check_output(args+[BASE,'--','gdconfig/tsv']).decode('utf-8').splitlines()
original_refs=b'\n'.join(blob(BASE,path.split(':',1)[1]) for path in refs)
assert all(key.encode('utf-8') in original_refs for key in extra),'附带生成项必须原已被目标配置引用'
(ROOT/white).write_bytes(generated)
result={'passed':True,'export_exit_code':0,'errors':0,'warnings':log.count('warning:'),'bytes':len(list((OUT/'official_export').rglob('*.bytes'))),'whitelist_packs':234,'seven_content_ids':sorted(cids),'all_pack_to_content_indexes_verified':True,'self_select_cards':81,'new_icon':DK,'source_art_missing':0,'target_old_dk_or_atlas_lost':0,'whitelist_added':sorted(after-before),'whitelist_removed':[],'additional_generated_keys_already_in_base_configs':sorted(extra),'runtime_tested':False}
report_name=sys.argv[3] if len(sys.argv)>3 else '导表反读与美术双向审计.json'
(HERE/report_name).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
