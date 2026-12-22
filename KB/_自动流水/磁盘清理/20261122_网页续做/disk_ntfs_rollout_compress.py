"""Per-file ordinary NTFS compression of only approved dormant rollout JSONL.
No deletions/moves, recursive compact flags, WOF, permission changes or DB access.
Guard compatibility: command carries its registered mutex-participant marker.
"""
from pathlib import Path
import argparse,ctypes,ctypes.wintypes as w,hashlib,importlib.util,json,os,re,shutil,stat,subprocess,time,psutil,datetime
ROOT=Path(r'C:\Users\linkang\.codex\sessions');OUT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\20261122_网页续做');GUARD=Path(r'C:\ADHD_agent\KB\方法论\tools\disk_cleanup_specialist_guard.py')
K=ctypes.WinDLL('kernel32',use_last_error=True)
K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE
K.CloseHandle.argtypes=[w.HANDLE];K.CloseHandle.restype=w.BOOL
K.GetCompressedFileSizeW.argtypes=[w.LPCWSTR,ctypes.POINTER(w.DWORD)];K.GetCompressedFileSizeW.restype=w.DWORD
INVALID=ctypes.c_void_p(-1).value
K.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];K.GetFileInformationByHandleEx.restype=w.BOOL
class FileStandard(ctypes.Structure):
    _fields_=[('AllocationSize',ctypes.c_longlong),('EndOfFile',ctypes.c_longlong),('NumberOfLinks',w.DWORD),('DeletePending',w.BOOLEAN),('Directory',w.BOOLEAN)]
ROOTS=[ROOT,Path(r'D:\_codex_archive\sessions')]
D_EXACT={r['path'] for r in json.loads((OUT/'ntfs_D_exact_plan.json').read_text(encoding='utf-8'))['eligible']}
LAST_MUTEX_AT=0

def last_event(p):
    if p.suffix=='.json':return 'not_applicable_frozen_JSON_exact_approved_scope'
    size=p.stat().st_size
    with p.open('rb') as f:
        f.seek(max(0,size-4*2**20));line=f.read().rstrip().rsplit(b'\n',1)[-1]
    stamp=json.loads(line)['timestamp'];event=datetime.datetime.fromisoformat(stamp.replace('Z','+00:00')).timestamp()
    assert time.time()-event>=24*3600,'last actual event newer than24h KEEP'
    return stamp

def free():return {d:round(shutil.disk_usage(d+':/').free/2**30,6) for d in 'CDE'}
def allocate(p):
    h=K.CreateFileW(str(p),0x80000000,7,None,3,0x00200000,None)
    if h==INVALID:raise ctypes.WinError(ctypes.get_last_error())
    try:
        x=FileStandard()
        if not K.GetFileInformationByHandleEx(h,1,ctypes.byref(x),ctypes.sizeof(x)):raise ctypes.WinError(ctypes.get_last_error())
        return x.AllocationSize
    finally:K.CloseHandle(h)

def exclusive_probe(p):
    h=K.CreateFileW(str(p),0x80000000,0,None,3,0x00200000,None)
    if h==INVALID:raise ctypes.WinError(ctypes.get_last_error())
    assert K.CloseHandle(h)

def validate(p,allow_compressed=False):
    is_d_json=str(p) in D_EXACT
    assert p.is_absolute() and ((any(r in p.parents for r in ROOTS) and p.suffix=='.jsonl' and p.name.startswith('rollout-')) or is_d_json)
    allowed_root=p.parent if is_d_json else next(r for r in ROOTS if r in p.parents)
    for q in [p,*p.parents]:
        assert not q.lstat().st_file_attributes&1024,'reparse prohibited'
        if q==allowed_root:break
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
    assert not s.st_file_attributes&(0x200|0x1000|0x4000)
    if is_d_json:assert time.time()-s.st_mtime>=24*3600,'frozen JSON newer than24h KEEP'
    else:last_event(p)
    if not allow_compressed:assert not s.st_file_attributes&0x800,'already compressed KEEP'
    locks=Path(r'C:\Users\linkang\.codex\thread-writer-locks')
    for q in locks.glob('*.lock'):
        assert not (len(q.stem)==36 and q.stem in p.stem),'writer lock thread KEEP'
    statuses=json.loads((OUT/'thread_status_snapshot.json').read_text())
    assert not any(t in p.name for t,status in statuses if status!='notLoaded'),'loaded or queued thread KEEP'
    assert '01a1fcdb-113f-7fe1-9fbe-69e436b81b63' not in p.name
    exclusive_probe(p)
    return s

def state(p):
    s=p.lstat();return {'path':str(p),'logical_bytes':s.st_size,'allocated_bytes':allocate(p),'inode':s.st_ino,'device':s.st_dev,'nlink':s.st_nlink,'mtime_ns':s.st_mtime_ns,'attrs':s.st_file_attributes}

def content(p):
    if p.suffix=='.json':
        h=hashlib.sha256()
        with p.open('rb') as f:
            while b:=f.read(1024*1024):h.update(b)
        with p.open('rb') as f:json.load(f)
        return {'sha256':h.hexdigest(),'jsonl_records':1}
    h=hashlib.sha256();lines=0
    with p.open('rb') as f:
        for line in f:
            h.update(line)
            if line.strip():json.loads(line);lines+=1
    return {'sha256':h.hexdigest(),'jsonl_records':lines}

