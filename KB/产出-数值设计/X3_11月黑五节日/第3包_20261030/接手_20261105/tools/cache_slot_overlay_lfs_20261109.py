"""Recover exact LFS cache objects from local originals before a narrow official fetch."""
from pathlib import Path
import sys,json,hashlib,subprocess,os
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from x3_restore_inflight import Reader
P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0')
r=Reader(['git','-C',str(M)],env);j=json.loads((P/'plan.json').read_text(encoding='utf-8'));b=json.loads((P/'baseline.json').read_text(encoding='utf-8'))
cache=M/'.git/lfs/objects';found=[];needed={}
for row in j['conflicts']:
 if 'LFS object not cached' not in row['reason']:continue
 path=row['path']
 for ref in [b['head'],b['target']]:
  raw=r.get(ref+':'+path)
  if not raw or not raw.startswith(b'version https://git-lfs'):continue
  fields=dict(x.split(' ',1) for x in raw.decode().splitlines());oid=fields['oid'][7:];size=int(fields['size']);dst=cache/oid[:2]/oid[2:4]/oid
  if dst.exists():continue
  sources=[P/'original'/path,M/path,W/path]
  for f in sources:
   if f.is_file() and f.stat().st_size==size:
    data=f.read_bytes()
    if hashlib.sha256(data).hexdigest()==oid:
     dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data);found.append({'oid':oid,'source':str(f)});break
  else:needed.setdefault(ref,set()).add(path)
r.close()
receipt={'locally_recovered':found,'fetches':[]}
for ref,paths in needed.items():
 # A real local branch/ref identifies commits; no blob OIDs or unstaged trees are passed to git-lfs.
 source_ref='local/bf-df11-merge-20261027' if ref==b['head'] else 'refs/remotes/origin/dev_festival'
 cmd=['git','-C',str(M),'lfs','fetch','--include='+','.join(sorted(paths)),'--exclude=','origin',source_ref]
 p=subprocess.run(cmd,env=env,capture_output=True);receipt['fetches'].append({'ref':source_ref,'paths':sorted(paths),'exit':p.returncode})
 (P/('LFS_fetch_'+str(len(receipt['fetches']))+'.log')).write_bytes(p.stdout+p.stderr)
 print('LFS_FETCH',len(paths),source_ref,p.returncode,flush=True)
 assert p.returncode==0,(p.stdout+p.stderr).decode('utf-8','replace')[-1000:]
(P/'LFS缓存回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('CACHE_RECOVERED',len(found))
