"""Apply the reviewed H/T merge and nonconflicting W, only after live dry-run."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader,file_sha
S=Path(__file__).parent;J=S/'transaction/live-journal.json';B=Path(r'D:\X3MainPatch_01a1a18e_20261105_1648');R=Path(r'C:\x3-project');T='3632a379b6e160a12cc19377ee3330d533cc080b';M='d4846291d0e74609f5312a5a0b4e54e058cf17c5';F='310ad24a96c0cc5e3ff0bb777572a104eaa1c373';env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0');env.pop('GIT_LFS_SKIP_SMUDGE',None)
def g(*args,input=None):return subprocess.check_output(['git','-C',str(R),*args],env=env,input=input)
def save(p,v):
 tmp=p.with_suffix(p.suffix+'.writing');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(tmp,p)
def owner():
 j=json.loads(J.read_text(encoding='utf-8'));assert json.loads(Path(j['owner_file']).read_text(encoding='utf-8-sig'))['current_owner']=='01a1a18e';return j
def run(argv,label,cwd=R,expected=(0,)):
 owner();start=datetime.datetime.now().astimezone().isoformat()
 with (S/(label+'.log')).open('wb') as out:p=subprocess.run(argv,cwd=cwd,env=env,stdout=out,stderr=subprocess.STDOUT)
 save(S/(label+'.receipt.json'),{'argv':argv,'started':start,'ended':datetime.datetime.now().astimezone().isoformat(),'exit':p.returncode});print(label,p.returncode,flush=True);assert p.returncode in expected,(label,p.returncode)
 return p.returncode
def capture(label,unmerged=()):
 j=owner();by={r['path']:r for r in j['paths']};head=g('rev-parse','HEAD').decode().strip()
 if head not in j['allowed_heads']:
  assert g('show','-s','--format=%P',head).decode().split()==[j['original_head'],T]
  assert g('rev-parse','HEAD^{tree}').decode().strip()==M
  j['allowed_heads'].append(head)
 j['allowed_stage_sha256']=list(dict.fromkeys(j['allowed_stage_sha256']+[hashlib.sha256(g('ls-files','--stage','-z')).hexdigest()]))
 # Only this command's known conflict outputs may introduce an intermediate
 # byte representation. All other dirty paths must be a reviewed variant.
 for row in g('status','--porcelain=v1','-z','-uall','--no-renames').split(b'\0'):
  if not row:continue
  p=row[3:].decode('utf-8');assert p in by,'unexpected dirty path '+p;sha=file_sha(R/p);r=by[p]
  if sha not in r['allowed_after_sha256']+[r['before_sha256']]:
   assert p in unmerged or p.startswith('.githooks/'),'unexpected source bytes '+p
   r['allowed_after_sha256'].append(sha)
 gd=Path(g('rev-parse','--absolute-git-dir').decode().strip())
 for name,v in j['transaction_metadata'].items():v['allowed_after_sha256']=list(dict.fromkeys(v['allowed_after_sha256']+[file_sha(gd/name)]))
 j.setdefault('transactions',[]).append({'phase':label,'at':datetime.datetime.now().astimezone().isoformat(),'head':head});save(J,j)
reader=Reader(['git','-C',str(R)],env)
def material(raw):
 if raw and raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
  d=dict(v.split(' ',1) for v in raw.decode().splitlines());oid=d['oid'][7:];raw=(R/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid).read_bytes();assert hashlib.sha256(raw).hexdigest()==oid
 return raw
def write(ref,p):
 assert not p.lower().endswith('.unity');data=material(reader.get(ref+':'+p));assert data is not None,p;dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)

assert json.loads((S/'rollback_live_dry_run.receipt.json').read_text(encoding='utf-8'))['exit']==0
j=owner();m=json.loads((B/'files-sha256.json').read_text(encoding='utf-8'));assert g('rev-parse','HEAD').decode().strip()==m['HEAD'];assert g('status','--porcelain=v1','-z','-uall')==(B/'git-state/porcelain.nul').read_bytes();assert file_sha(R/'.git/index')==m['original_index_sha256'];assert g('config','--get','merge.tsv3way.driver').strip()
run(['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\x3_main_maintenance_runtime.py','--profile',str(S/'runtime_profile.json'),'--phase','stop'],'stop_before_source')
assert g('status','--porcelain=v1','-z','-uall')==(B/'git-state/porcelain.nul').read_bytes()
run(['git','-C',str(R),'stash','push','--include-untracked','-m',j['run_id']],'stash_original')
reflog=g('reflog','show','-n','20','--format=%H%x09%gs','refs/stash').decode().splitlines();ours=[line.split('\t',1)[0] for line in reflog if j['run_id'] in line];assert len(ours)==1,ours;stash=ours[0];assert g('show','-s','--format=%P',stash).decode().split()[0]==m['HEAD'];g('update-ref','refs/codex-backups/'+j['run_id'],stash,'0'*40);save(S/'protected_stash.json',{'sha':stash,'ref':'refs/codex-backups/'+j['run_id']});capture('stash_complete')
pending=R/'gdconfig/scripts/.merge_conflicts_pending.json'
if pending.exists():os.replace(pending,S/'driver_pending_before_merge_preserved.json')
run(['git','-C',str(R),'merge','--no-ff','--no-commit',T],'main_true_merge',expected=(0,1))
assert g('rev-parse','MERGE_HEAD').decode().strip()==T
u=g('diff','--name-only','--diff-filter=U').decode().splitlines();capture('raw_merge',u)
allowed={'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs','gdconfig/tsv/ActvExchange__ActvExchange.tsv','gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/Reward__Reward.tsv'}
for p in u:assert p in allowed or p.startswith('client/Assets/Res/Config/ProtoGen/'),p;write(M,p)
if u:g('add','--',*u)
current=g('write-tree').decode().strip();diff=g('diff','--no-renames','--name-only',current,M).decode().splitlines();gen=('client/Assets/Res/Config/Proto/','client/Assets/Res/Config/ProtoGen/','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/')
for p in diff:
 assert p.startswith(gen) or p in allowed or p=='client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs','unreviewed canonical difference '+p
 write(M,p)
if diff:g('add','--',*diff)
assert g('write-tree').decode().strip()==M,'actual merge differs from reviewed tree'
if pending.exists():os.replace(pending,S/'driver_pending_resolved_preserved.json')
capture('resolved_canonical_merge')
msg=S/'main_merge_message.txt';msg.write_text('Merge dev_festival 3632a379b6e into shared local environment\n\nApproved environment upgrade; true H/T merge.\nTSV conflicts resolved by reviewed named-cell/group decisions; generated configuration rebuilt offline with ExportTable exit0.\nConflicting W remains in protected patch; nonconflicting W is replayed separately and not committed.\n',encoding='utf-8');run(['git','-C',str(R),'commit','-F',str(msg)],'main_merge_commit');capture('main_merge_committed')
changes=g('diff','--no-renames','--name-only',M,F).decode().splitlines()
for p in changes:write(F,p)
# io.tsv appeared while the user owned Unity; restore its exact captured bytes.
recovery_env=dict(env,GIT_OBJECT_DIRECTORY=r'D:\X3MainPatchScratch_01a1a18e_20261105_1648\objects',GIT_ALTERNATE_OBJECT_DIRECTORIES=str(R/'.git/objects'));rr=Reader(['git','-C',str(R)],recovery_env)
for p in ['io.tsv']:
 row=next(r for r in m['files'] if r['path']==p);data=rr.get(m['applied_tree']+':'+p);assert hashlib.sha256(data).hexdigest()==row['sha256'];(R/p).write_bytes(data)
rr.close();capture('nonconflicting_W_replayed')
env['CLIENT_PATH']=str(R/'client')
for name in ['ExportTable.py','GenCSharp.py']:run(['python','-X','utf8',name],'main_'+name,cwd=R/'gdconfig/Tools/table_exporter')
capture('main_export_complete');reader.close();head=g('rev-parse','HEAD').decode().strip();save(S/'T3_source_applied.json',{'head':head,'parents':g('show','-s','--format=%P',head).decode().strip(),'target':T,'W_committed':False,'io_preserved':True,'next':'four ProtoGen copies and T4 build/start/Unity/login'});print('SOURCE_APPLIED',head,flush=True)
