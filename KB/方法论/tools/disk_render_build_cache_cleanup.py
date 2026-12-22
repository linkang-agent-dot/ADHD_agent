"""20:08 approved finished Unity build caches. Default scan; --execute deletes.

Only immediate Library/Temp/obj/.gradle children of verified Unity projects,
under fixed render roots. Never follows junctions or touches frozen inputs.
"""
import argparse, collections, datetime as dt, hashlib, json, os, shutil, stat, subprocess, sys, time
from pathlib import Path
import disk_cleanup as engine
from disk_specialist_approved_cleanup import processes
from disk_ffmpeg_hardlink_dedupe import locked

HERE=Path(__file__).parent
OUT=Path(r'D:\CodexEvidence\DiskCleanup_01a1f7eb')
CACHE={'Library','Temp','obj','.gradle'}
REPARSE=stat.FILE_ATTRIBUTE_REPARSE_POINT
ROOTS={'D':[Path(r'D:\CompetitorRender'),Path(r'D:\CompetitorRender_fromE')], 'E':[Path(r'E:\CompetitorRender')]}
FROZEN=('frozen','backup','immutable','native_inputs','native_immutable','sdk_dependencies')
def free(): return {d:round(shutil.disk_usage(d+':\\').free/2**30,4) for d in 'CDE'}
def report(status,msg):
    r=subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f7eb-1d55-7731-937f-cadfe60351f4','--status',status,'--msg',msg],capture_output=True,encoding='utf-8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:raise RuntimeError(r.stdout+r.stderr)
def normal(path):return engine.norm(str(path))
def no_ancestor_links(p):
    assert p.is_absolute() and len(p.parts)>1
    for q in [p,*p.parents]:
        assert not q.lstat().st_file_attributes & REPARSE,'junction ancestor '+str(q)
    assert p.resolve()==p.absolute()
def projects(roots):
    found=[];skipped=[]
    for root in roots:
        if not root.exists():continue
        no_ancestor_links(root);stack=[root]
        while stack:
            folder=stack.pop()
            try:
                entries=list(os.scandir(folder)); names={e.name:e for e in entries}
                if 'Assets' in names and 'ProjectSettings' in names and (folder/'ProjectSettings'/'ProjectVersion.txt').is_file():
                    found.append(folder);continue
                for e in entries:
                    if not e.is_dir(follow_symlinks=False):continue
                    if e.stat(follow_symlinks=False).st_file_attributes & REPARSE:continue
                    if e.name in CACHE or e.name in ('Assets','.git','Packages','node_modules'):continue
                    if any(word in e.name.lower() for word in FROZEN):
                        skipped.append(e.path);continue
                    stack.append(Path(e.path))
            except OSError as e:skipped.append({'path':str(folder),'error':str(e)})
    return found,skipped
def inventory(path):
    counts=collections.Counter();ids={};row={'files':0,'logical_bytes':0,'newest':0,'links':[],'git_found':False};stack=[path]
    while stack:
        p=stack.pop();s=p.lstat()
        if s.st_file_attributes & REPARSE:
            row['links'].append({'path':str(p),'target':os.path.realpath(p)});continue
        row['newest']=max(row['newest'],s.st_mtime)
        if p.name=='.git':row['git_found']=True
        if stat.S_ISDIR(s.st_mode):stack.extend(p.iterdir());continue
        row['files']+=1;row['logical_bytes']+=s.st_size;k=(s.st_dev,s.st_ino);counts[k]+=1;ids[k]=(s.st_nlink,s.st_size)
    row['reclaimable_data_bytes']=sum(size for k,(links,size) in ids.items() if counts[k]==links)
    row['newest_iso']=dt.datetime.fromtimestamp(row['newest']).astimezone().isoformat()
    return row
def source_snapshot(project):
    data={};stack=[project]
    while stack:
        parent=stack.pop()
        for p in parent.iterdir():
            if parent==project and p.name in CACHE:continue
            s=p.lstat()
            if s.st_file_attributes & REPARSE:data[str(p)]=['link',os.readlink(p),s.st_ino]
            elif stat.S_ISDIR(s.st_mode):stack.append(p)
            else:data[str(p)]=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]
    return data
