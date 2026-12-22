from pathlib import Path
import sys,json,hashlib,csv,io
sys.dont_write_bytecode=True
R=Path(r'D:\x3-combined-qa-20261030\combined_closure_minimal_20261030T0700');P=Path(sys.argv[1]);L=Path(r'C:\x3-project\client\Assets\Res\Config\ProtoGen');sys.path.insert(0,str(R/'official_export_v2/python_pb'));cache={}
def cfg(n):
 if n not in cache:
  mod=__import__(n+'_pb2');o=getattr(mod,'C'+n)();f=P/(n+'.bytes');o.ParseFromString((f if f.exists() else L/f.name).read_bytes());cache[n]=o
 return cache[n]
def row(n,key):
 o=cfg(n);assert key in o.Configs,('missing closure config',n,key);return o.Configs[key]
ao=row('ActvOnline',106113);assert ao.ContentID==920 and ao.ChainPackID==920
chain=row('ChainPack',920);assert list(chain.PackList)==[2081001,2081002,2081003] and 2081004 in chain.CustomParameters and 2081005 in chain.CustomParameters
packs={k:row('Pack',k) for k in range(2081001,2081007)};assert [packs[k].Content for k in [2081001,2081002,2081003]]==[826162,826163,826164]
reward=cfg('Reward')
for k in range(16191056,16191064):row('Reward',k)
items={k:row('Item',k) for k in [230012,230013,230015,230016]}
assert [items[k].UseParameter[0] for k in [230012,230013,230016]]==[826150,826151,826152]
# Follow actual reward-of-reward references, not a guessed range or fabricated row.
stack=[826150,826151,826152,826162,826163,826164];seen=set();group_rows={}
while stack:
 group=stack.pop()
 if group in seen:continue
 seen.add(group);assert group in reward.RewardInfos,('missing reward group',group)
 # Configs keep true row IDs; select by declared RewardID.
 selected=[v for v in reward.Configs.values() if v.RewardID==group];assert selected,('empty reward group',group);group_rows[str(group)]=[v.ID for v in selected]
 for v in selected:
  if v.ItemType==1:row('Item',v.ItemID)
  if v.ItemType==3:stack.append(v.ItemID)
# QA-only Siren and slot/coupon exact model values.
assert row('ActvScore',6031).ScoreGroup==6031
assert sorted(v.AimScore for v in cfg('ActvScoreGroup').Configs.values() if v.ScoreGroup==6031)==[500,1500]
assert row('Item',54007).UseParameter==[40020204,-1] and row('Item',54008).UseParameter==[40020204,604800]
slot=row('ActvSlotMachine',903791);assert list(slot.PreviewItems)==[5304411,5304405,82046,82047,82048];assert len(cfg('ActvSlotMachineReward').Configs)==216 and sum(v.Weight for v in cfg('ActvSlotMachineReward').Configs.values())==1000000
assert len(cfg('ActvSlotMachineDailyTask').Configs)==6
coupon=row('ActvGiftCoupon',1);assert coupon.ActivityCfgID==106031 and coupon.CouponItemID==1244 and list(coupon.PackIDs)==[2810005] and list(coupon.BonusItemIDs)==[52003,1008]
# TXT metadata requirement is distinct from the original 57 target language keys.
required=json.loads((R/'closure_txt_required.json').read_text(encoding='utf-8'));import CustomMessage_pb2 as cm;lang=[]
for f in sorted((P/'i18n').glob('*.bytes')):
 o=cm.CDictStringStringInnerMessage();o.ParseFromString(f.read_bytes());assert all(k in o.Vals and o.Vals[k] for k in required),('closure text missing',f.name);old=cm.CDictStringStringInnerMessage();old.ParseFromString((L/'i18n'/f.name).read_bytes());assert all(k in old.Vals and o.Vals[k]==old.Vals[k] for k in required),('closure translation changed',f.name);lang.append(f.stem)
out={'status':'PASS','explicit_contains_before_every_map_index':True,'effective_view':'partial overlay plus untouched current live','album_activity':106113,'chainpack':920,'packs':list(packs),'reward_rows':list(range(16191056,16191064)),'items':list(items),'recursive_reward_groups':group_rows,'siren_stages_qa_only':[500,1500],'slot_results':216,'slot_weights':1000000,'daily_tasks':6,'coupon_qa_only':True,'closure_txt_keys':len(required),'closure_txt_languages':lang,'closure_txt_preserved_existing_values':True,'not_feed':True};(R/'closure_validation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))

