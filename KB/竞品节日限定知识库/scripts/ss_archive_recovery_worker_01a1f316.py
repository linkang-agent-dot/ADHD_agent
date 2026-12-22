"""Read exact own old workspaces; return only byte-identical manifest-bound PNG ZIPs."""
import json,hashlib,shutil,re
from pathlib import Path
plan=json.loads(Path('plan.json').read_text(encoding='utf-8-sig'));base=Path.cwd().parent.resolve();out=Path('out');out.mkdir(exist_ok=True);rows=[]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*2**20),b''):h.update(b)
 return h.hexdigest()
for row in plan['records']:
 checks=[];recovered=False
 for c in row['candidates']:
  assert c['worker']==plan['worker'] and re.fullmatch(r'[A-Za-z0-9_\-]+',c['workspace']) and c['workspace'].startswith(('ss_','ss-'))
  root=(base/c['workspace']).resolve();assert root.is_relative_to(base) and root!=base
  p=(root/c['relative']).resolve();assert p.is_relative_to(root)
  check={'workspace':c['workspace'],'relative':c['relative'],'exists':p.exists(),'kind':c['kind']}
  if c['kind']=='导出作业' and p.is_file() and not p.is_symlink():
   check['bytes']=p.stat().st_size
   if check['bytes']==row['expected_archive']['bytes']:
    check['sha256']=sha(p)
    if check['sha256']==row['expected_archive']['sha256']:
     d=out/row['id'];d.mkdir(exist_ok=True);shutil.copy2(p,d/'native_frames.zip');recovered=True
  elif p.is_dir():check['PNG_count']=len(list(p.glob('frame_*.png')))
  checks.append(check)
  if recovered:break
 rows.append({'id':row['id'],'recovered_exact_ZIP':recovered,'checks':checks})
result={'worker':plan['worker'],'read_only_source_workspaces':True,'original_files_modified_or_deleted':False,'records':rows,'recovered_count':sum(r['recovered_exact_ZIP'] for r in rows)}
(out/'recovery.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'worker':plan['worker'],'recovered_count':result['recovered_count'],'checked_count':len(rows)},ensure_ascii=False))
