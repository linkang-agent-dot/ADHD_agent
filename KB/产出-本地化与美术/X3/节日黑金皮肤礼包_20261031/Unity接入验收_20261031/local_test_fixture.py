"""LOCAL-ONLY blackgold UI fixture. Never merge/publish these 9901xxx IDs or quantities."""
from pathlib import Path
import sys,importlib,json,hashlib,datetime
sys.path.insert(0,r'E:\x3p-wt-honey-blackgold-skin-20261031\gdconfig\temp_dev\python_pb')
sys.path.insert(0,r'C:\x3-project\gdconfig\Tools\table_exporter')
from gen_i18n import serialize_string_string_map_in_order
root=Path(__file__).parent;base=Path(r'C:\x3-project\client\Assets\Res\Config\ProtoGen');bak=root/'LOCAL_TEST_FIXTURE_备份';bak.mkdir(exist_ok=False)
PACK=9901031;ACT=9901032;REWARD=9901033;ROWIDS=[9901041,9901042,9901043];changes=[]
def load(name):
 m=importlib.import_module(name+'_pb2');p=base/(name+'.bytes');raw=p.read_bytes();return p,getattr(m,'C'+name).FromString(raw),raw
def save(name,p,o,raw,old):
 assert all(o.Configs[i].SerializeToString()==v for i,v in old.items())
 o.CfgCount=len(o.Configs);out=o.SerializeToString();(bak/p.name).write_bytes(raw);p.write_bytes(out);changes.append({'name':name,'sha256':hashlib.sha256(out).hexdigest(),'old_rows_preserved':len(old)})
p,o,raw=load('Pack');assert PACK not in o.Configs;old={i:v.SerializeToString() for i,v in o.Configs.items()};x=o.Configs[PACK];x.CopyFrom(o.Configs[19242]);x.ID=PACK;x.Price='116';x.Content=REWARD;x.UIType=6;x.Head=x.Icon='DK_Img_C_H_36_Skin03';x.RoleImg='DK_video_skin_pack_honey_blackgold';x.MainBg='DK_img_skin_pack_honey_blackgold_cover';x.BottomBg='DK_img_skin_pack_honey_blackgold_frame';x.GuildGift=0;x.Privilege[:]=[120];x.PopUp[:]=[1,2];x.HeadShowTime=x.TimeCycleID=6014;x.Priority=1007
for k,v in o.PackTypeIndexIDs.items():
 if 19242 in v.Vals:v.Vals.append(PACK)
save('Pack',p,o,raw,old)
p,o,raw=load('Reward');old={i:v.SerializeToString() for i,v in o.Configs.items()};assert REWARD not in o.RewardInfos
for rid,item in zip(ROWIDS,[5303603,230017,1002]):
 assert rid not in o.Configs;x=o.Configs[rid];x.ID=rid;x.RewardID=REWARD;x.ItemType=1;x.ItemID=item;x.DropType=1;x.NumList.append(1);x.DropParaVal=10000;o.RewardInfos[REWARD].IDs.append(rid)
save('Reward',p,o,raw,old)
p,o,raw=load('ActvOnline');old={i:v.SerializeToString() for i,v in o.Configs.items()};assert ACT not in o.Configs;x=o.Configs[ACT];x.CopyFrom(o.Configs[106107]);x.ID=ACT;x.ActivityBoundPacks[:]=[PACK];x.GroupId=168;x.UIOverride='UIActvBlackGoldSkinPack';x.ActvIcon='DK_Img_C_H_36_Skin03';x.ActvImg='DK_img_skin_pack_honey_blackgold_cover';x.Priority=1008
assert 106107 in o.ActivityTypeIds[87].Vals;o.ActivityTypeIds[87].Vals.append(ACT);o.ActivityBoundPackToActvIds[PACK].Vals.append(ACT)
save('ActvOnline',p,o,raw,old)
# Only fixture label aliases; actual skin and 6 pack strings are independently verified.
pack=json.loads((root/'礼包文本_16语.json').read_text(encoding='utf-8-sig'))
for lang in ['cn','en','de','ru']:
 p=base/'i18n'/f'{lang}.bytes';raw=p.read_bytes();(bak/('i18n_'+p.name)).write_bytes(raw);alias={f'TXT_Pack_Name_{PACK}':pack[lang][0],f'TXT_ActvOnline_ActvName_{ACT}':pack[lang][0],f'TXT_Pack_Desc_{PACK}':''};p.write_bytes(raw+serialize_string_string_map_in_order(alias.items()));changes.append({'name':'i18n\\'+lang,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
p=base/'AllTableDataMd5.txt';raw=p.read_bytes();(bak/p.name).write_bytes(raw);lines=raw.decode('utf-8-sig').splitlines();targets={c['name']+'.bytes' for c in changes};seen=set()
for i,line in enumerate(lines):
 name=line.split(' : ',1)[0].replace('/','\\')
 if name in targets:lines[i]=line.split(' : ',1)[0]+' : '+hashlib.md5((base/Path(name.replace('\\','/'))).read_bytes()).hexdigest();seen.add(name)
assert seen==targets;p.write_bytes(('\r\n'.join(lines)+'\r\n').encode('utf-8'))
report={'scope':'LOCAL-ONLY on3080; NOT PRODUCTION NUMERICAL CONFIG; quantities1 are transport/UI fixtures','pack':PACK,'activity':ACT,'reward':REWARD,'reward_items':[[5303603,1],[230017,1],[1002,1]],'price_usd':49.99,'privilege':120,'duration_days':7,'backup':str(bak),'changes':changes,'at':datetime.datetime.now().astimezone().isoformat(),'pass_runtime_discrepancy':'live2081006 Price116=$49.99 differs userfinal$19.99; existingrownotmodified'}
(root/'LOCAL_TEST_FIXTURE.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