def fingerprint(data):return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()
def occupied(project,procs):
    refs=[{'pid':pid,'name':name} for pid,name,cmd in procs if normal(project) in cmd]
    # A Gradle daemon can omit its project from command line; do not guess.
    refs.extend({'pid':pid,'name':name,'reason':'unscoped active gradle'} for pid,name,cmd in procs if 'gradle' in cmd and normal(project) not in cmd)
    return refs
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--drive',choices=['D','E'],default='D');ap.add_argument('--execute',action='store_true');a=ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True);stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+str(os.getpid());output=OUT/('渲染已结束Unity缓存_'+a.drive+'_'+stamp+'.json')
    receipt={'at':dt.datetime.now().astimezone().isoformat(),'execute':a.execute,'authority':'Leader2026-11-20 20:08 user-approved finished render Unity Library/Temp/obj/.gradle, no project process, idle>=30min','drive':a.drive,'before':free(),'projects':[],'items':[],'log':[],'released_bytes':0}
    def save():output.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    save();found,skipped=projects(ROOTS[a.drive]);receipt['discovery_skipped']=skipped;receipt['projects']=list(map(str,found));procs=processes();save()
    print('Unity projects='+str(len(found)),flush=True)
    candidates=[]
    for project in found:
        no_ancestor_links(project);refs=occupied(project,procs)
        for name in sorted(CACHE):
            p=project/name
            if not os.path.lexists(p):continue
            row={'project':str(project),'path':str(p),'status':'scan','occupied':refs};receipt['items'].append(row)
            try:
                if p.lstat().st_file_attributes & REPARSE:row['status']='skip_root_junction'
                elif refs:row['status']='skip_project_process'
                else:
                    row.update(inventory(p));row['status']='ready'
                    if row['git_found']:row['status']='skip_git_inside_cache'
                    elif time.time()-row['newest']<1800:row['status']='skip_recent_write'
                    if row['status']=='ready':candidates.append(row)
                print(str(p)+' '+row['status']+' '+str(round(row.get('reclaimable_data_bytes',0)/2**30,3))+'GiB',flush=True)
            except OSError as e:row.update(status='skip_inventory_error',error=str(e))
            save()
    if a.execute:
        rules=engine.load_rules(str(HERE/'disk_cleanup_specialist_rules.py'));rules.PROTECT=dict(rules.PROTECT)
        # Only invocation-local override for these exact cache children.
        rules.PROTECT['never_touch']=[p for p in rules.PROTECT['never_touch'] if normal(p) not in {normal(r) for r in ROOTS[a.drive]}]
        for row in sorted(candidates,key=lambda r:-r['reclaimable_data_bytes']):
            p=Path(row['path']);project=Path(row['project'])
            try:
                if not p.exists():row['status']='absent_after_scan';save();continue
                no_ancestor_links(p);assert p.parent==project and p.name in CACHE
                refs=occupied(project,processes())
                if refs:row.update(status='skip_project_process_recheck',occupied=refs);save();continue
                fresh=engine.walk_meta(str(p))
                if fresh['errors'] or fresh['gits'] or time.time()-max(fresh['newest'],p.stat().st_mtime)<1800:
                    row['status']='skip_changed_or_recent_recheck';save();continue
                if fresh['bytes']!=row['logical_bytes'] or fresh['files']!=row['files']:
                    row['status']='skip_changed_after_scan';save();continue
                lock=project/'Temp'/'UnityLockfile'
                if lock.exists():
                    with locked(lock,True):pass
                before=source_snapshot(project);row['source_before_sha256']=fingerprint(before);row['source_files_before']=len(before);row['before_free']=free();save()
                # Exclude ONLY this cache, not the host project or render root.
                rules.DELETE_ALLOWED_ROOTS=[str(p)]
                row['status']='deleting';save();engine.safe_delete(str(p),rules,receipt['log'])
                assert not os.path.lexists(p)
                row['status']='deleted';receipt['released_bytes']+=row['reclaimable_data_bytes'];save()
                after=source_snapshot(project);row['source_after_sha256']=fingerprint(after);row['source_files_after']=len(after);row['source_preserved']='PASS' if after==before else 'FAIL'
                if after!=before:row['source_changes']=[k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)][:30]
                row['after_free']=free();save()
                report('已提交' if row['source_preserved']=='PASS' else '已改未验',f"20:08已批构建缓存{p}已删，NTFS数据估计{row['reclaimable_data_bytes']/2**30:.4f}GiB，先拆{len(row['links'])}个链接；Assets/ProjectSettings/Packages/脚本及缓存外{len(before)}项元数据核对{row['source_preserved']}；C/D/E={row['after_free']}；证据={output}")
                print('DELETED '+str(p)+' '+str(row['after_free']),flush=True)
            except Exception as e:
                row.update(status='blocked' if row.get('status')!='deleted' else 'deleted_followup_failed',error=str(e));save()
                report('阻塞',f"构建缓存{p}本步状态{row['status']}：{e}；证据={output}；C/D/E={free()}")
    receipt.update(after=free(),finished=dt.datetime.now().astimezone().isoformat());save()
    print(json.dumps({'receipt':str(output),'released_GiB':round(receipt['released_bytes']/2**30,4),'deleted':sum(r['status']=='deleted' for r in receipt['items']),'free':receipt['after']},ensure_ascii=False),flush=True)
    return 1 if any(r['status'] in ('blocked','deleted_followup_failed') or r.get('source_preserved')=='FAIL' for r in receipt['items']) else 0
if __name__=='__main__':raise SystemExit(main())
