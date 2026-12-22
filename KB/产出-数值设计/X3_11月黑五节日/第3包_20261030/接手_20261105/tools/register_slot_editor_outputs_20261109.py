"""Recognize narrowly verified Unity importer outputs for exact rollback."""
from pathlib import Path
import json,re,hashlib,subprocess,os,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
base=json.loads((P/'baseline.json').read_text(encoding='utf-8'));plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));j=json.loads((P/'applied.json').read_text(encoding='utf-8'));rows={x['path']:x for x in j['files']};audit=json.loads((D/'共享还原范围_只读审计.json').read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
guid=lambda b:re.search(rb'^guid: ([0-9a-f]{32})',b,re.M).group(1).decode()
def normalized(b):return '\n'.join(x.rstrip() for x in b.decode('utf-8-sig').splitlines()).replace('textureCompression: 1','textureCompression: 0')
recognized=[]
for r in audit['owned_after_drift']:
 rel=r['path'];assert rel.startswith('client/Assets/Res/UI/Spirits/SlotMachine/') and rel.endswith('.png.meta')
 old=(P/'staged'/rel).read_bytes();new=(M/rel).read_bytes();assert sha(old)==rows[rel]['after_sha256'] and guid(old)==guid(new) and normalized(old)==normalized(new),('Unexpected importer edit',rel)
 assert (W/rel).read_bytes()==old,('Own WT changed meanwhile',rel)
 (W/rel).write_bytes(new);(P/'staged'/rel).write_bytes(new);rows[rel]['after_sha256']=sha(new);rows[rel]['method']='Unity importer normalized compression flags and YAML whitespace; GUID unchanged';recognized.append(rel)
ownitemguids={guid((M/p).read_bytes()) for p in rows if p.startswith('client/Assets/Res/UI/Spirits/ItemIcons/') and '_bf_celeste_' in p and p.endswith('.meta')}
for rel in audit['unknown_paths']+[x['path'] for x in audit['unrelated_original_drift']]:
 new=(M/rel).read_bytes()
 if rel in base['files']:
  old=(P/'original'/rel).read_bytes() if base['files'][rel].get('exists') else None
 else:
  r=subprocess.run(['git','-C',str(M),'show',base['head']+':'+rel],capture_output=True);old=r.stdout if r.returncode==0 else None
 if rel.endswith('.spriteatlas'):
  assert old is not None
  before=set(re.findall(rb'guid: ([0-9a-f]{32})',old));after=set(re.findall(rb'guid: ([0-9a-f]{32})',new))
  assert before<=after and {x.decode() for x in after-before}<=ownitemguids,('Atlas lost/added foreign member',rel)
  assert rel.endswith(('AtlasItmeIcons_P7.spriteatlas','AtlasItmeIcons_P9.spriteatlas'))
 else:
  assert old is None and rel.endswith('.meta') and rel in ['client/Assets/Res/Config/ProtoGen/'+n+'.bytes.meta' for n in ['ActvGiftCoupon','ActvSlotMachine','ActvSlotMachineDailyTask','ActvSlotMachineReward']]+['client/Assets/Res/UI/Prefab/Gift.meta']
  assert b'fileFormatVersion: 2' in new and re.search(rb'^guid: [0-9a-f]{32}',new,re.M)
 if rel not in base['files']:
  base['files'][rel]={'exists':old is not None,'sha256':sha(old) if old is not None else None,'size':len(old) if old else 0}
  if old is not None:q=P/'original'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(old)
 rows[rel]={'path':rel,'method':'Reviewed Unity-generated meta or automatic atlas packing; restore only, not copied into feature WT','delete':False,'before_sha256':base['files'][rel].get('sha256'),'after_sha256':sha(new)}
 q=P/'staged'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(new);recognized.append(rel)
plan['files']=j['files']=list(rows.values())
for name,obj in [('baseline.json',base),('plan.json',plan),('applied.json',j)]:
 p=P/(name+'.writing');p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(p,P/name)
(D/'Unity自动生成物_还原归属.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'recognized_paths':recognized,'meta_GUIDs_preserved':True,'atlas_foreign_members_preserved':True,'feature_WT_copied_only_11_normalized_metas':True},ensure_ascii=False,indent=2),encoding='utf-8');print('EDITOR_OUTPUTS_RECOGNIZED',len(recognized),flush=True)
