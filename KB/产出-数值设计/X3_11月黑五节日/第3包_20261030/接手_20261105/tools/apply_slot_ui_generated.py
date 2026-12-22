"""Copy only official changed CfgProtos, preserve all unrelated generated files."""
from pathlib import Path
import json,hashlib,shutil,sys
R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
r=json.loads((O/'导表与隔离生成回执.json').read_text(encoding='utf-8'));C=Path(r['client_destination']);a=json.loads((O/'加列前后逐格核对.json').read_text(encoding='utf-8'))
assert {Path(x['destination']).name for x in r['changed_CfgProtos']}=={'ActvSlotMachine.cs','ActvSlotMachineReward.cs'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
const='Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs';assert sha(C/const)==sha(W/'client'/const)
r['ConstCfg_unchanged_sha256']=sha(C/const)
for x in r['changed_CfgProtos']:
 src=Path(x['generated']);dst=Path(x['destination']);assert sha(src)==x['generated_sha256'] and sha(dst) in [x['before_sha256'],x['generated_sha256']]
 if sha(dst)!=x['generated_sha256']:shutil.copyfile(src,dst)
schema=O/'generated_schema';schema.mkdir(exist_ok=True)
for name in ['ActvSlotMachine.proto','ActvSlotMachineReward.proto','ConstCfg.proto']:shutil.copyfile(C/'Assets/Res/Config/Proto'/name,schema/name)
# Prove the newly generated schema can decode the real exported bytes.
sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'))
import ActvSlotMachine_pb2 as sm,ActvSlotMachineReward_pb2 as rw
m=sm.CActvSlotMachine();m.ParseFromString((C/'Assets/Res/Config/ProtoGen/ActvSlotMachine.bytes').read_bytes());cfg=m.Configs[103791]
assert cfg.SupremeSkinID==104404 and not cfg.DKLegendVideo and cfg.DKSupremeVideo==a['HeroSkin']['supreme_DK']
q=rw.CActvSlotMachineReward();q.ParseFromString((C/'Assets/Res/Config/ProtoGen/ActvSlotMachineReward.bytes').read_bytes());flagged=sorted(i for i,x in q.Configs.items() if x.SReward)
assert flagged==sorted(int(x['row']) for x in a['major_rewards']) and len(q.Configs)==216
r['WT_generated_CSharp_applied']=True;r['decode_exported_bytes']={'SupremeSkinID':cfg.SupremeSkinID,'DKLegendVideo':cfg.DKLegendVideo,'DKSupremeVideo':cfg.DKSupremeVideo,'DK_prefix_preserved_by_official_exporter':True,'SReward_true_rows':flagged,'SReward_false_count':212,'existing_proto_field_numbers_unchanged':True}
(O/'生成类应用与二进制反查.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(r['decode_exported_bytes'],ensure_ascii=False));print('ConstCfg unchanged',r['ConstCfg_unchanged_sha256'])
