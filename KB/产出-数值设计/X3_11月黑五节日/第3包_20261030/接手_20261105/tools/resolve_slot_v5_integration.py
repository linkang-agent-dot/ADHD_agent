"""Resolve orthogonal slot/bargain source intents; never alter approved rewards."""
from pathlib import Path
import subprocess,json,re
from replay_slot_config_mr import Records
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
T='3cc61def0df120be16d53b48fe50c54344d50e94';S='19b150d0ac6fde28247d39da8c4895d80497da9e';B='b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
assert git('rev-parse','HEAD').decode().strip()==S and git('rev-parse','MERGE_HEAD').decode().strip()==T
audit=[]
def resolve_blocks(path,fn):
 p=W/path;s=p.read_text(encoding='utf-8-sig');n=0
 def choose(m):
  nonlocal n;n+=1;return fn(m[1],m[2],n)
 out=re.sub(r'^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n',choose,s,flags=re.M|re.S)
 assert n>0,(path,'no conflict');assert '<<<<<<<' not in out
 (D/'合并前冲突源'/Path(path).name).parent.mkdir(parents=True,exist_ok=True);(D/'合并前冲突源'/Path(path).name).write_text(s,encoding='utf-8');p.write_text(out,encoding='utf-8');audit.append({'file':path,'blocks':n})
resolve_blocks('gdconfig/Tools/table_exporter/PostProcessData.py',lambda a,b,n: 'from actvonline_def import ACTV_TYPE_SLOT_MACHINE, ACTV_TYPE_SLOT_MACHINE_DAILY, ACTV_TYPE_UNION_TASK, check_activity_is_cross, ACTV_TYPE_MULTI_STAGE_RANK, ACTV_TYPE_UNION_RECHARGE_BARGAIN, ACTV_TYPE_SERVER_RECHARGE_BARGAIN\n' if n==1 else a+b)
resolve_blocks('server/GameServer.Hotfix/Module/DeliveryModule.cs',lambda a,b,n:'                var persistentActivityDelivery = ActivityMeta.IsRechargeBargainPayment(orderInfo.Extension?.CfgId ?? 0)\n                    || orderInfo.Extension?.ExtraInfo?.couponExtraInfo != null;\n')
resolve_blocks('client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs',lambda a,b,n:b+'        // x3-docs a5fa0b6: reserve 504/506; slot main/daily use registered 507/508.\n        public const int TRIGGER_TYPE_SLOT_MACHINE = 507;\n        public const int TRIGGER_TYPE_SLOT_MACHINE_DAILY = 508;\n')
resolve_blocks('client/Assets/TFWConfig/Protobuf/activity.proto',lambda a,b,n:b+a.replace('slotMachineData = 81','slotMachineData = 82').replace('80已被钓鱼小游戏使用','81保留服务器团购，老虎机使用82'))
resolve_blocks('client/Assets/TFWConfig/Protobuf/gift.proto',lambda a,b,n:b+a.replace('couponExtraInfo = 15','couponExtraInfo = 16'))
resolve_blocks('client/Assets/TFWConfig/Protobuf/msgid.def',lambda a,b,n:b+a)
# Generated C# placeholders are not hand-merged. Official make g regenerates all.
for path in ['client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs','client/Assets/Scripts/Protos/activity.cs','client/Assets/Scripts/Protos/gift.cs']:
 raw=git('show',T+':'+path);assert not raw.startswith(b'version https://git-lfs');(W/path).write_bytes(raw);audit.append({'file':path,'generated_placeholder':'target; mandatory official make g before acceptance'})
path='gdconfig/Tools/table_exporter/def/actvonline_def.py';p=W/path;s=p.read_text(encoding='utf-8')
for old,new in [('ACTV_TYPE_SLOT_MACHINE = 504','ACTV_TYPE_SLOT_MACHINE = 507'),('ACTV_TYPE_SLOT_MACHINE_DAILY = 505','ACTV_TYPE_SLOT_MACHINE_DAILY = 508')]:
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8');audit.append({'file':path,'slot_type_remap':[507,508],'server_bargain_preserved':505})
pending=json.loads((W/'gdconfig/scripts/.merge_conflicts_pending.json').read_text(encoding='utf-8'))
def change(t,k,field,value):
 i=t.ids()[k];c=t.rows[5].index(field);old=t.rows[i][c];parts=t.records[i].split('\t');assert parts[c]==old;parts[c]=value;t.records[i]='\t'.join(parts);t.rows[i][c]=value;return old
for item in pending['files']:
 f=item['path'];t=Records((W/f).read_bytes());assert len(item['conflicts'])==1
 c=item['conflicts'][0];assert c['type']=='cell_conflict'
 if f.endswith('ActvOnline__ActvOnline.tsv'):assert c['row_id']=='100652' and c['col_name']=='RechargePointPackWhitelist'
 elif f.endswith('Item__Item.tsv'):assert c['row_id']=='1230' and c['col_name']=='ObtainID'
 else:raise AssertionError(('unexpected pending',f))
 # Ordered three-way set: retain explicit deletions by either parent, then add
 # source-only new members. This is not a naive whitelist union.
 base=c['base_value'].split('|');ours=c['local_value'].split('|');theirs=c['remote_value'].split('|');removed=set(base)-set(ours);new=[x for x in ours if x not in base];merged=[x for x in theirs if x not in removed]
 for x in new:
  if x not in merged:merged.append(x)
 old=change(t,c['row_id'],c['col_name'],'|'.join(merged));assert old==c['local_value'];audit.append({'file':f,'row':c['row_id'],'field':c['col_name'],'decision':'orthogonal add/remove fusion','source_additions':new,'source_deletions':sorted(removed),'final':'|'.join(merged)})
 if f.endswith('ActvOnline__ActvOnline.tsv'):
  for aid,oldtype,newtype in [('103791','504','507'),('103792','505','508')]:assert change(t,aid,'ActvType',newtype)==oldtype
 (W/f).write_bytes(t.bytes())
(D/'正交冲突裁决.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8');print('resolved orthogonal source/proto/config; make g still mandatory; not committed')
