"""Resume the same protected apply, correcting only proven official export outputs."""
from pathlib import Path
import json,hashlib,subprocess,os,sys,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from x3_controlled_integration import status_paths
sha=lambda b:hashlib.sha256(b).hexdigest()
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a):return subprocess.check_output(['git','-C',str(M),*a],env=env)
baseline=json.loads((P/'baseline.json').read_text(encoding='utf-8'));plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));journal=json.loads((P/'applied.json').read_text(encoding='utf-8'))
assert not (P/'applied_attempt1.json').exists()
owner=R.parents[1]/'海妖拼图_20261030/共享Unity_20261102.json'
assert json.loads(owner.read_text(encoding='utf-8-sig'))['current_owner']=='01a1a97c-b721-7f83-8299-f789594ce6f4'
assert git('rev-parse','HEAD').decode().strip()==baseline['head']
index=Path(git('rev-parse','--path-format=absolute','--git-path','index').decode().strip())
assert sha(index.read_bytes())==baseline['index_sha256']
for p,h in baseline['scene_sha256'].items():assert sha((M/p).read_bytes())==h,p
oldrows={x['path']:x for x in journal['files']}
for p,info in baseline['files'].items():
 f=M/p;actual=sha(f.read_bytes()) if f.is_file() else None
 if p in oldrows:assert actual in [oldrows[p]['before_sha256'],oldrows[p]['after_sha256']],('unknown later edit',p)
 else:assert actual==info.get('sha256'),('unrelated edit',p)
assert set(status_paths(git('status','--porcelain=v1','-uall','-z')))<=set(baseline['files'])|set(baseline['scene_sha256'])
for src,dst in [('applied.json','applied_attempt1.json'),('plan.json','plan_before_resume.json'),('baseline.json','baseline_before_resume.json')]:
 (P/dst).write_bytes((P/src).read_bytes())
rows={x['path']:x for x in plan['files']};repairs=[];extension=[]
prefix='client/Assets/Res/Config/ProtoGen/';export=W/'gdconfig/temp_dev/ProtoGen'
# Every mismatched stage hash must be an exact official exported config, never C#.
for p,row in rows.items():
 assert not row['delete'],p
 actual=sha((P/'staged'/p).read_bytes())
 if actual==row['after_sha256']:continue
 assert p.startswith(prefix) and (export/p.removeprefix(prefix)).read_bytes()==(P/'staged'/p).read_bytes(),('unapproved stage mismatch',p)
 assert (sha((M/p).read_bytes()) if (M/p).is_file() else None)==row['before_sha256'],'Mismatched record was already written'
 repairs.append({'path':p,'old_stage_digest':row['after_sha256'],'correct_stage_digest':actual})
 row.update(after_sha256=actual,method='complete official ExportTable output, metadata repaired after interrupted offline preparation')
# Make the whole served config copy agree with the official export/MD5 sidecar.
for src in sorted(export.rglob('*')):
 if not src.is_file() or src.suffix not in ['.bytes','.txt']:continue
 p=prefix+src.relative_to(export).as_posix();data=src.read_bytes()
 final=P/'staged'/p if p in rows else M/p
 if final.is_file() and final.read_bytes()==data:continue
 before=M/p;old=before.read_bytes() if before.is_file() else None
 if p not in baseline['files']:
  info={'exists':old is not None}
  if old is not None:
   info.update(sha256=sha(old),size=len(old));backup=P/'original'/p;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old)
  baseline['files'][p]=info;extension.append(p)
 elif p in oldrows:assert (sha(old) if old is not None else None) in [oldrows[p]['before_sha256'],oldrows[p]['after_sha256']]
 dst=P/'staged'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
 original=baseline['files'][p]
 rows[p]={'path':p,'method':'complete official ExportTable consumer feed','delete':False,'before_sha256':original.get('sha256'),'after_sha256':sha(data)}
for row in rows.values():assert sha((P/'staged'/row['path']).read_bytes())==row['after_sha256'],row['path']
baseline['runtime_export_extension']=extension;plan.update(files=list(rows.values()),conflicts=[],resume_repairs=repairs)
journal.update(files=list(rows.values()),resumed_at=datetime.datetime.now().astimezone().isoformat(),resume_reason='Validated official exporter outputs and preserved every original/foreign edit',original_attempt=str(P/'applied_attempt1.json'))
for name,obj in [('baseline.json',baseline),('plan.json',plan),('applied.json',journal)]:
 tmp=P/(name+'.writing');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(tmp,P/name)
writes=0
for row in rows.values():
 assert json.loads(owner.read_text(encoding='utf-8-sig'))['current_owner']=='01a1a97c-b721-7f83-8299-f789594ce6f4'
 dst=M/row['path'];actual=sha(dst.read_bytes()) if dst.is_file() else None
 if actual==row['after_sha256']:continue
 assert actual==row['before_sha256'],('concurrent edit before resume write',row['path'])
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((P/'staged'/row['path']).read_bytes());writes+=1
for row in rows.values():assert sha((M/row['path']).read_bytes())==row['after_sha256']
assert git('rev-parse','HEAD').decode().strip()==baseline['head'] and sha(index.read_bytes())==baseline['index_sha256']
for p,h in baseline['scene_sha256'].items():assert sha((M/p).read_bytes())==h
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'planned_files':len(rows),'resumed_writes':writes,'metadata_repairs':repairs,
 'additional_official_export_files_backed_up':extension,'HEAD_index_scene_unchanged':True,'runtime_accepted':False}
(D/'共享源码接入_续完回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'applied_files':len(rows),'resumed_writes':writes,'metadata_repairs':len(repairs),'new_export_files':len(extension),'HEAD_index_scene_unchanged':True},ensure_ascii=False))
