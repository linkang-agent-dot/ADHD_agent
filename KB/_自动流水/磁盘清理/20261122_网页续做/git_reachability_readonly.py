"""Read-only loose-object reachability inventory; no git mutations or blob content reads."""
from pathlib import Path
import subprocess,os,time,json,hashlib,gzip,stat,psutil,collections
ROOT=Path(r'C:\ADHD_agent'); GD=ROOT/'.git'; OUT=ROOT/'KB/_自动流水/磁盘清理/20261122_网页续做'
START=time.monotonic(); DEADLINE=START+115; NOW=time.time(); ENV={**os.environ,'GIT_OPTIONAL_LOCKS':'0'}
assert GD.is_dir() and GD.resolve()==GD and not GD.lstat().st_file_attributes&1024
assert OUT.is_dir() and OUT.resolve()==OUT

def git(args):
    rem=DEADLINE-time.monotonic()
    if rem<1:raise TimeoutError('115s audit deadline reached')
    p=subprocess.run(['git','-C',str(ROOT),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=ENV,timeout=rem,creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:raise RuntimeError('git '+str(args)+': '+p.stderr.decode('utf-8','replace')[:1000])
    return p.stdout

def file_id(p):
    s=p.lstat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,getattr(s,'st_birthtime_ns',s.st_ctime_ns))

def snapshot():
    small={}
    for name in ['HEAD','index','packed-refs','ORIG_HEAD','FETCH_HEAD','MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','REBASE_HEAD','objects/info/alternates','objects/info/grafts','shallow']:
        p=GD/name
        if p.is_file():
            h=hashlib.sha256()
            with p.open('rb') as f:
                while b:=f.read(1024*1024):h.update(b)
            small[name]={'id':file_id(p),'sha256':h.hexdigest()}
    for folder in ['logs','refs','objects/pack']:
        p=GD/folder
        if p.is_dir():
            for f in p.rglob('*'):
                if f.is_file():small[str(f.relative_to(GD))]=file_id(f)
    return {'refs':git(['for-each-ref','--format=%(refname) %(objectname)']).decode('utf-8','replace'),'files':small}

def git_processes():
    found=[]
    for p in psutil.process_iter(['pid','name','cmdline']):
        try:
            name=(p.info['name'] or '').lower()
            if name in ['git.exe','git-remote-https.exe','git-lfs.exe']:
                cmd=p.info['cmdline'] or []
                found.append({'pid':p.pid,'name':name,'repo_path_in_command':any(str(ROOT).lower() in v.lower().replace('/','\\') for v in cmd)})
        except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    return found

result={'at':time.strftime('%Y-%m-%d %H:%M:%S'),'read_only':True,'scope':str(GD),'recent_window_seconds':7200,'delete_authorized':False,'blob_contents_read':False}
try:
    result['git_processes_before']=git_processes(); before=snapshot()
    pseudo=[]
    for name in ['ORIG_HEAD','FETCH_HEAD','MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','REBASE_HEAD']:
        p=GD/name
        if p.is_file():
            for line in p.read_text(encoding='ascii',errors='ignore').splitlines():
                oid=line.split()[0] if line.split() else ''
                if len(oid)==40 and all(c in '0123456789abcdef' for c in oid):pseudo.append(oid)
    reach=git(['rev-list','--objects','--all','--reflog','--no-object-names',*sorted(set(pseudo))])
    protected=set(reach.splitlines()); result['rev_list_unique_oids']=len(protected); del reach
    stage=git(['ls-files','--stage','-z']); index_oids=set()
    for row in stage.split(b'\0'):
        if row:
            head=row.split(b'\t',1)[0].split()
            if len(head)>=2:index_oids.add(head[1])
    protected.update(index_oids); result['index_unique_oids']=len(index_oids); del stage
    totals=collections.Counter(); errors=[]; max_mtime=0; manifest=OUT/'git_loose_unreferenced_old_20261122.jsonl.gz'
    with gzip.open(manifest,'wt',encoding='ascii',compresslevel=1) as f:
        f.write(json.dumps({'format':'oid bytes mtime_ns birthtime_ns inode nlink','path_rule':'C:/ADHD_agent/.git/objects/<oid[:2]>/<oid[2:]>','pending_reachability_inventory_only':True})+'\n')
        for folder in (GD/'objects').iterdir():
            if len(folder.name)!=2 or any(c not in '0123456789abcdef' for c in folder.name):continue
            if folder.lstat().st_file_attributes&1024:errors.append('reparse '+str(folder));continue
            with os.scandir(folder) as entries:
                for e in entries:
                    if time.monotonic()>DEADLINE:raise TimeoutError('115s metadata scan deadline')
                    if len(e.name)!=38 or any(c not in '0123456789abcdef' for c in e.name):continue
                    p=Path(e.path)
                    try:
                        s=p.lstat()
                        if s.st_file_attributes&1024 or not stat.S_ISREG(s.st_mode):errors.append('nonregular '+str(p));continue
                        oid=(folder.name+e.name).encode('ascii'); birth=getattr(s,'st_birthtime',s.st_ctime)
                        totals['loose_count']+=1;totals['loose_logical_bytes']+=s.st_size;max_mtime=max(max_mtime,s.st_mtime)
                        if oid in protected:kind='reachable_refs_reflog_index_or_pseudoref'
                        elif max(birth,s.st_mtime)>=NOW-7200:kind='unreferenced_but_recent_keep'
                        else:kind='possibly_unreachable_old'
                        totals[kind+'_count']+=1;totals[kind+'_bytes']+=s.st_size
                        if kind=='possibly_unreachable_old':
                            f.write(oid.decode('ascii')+' '+str(s.st_size)+' '+str(s.st_mtime_ns)+' '+str(getattr(s,'st_birthtime_ns',s.st_ctime_ns))+' '+str(s.st_ino)+' '+str(s.st_nlink)+'\n')
                    except OSError as exc:
                        if len(errors)<20:errors.append(str(exc))
    after=snapshot(); result['git_processes_after']=git_processes()
    result.update(totals=totals,metadata_errors=errors,refs_index_reflogs_stable=before==after,active_git_process_detected=bool(result['git_processes_before'] or result['git_processes_after']),manifest=str(manifest),manifest_bytes=manifest.stat().st_size,manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),elapsed_seconds=round(time.monotonic()-START,3))
    result['inventory_stable']=before==after and not errors and not result['active_git_process_detected']
    result['before_snapshot_sha256']=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest();result['after_snapshot_sha256']=hashlib.sha256(json.dumps(after,sort_keys=True).encode()).hexdigest()
    result['status']='readonly_candidate_inventory_requires_approval_and_exclusive_rescan' if result['inventory_stable'] else 'UNSTABLE_do_not_use_for_deletion'
except Exception as e:
    result.update(status='INCOMPLETE_do_not_use_for_deletion',error=repr(e),elapsed_seconds=round(time.monotonic()-START,3))
(OUT/'git_reachability_20261122.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)