"""Same repository video policy/functions on exact staged LFS bytes; batch IO."""
import concurrent.futures,hashlib,importlib.util,json,subprocess,sys,time
from pathlib import Path
R=Path(r'C:\x3-project');S=Path(__file__).parent
sys.path.insert(0,str(R/'scripts'))
spec=importlib.util.spec_from_file_location('video_check',R/'scripts/check_video_assets.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
assert m._is_merge_in_progress(R)
def git(*a):return subprocess.check_output(['git','-C',str(R),*a])
tree=git('write-tree').decode().strip()
assert tree=='d4846291d0e74609f5312a5a0b4e54e058cf17c5'
paths=m._filter_video_paths(git('diff','--cached','--no-renames','--name-only','--diff-filter=ACM').decode().splitlines(),m._load_policy())
oids={}
for row in git('ls-files','--stage','-z').split(b'\0'):
 if row:
  meta,path=row.split(b'\t',1);oids[path.decode()]=meta.split()[1].decode()
proc=subprocess.Popen(['git','-C',str(R),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
items=[]
for path in paths:
 proc.stdin.write((oids[path]+'\n').encode());proc.stdin.flush()
 header=proc.stdout.readline().split();n=int(header[2]);blob=proc.stdout.read(n);assert proc.stdout.read(1)==b'\n'
 assert blob.startswith(b'version https://git-lfs.github.com/spec/v1\n'),path
 fields=dict(s.split(' ',1) for s in blob.decode().splitlines());oid=fields['oid'][7:]
 cached=R/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid
 assert cached.is_file(),path
 items.append((path,cached,oid,int(fields['size'])))
proc.stdin.close();proc.wait()
policy=m._load_policy();ffprobe=m._find_ffprobe(R);assert ffprobe
def check(item):
 path,cached,oid,size=item
 data=cached.read_bytes();assert len(data)==size and hashlib.sha256(data).hexdigest()==oid,path
 probe=m._ffprobe_json(ffprobe,cached)
 violations=m._validate_streams(path,probe,policy)
 return {'path':path,'staged_oid':oids[path],'lfs_sha256':oid,'size':size,'all_violations':[{'kind':v.kind,'detail':str(v)} for v in violations],'merge_blockers':[str(v) for v in violations if v.kind in m.MERGE_CHECK_KINDS]}
rows=[];started=time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 for row in pool.map(check,items):
  rows.append(row)
  if len(rows)%50==0:print('checked',len(rows),'/',len(items),flush=True)
assert git('write-tree').decode().strip()==tree
bad=[r for r in rows if r['merge_blockers']]
result={'tree':tree,'policy_script_sha256':hashlib.sha256((R/'scripts/check_video_assets.py').read_bytes()).hexdigest(),'mode':'same repository functions, exact staged bytes, same merge-only rules','count':len(rows),'blockers':bad,'elapsed':time.time()-started,'rows':rows}
(S/'staged_merge_video_policy.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('MERGE_VIDEO_POLICY',len(rows),'blockers',len(bad),flush=True)
sys.exit(1 if bad else 0)