def unchanged(before,after):
    for k in ['logical_bytes','inode','device','nlink','mtime_ns','sha256','jsonl_records']:
        assert before[k]==after[k],f'preservation failed {k}'

spec=importlib.util.spec_from_file_location('specialist_guard',GUARD);guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
def mutex():
    global LAST_MUTEX_AT
    if time.monotonic()-LAST_MUTEX_AT<10:return
    busy=guard.blockers()
    for p in psutil.process_iter(['pid','name','cmdline']):
        try:
            if p.pid==os.getpid():continue
            if 'python' in (p.info['name'] or '').lower() and 'disk_cleanup_specialist_guard.py' in ' '.join(p.info['cmdline'] or []):busy.append({'pid':p.pid,'name':p.info['name'],'role':'guard'})
        except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    assert not busy,'other cleanup/guard running '+str(busy)
    LAST_MUTEX_AT=time.monotonic()

def compact(p,mode):
    mutex();validate(p,allow_compressed=True)
    cp=subprocess.run(['compact.exe',mode,'/A','/Q',str(p)],capture_output=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
    if cp.returncode:raise RuntimeError('compact exit '+str(cp.returncode)+' '+cp.stdout.decode('utf-8','replace')[:800]+cp.stderr.decode('utf-8','replace')[:800])
    return {'argv':['compact.exe',mode,'/A','/Q',str(p)],'exit':cp.returncode}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['pilot','batch','targeted','d_pilot','d_batch','d_batch2'],required=True);ap.add_argument('--mutex-participant',required=True);args=ap.parse_args();assert args.mutex_participant=='disk_specialist_approved_cleanup.py'
    assert OUT.is_dir() and OUT.resolve()==OUT;mutex()
    plan=json.loads((OUT/('ntfs_D_exact_plan.json' if args.phase.startswith('d_') else 'ntfs_selected_plan.json' if args.phase=='targeted' else 'ntfs_rollout_plan.json')).read_text(encoding='utf-8'));items=plan['pilot'] if args.phase in ['pilot','d_pilot'] else plan['eligible']
    receipt={'phase':args.phase,'started':time.strftime('%Y-%m-%d %H:%M:%S'),'before_free_GiB':free(),'items':[],'errors':[],'skipped':[],'allocation_released_bytes':0,'deleted_files':0,'moved_files':0,'mode':'ordinary_NTFS_LZNT1_no_EXE_no_recursion','mutex':'guard.blockers plus registered participant marker'}
    target=OUT/('ntfs_'+args.phase+'_receipt.json');journal=OUT/('ntfs_'+args.phase+'_manifest.jsonl')
    def save():
        receipt['after_free_GiB']=free();target.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    save()
    for row in items:
        p=Path(row['path'])
        target_drive='D' if args.phase.startswith('d_') else 'C'
        if free()[target_drive]>=5.5:receipt['stop_reason']=target_drive+' reached5.5GiB';break
        try:
            try:validate(p)
            except (AssertionError,OSError) as e:
                receipt['skipped'].append({'path':str(p),'reason':str(e)});continue
            s=p.lstat();assert (s.st_size,s.st_ino,s.st_mtime_ns)==(row['bytes'],row['inode'],row['mtime_ns']),'plan identity changed'
            before={**state(p),**content(p),'last_event':last_event(p)};validate(p);mutex()
            record={'path':str(p),'before':before,'free_before_GiB':free()};record['compress']=compact(p,'/C')
            after={**state(p),**content(p)};unchanged(before,after);assert after['attrs']&0x800,'not ordinary NTFS compressed';assert after['allocated_bytes']<before['allocated_bytes'],'no allocated-size saving'
            record['after']=after
            if args.phase in ['pilot','d_pilot']:
                # Actual rollback round-trip, then reapply validated compression.
                record['rollback']=compact(p,'/U');back={**state(p),**content(p)};unchanged(before,back);assert not back['attrs']&0x800
                record['rollback_state']=back;assert back['allocated_bytes']>=before['allocated_bytes']
                record['recompress']=compact(p,'/C');after={**state(p),**content(p)};unchanged(before,after);assert after['attrs']&0x800 and after['allocated_bytes']<before['allocated_bytes'];record['after']=after
            record['allocation_released_bytes']=before['allocated_bytes']-after['allocated_bytes'];record['free_after_GiB']=free();record['preservation']='PASS'
            receipt['allocation_released_bytes']+=record['allocation_released_bytes'];receipt['items'].append(record)
            with journal.open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
            save();print(json.dumps({'file':str(p),'released_bytes':record['allocation_released_bytes'],'done':len(receipt['items']),'C_free_GiB':free()['C'],'preservation':'PASS'},ensure_ascii=False),flush=True)
        except Exception as e:
            receipt['errors'].append({'path':str(p),'error':repr(e)});receipt['stop_reason']='STOP_on_integrity_permission_or_capacity_error';save();raise
    receipt.setdefault('stop_reason','candidate_scope_exhausted');receipt['finished']=time.strftime('%Y-%m-%d %H:%M:%S');save()
    print(json.dumps({k:v for k,v in receipt.items() if k not in ['items','skipped']},ensure_ascii=False),flush=True)

if __name__=='__main__':main()