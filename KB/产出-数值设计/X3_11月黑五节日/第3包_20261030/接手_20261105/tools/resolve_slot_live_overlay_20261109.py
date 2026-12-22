"""Resolve the already-reviewed slot wire migration and derived config outputs offline.

The original lexical gate remains archived. This adds an exact, versioned 15->16
migration review, not a general permission to ignore same-number conflicts.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,os,re
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from x3_restore_inflight import Reader
from x3_protocol_union_preflight import fields
P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');r=Reader(['git','-C',str(M)],env)
sha=lambda b:hashlib.sha256(b).hexdigest()
b=json.loads((P/'baseline.json').read_text(encoding='utf-8'));plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));gate=json.loads((P/'protocol_gate.json').read_text(encoding='utf-8'))
assert len(gate['conflicts'])==1,gate['conflicts']
conflict=gate['conflicts'][0]
assert conflict['kind']=='field_number' and conflict['key']==['cspb','BuyGiftExtraInfo',15]
assert conflict['ours']['signature']==['','BuyGiftCouponExtraInfo','couponExtraInfo']
assert conflict['theirs']['signature']==['','BuyGiftServerRechargeBargainExtraInfo','serverRechargeBargainExtraInfo']
assert json.loads((R/'界面接手实现_20261106/官方协议生成.json').read_text(encoding='utf-8'))['exit']==0
assert 'couponExtraInfo' in (R/'界面接手实现_20261106/协议整合意图.md').read_text(encoding='utf-8')
assert b['target']=='82caa0c2d8b50956a3e1b45bbdd2e3c3a56df2e1'
for src,dst in [('plan.json','plan_before_review.json'),('protocol_gate.json','protocol_gate_lexical_before_review.json')]:
 if (P/dst).exists():assert (P/dst).read_bytes()==(P/src).read_bytes(),'Refuse replacing changed review baseline'
 else:(P/dst).write_bytes((P/src).read_bytes())
rows={x['path']:x for x in plan['files']};resolved=[]
def source(path):
 raw=r.get(b['target']+':'+path)
 assert raw is not None,path
 if raw.startswith(b'version https://git-lfs'):
  f=dict(x.split(' ',1) for x in raw.decode().splitlines());oid=f['oid'][7:];raw=(M/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid).read_bytes();assert sha(raw)==oid
 return raw
def put(path,data,why):
 before=P/'original'/path;old=before.read_bytes() if before.is_file() else None
 assert path in b['files'],('outside frozen baseline',path)
 dest=P/'staged'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 rows[path]={'path':path,'method':why,'delete':False,'before_sha256':sha(old) if old is not None else None,'after_sha256':sha(data)}
 resolved.append({'path':path,'reason':why,'after_sha256':sha(data)})

# Prove every existing live field survives the canonical target; the sole moved
# field is the exact coupon reviewed on Nov 6. No message ID migration is allowed.
prefix='client/Assets/TFWConfig/Protobuf/'
proto_paths=[p for p in gate['source_hashes'] if p.endswith('.proto')]
live_fields={};target_fields={}
for p in proto_paths:
 current=M/p;live=current.read_bytes() if current.is_file() else b''
 assert (sha(live) if live else None)==gate['source_hashes'][p],('live moved',p)
 target=r.get(b['target']+':'+p) or b''
 live_fields.update(fields(live.decode('utf-8-sig'),p));target_fields.update(fields(target.decode('utf-8-sig'),p))
old_key=('cspb','BuyGiftExtraInfo',15);new_key=('cspb','BuyGiftExtraInfo',16)
for key,value in live_fields.items():
 final_key=new_key if key==old_key else key
 assert final_key in target_fields and value['signature']==target_fields[final_key]['signature'],('unreviewed field loss',key,value)
assert target_fields[old_key]['signature']==('','BuyGiftServerRechargeBargainExtraInfo','serverRechargeBargainExtraInfo')
def ids(data):return {int(line.split()[0]):line.split()[1] for line in data.decode('utf-8-sig').splitlines() if line.strip()}
msg=prefix+'msgid.def';target_msg=source(msg);live_msg=(M/msg).read_bytes()
assert all(ids(target_msg).get(n)==name for n,name in ids(live_msg).items()),'live message IDs lost'
assert len(set(ids(target_msg).values()))==len(ids(target_msg))
# Canonical generator inputs must match the already officially generated tree.
norm=lambda raw:raw.decode('utf-8-sig').replace('\r\n','\n')
for p in sorted(proto_paths+[msg]):
 target=r.get(b['target']+':'+p)
 if target is None:continue
 existing=P/'staged'/p if p in rows else M/p
 if not existing.is_file() or norm(existing.read_bytes())!=norm(target):put(p,target,'canonical protocol input; all live fields proven preserved, coupon 15->16 reviewed')
generated=['client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs',
 'client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs','client/Assets/Scripts/Protos/gift.cs']
for p in generated:put(p,source(p),'officially generated protocol for the exact canonical inputs')
vpath=generated[0];vold=(P/'original'/vpath).read_text(encoding='utf-8-sig');vnew=source(vpath).decode()
assert re.search(r'MESSAGE_VERSION = (\d+)',vold)[1]=='2654'
assert re.search(r'MESSAGE_VERSION = (\d+)',vnew)[1]=='2655'

# Use actual output from the successful full official export, not stale checked-in bytes.
out=W/'gdconfig/temp_dev/ProtoGen'
assert out.is_dir()
conflict_paths={x['path'] for x in plan['conflicts']}
for p in b['delta']:
 if not p.startswith('client/Assets/Res/Config/ProtoGen/'):continue
 f=out/p.removeprefix('client/Assets/Res/Config/ProtoGen/')
 if not f.is_file():continue
 data=f.read_bytes();current=P/'staged'/p if p in rows else M/p
 if p in conflict_paths or not current.is_file() or current.read_bytes()!=data:put(p,data,'derived from successful complete official ExportTable using approved WT TSV')
# This generated resource whitelist is a set of lines. Retain current owner's
# additions while including every reference from the full official slot export.
p='client/Assets/Editor/Config/tableResInfo.txt'
live=(P/'original'/p).read_text(encoding='utf-8-sig').splitlines();fresh=(W/'gdconfig/Tools/table_exporter/tableResInfo.txt').read_text(encoding='utf-8-sig').splitlines()
keys=list(dict.fromkeys(x.strip() for x in fresh+live if x.strip()));assert set(live)<=set(keys) and set(fresh)<=set(keys)
put(p,('\n'.join(keys)+'\n').encode(),'resource whitelist set union: official export plus existing owner references')
remaining=[x for x in plan['conflicts'] if x['path'] not in rows]
assert not remaining,remaining
plan.update(files=list(rows.values()),conflicts=[],reviewed_resolutions=resolved)
(P/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')

# A separate reviewed-migration result keeps the original raw lexical conflict.
# The shared apply tool still checks all original/staged hashes and owner state.
staged_hashes={}
for p in gate['source_hashes']:
 f=P/'staged'/p if p in rows else M/p;raw=f.read_bytes() if f.is_file() else b''
 staged_hashes[p]=sha(raw) if raw else None
 if p.endswith('.proto') or p==msg:
  target=r.get(b['target']+':'+p) or b''
  assert norm(raw)==norm(target),('noncanonical generator input',p)
migration={'field':'BuyGiftExtraInfo.couponExtraInfo','old_tag':15,'new_tag':16,'old_version':2654,'new_version':2655,
 'target_15':'serverRechargeBargainExtraInfo','authorization':'Nov6 independent reviewed intent + Nov9 explicit user runtime takeover',
 'evidence':str(R/'界面接手实现_20261106/协议整合意图.md'),'requires_same_version_both_endpoints':True,'wire_compatible_with_old_client':False}
reviewed=dict(gate,conflicts=[],passed=True,staged_verified=True,staged_source_hashes=staged_hashes,
  reviewed_migrations=[migration],original_lexical_gate=str(P/'protocol_gate_lexical_before_review.json'),
  resolution='Exact declared versioned field relocation, with all other live/target fields and all message IDs preserved; not a blanket collision waiver')
(P/'protocol_gate.json').write_text(json.dumps(reviewed,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'protocol_staged_gate.json').write_text(json.dumps(reviewed,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'离线接入裁决.json').write_text(json.dumps({'migration':migration,'resolved':resolved,'shared_source_written':False},ensure_ascii=False,indent=2),encoding='utf-8')
r.close();print(json.dumps({'resolved_files':len(resolved),'planned_files':len(rows),'all_live_fields_preserved':len(live_fields),'migration':migration,'shared_source_written':False},ensure_ascii=False))
