"""Exact dormant JSONL WOF-LZX storage optimization. No delete/move or directory recursion.
Counts all DATA stream allocations to avoid reporting sparse main-stream as free space.
"""
from pathlib import Path
import ctypes,ctypes.wintypes as w,json,hashlib,os,time,datetime,subprocess,importlib.util,psutil,sys,re,shutil
OUT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\20261122_网页续做');ROOTS=[Path(r'C:\Users\linkang\.codex\sessions'),Path(r'C:\Users\linkang\.claude\projects')]
K=ctypes.WinDLL('kernel32',use_last_error=True);INVALID=ctypes.c_void_p(-1).value
K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE;K.CloseHandle.argtypes=[w.HANDLE];K.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];K.GetFileInformationByHandleEx.restype=w.BOOL
K.FindFirstStreamW.argtypes=[w.LPCWSTR,ctypes.c_int,ctypes.c_void_p,w.DWORD];K.FindFirstStreamW.restype=w.HANDLE;K.FindNextStreamW.argtypes=[w.HANDLE,ctypes.c_void_p];K.FindNextStreamW.restype=w.BOOL;K.FindClose.argtypes=[w.HANDLE]
class Standard(ctypes.Structure):_fields_=[('AllocationSize',ctypes.c_longlong),('EndOfFile',ctypes.c_longlong),('NumberOfLinks',w.DWORD),('DeletePending',w.BOOLEAN),('Directory',w.BOOLEAN)]
class Stream(ctypes.Structure):_fields_=[('StreamSize',ctypes.c_longlong),('StreamName',w.WCHAR*296)]
class Tag(ctypes.Structure):_fields_=[('FileAttributes',w.DWORD),('ReparseTag',w.DWORD)]
WOF_TAG=0x80000017
spec=importlib.util.spec_from_file_location('guard',Path(r'C:\ADHD_agent\KB\方法论\tools\disk_cleanup_specialist_guard.py'));guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
def free():return guard.free()
def mutex():
 assert not guard.blockers(),'other specialist cleanup process active'
 for p in psutil.process_iter(['pid','name','cmdline']):
  try:
   if p.pid!=os.getpid() and 'python' in (p.info['name'] or '').lower():assert 'disk_cleanup_specialist_guard.py' not in ' '.join(p.info['cmdline'] or []),'guard active'
  except (psutil.NoSuchProcess,psutil.AccessDenied):pass

def handle(path,exclusive=False):
 h=K.CreateFileW(str(path),0x80000000,0 if exclusive else 7,None,3,0x00200000,None)
 if h==INVALID:raise ctypes.WinError(ctypes.get_last_error())
 return h

def streams(p):
 data=Stream();h=K.FindFirstStreamW(str(p),0,ctypes.byref(data),0)
 if h==INVALID:raise ctypes.WinError(ctypes.get_last_error())
 rows=[]
 try:
  while True:
   name=data.StreamName;fh=handle(str(p)+name)
   try:
    x=Standard()
    if not K.GetFileInformationByHandleEx(fh,1,ctypes.byref(x),ctypes.sizeof(x)):raise ctypes.WinError(ctypes.get_last_error())
    rows.append({'name':name,'logical_bytes':x.EndOfFile,'allocated_bytes':x.AllocationSize})
   finally:K.CloseHandle(fh)
   if not K.FindNextStreamW(h,ctypes.byref(data)):
    if ctypes.get_last_error()!=38:raise ctypes.WinError(ctypes.get_last_error())
    break
 finally:K.FindClose(h)
 return rows

def state(p):
 z=p.lstat();h=handle(p)
 try:
  t=Tag()
  if not K.GetFileInformationByHandleEx(h,9,ctypes.byref(t),ctypes.sizeof(t)):raise ctypes.WinError(ctypes.get_last_error())
 finally:K.CloseHandle(h)
 ss=streams(p)
 return {'wof_api':wof_info(p),'path':str(p),'bytes':z.st_size,'inode':z.st_ino,'device':z.st_dev,'nlink':z.st_nlink,'mtime_ns':z.st_mtime_ns,'attrs':z.st_file_attributes,'reparse_tag':hex(t.ReparseTag),'streams':ss,'all_DATA_allocated_bytes':sum(s['allocated_bytes'] for s in ss)}

def content(p):
 h=hashlib.sha256();count=0
 with p.open('rb') as f:
  for line in f:
   h.update(line)
   if line.strip():json.loads(line);count+=1
 return {'sha256':h.hexdigest(),'jsonl_records':count}

def preserve(a,b):
 for k in ['bytes','inode','device','nlink','mtime_ns','sha256','jsonl_records']:assert a[k]==b[k],'preservation failure '+k

def last_event(p):
 with p.open('rb') as f:
  f.seek(max(0,p.stat().st_size-4*2**20));lines=f.read().rstrip().splitlines()
 for line in reversed(lines):
  try:o=json.loads(line)
  except json.JSONDecodeError:continue
  if o.get('timestamp'):
   stamp=o['timestamp'];age=time.time()-datetime.datetime.fromisoformat(stamp.replace('Z','+00:00')).timestamp();assert age>=24*3600,'last actual event is active/recent';return stamp
 raise AssertionError('no actual timestamp in tail; KEEP')

def validate(p,test=False,wof_ok=False):
 assert p.is_absolute() and p.suffix=='.jsonl'
 if not test:
  assert any(r in p.parents for r in ROOTS) and 'memory' not in [x.lower() for x in p.parts]
  loaded=json.loads((OUT/'thread_status_snapshot.json').read_text());active=[i for i,s in loaded if s!='notLoaded'];active.extend(x.stem for x in Path(r'C:\Users\linkang\.codex\thread-writer-locks').glob('*.lock') if len(x.stem)==36)
  active.extend(json.loads(Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口\auto_run_latest.json').read_text(encoding='utf-8-sig')).get('active_sessions',[]));assert not any(i in str(p) for i in active),'active/loaded/locked thread KEEP';last_event(p)
 for q in p.parents:assert not q.lstat().st_file_attributes&1024,'parent link KEEP'
 z=p.lstat();assert z.st_nlink==1 and not z.st_file_attributes&(0x1000|0x4000),'ordinary single-link non-offline file required'
 if z.st_file_attributes&1024:assert wof_ok and state(p)['reparse_tag']==hex(WOF_TAG),'non-WOF link KEEP'
 h=handle(p,True);K.CloseHandle(h)

def compact(p,args):
 # Space for a complete original-sized extra stream plus64MiB; data stays in place.
 assert free()['C']*2**30>=p.stat().st_size+64*2**20,'insufficient peak/rollback headroom'
 print(json.dumps({'operation':args,'file':str(p),'logical_bytes':p.stat().st_size,'C_free_GiB':free()['C']},ensure_ascii=False),flush=True)
 cp=subprocess.run(['compact.exe',*args,'/A','/Q',str(p)],capture_output=True,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
 if cp.returncode:raise RuntimeError('compact rejected/failed '+str(cp.returncode)+' '+cp.stdout.decode('utf-8','replace')[:800]+cp.stderr.decode('utf-8','replace')[:800])
 return {'argv':['compact.exe',*args,'/A','/Q',str(p)],'exit':cp.returncode,'stdout_raw_hex':cp.stdout.hex(),'stderr_raw_hex':cp.stderr.hex()}

def cycle(p,test=False):
 validate(p,test);before={**state(p),**content(p)};assert len(before['streams'])==1,'existing ADS KEEP';record={'path':str(p),'before':before,'free_before_GiB':free()}
 record['compress']=compact(p,['/C','/EXE:LZX']);after={**state(p),**content(p)};preserve(before,after);assert after['reparse_tag']==hex(WOF_TAG) and any(s['name'].lower()==':wofcompresseddata:$data' for s in after['streams']);assert after['all_DATA_allocated_bytes']<before['all_DATA_allocated_bytes']
 record['compressed_first']=after;record['rollback']=compact(p,['/U','/EXE']);back={**state(p),**content(p)};preserve(before,back);assert back['reparse_tag']=='0x0' and len(back['streams'])==1;record['rollback_state']=back
 record['recompress']=compact(p,['/C','/EXE:LZX']);final={**state(p),**content(p)};preserve(before,final);assert final['reparse_tag']==hex(WOF_TAG);record['after']=final;record['all_streams_allocated_saved_bytes']=before['all_DATA_allocated_bytes']-final['all_DATA_allocated_bytes'];assert record['all_streams_allocated_saved_bytes']>0;record['free_after_GiB']=free();record['preservation']='PASS';return record


W=ctypes.WinDLL('Wofutil.dll',use_last_error=True);WF=W.WofIsExternalFile;WF.argtypes=[w.LPCWSTR,ctypes.POINTER(w.BOOL),ctypes.POINTER(w.ULONG),ctypes.c_void_p,ctypes.POINTER(w.ULONG)];WF.restype=ctypes.c_long
def wof_info(p):
 external=w.BOOL();provider=w.ULONG();buf=ctypes.create_string_buffer(256);length=w.ULONG(256);hr=WF(str(p),ctypes.byref(external),ctypes.byref(provider),buf,ctypes.byref(length));assert hr==0,'WofIsExternalFile HRESULT '+hex(hr&0xffffffff)
 return {'HRESULT':0,'isExternal':bool(external.value),'provider':provider.value,'algorithm':int.from_bytes(buf.raw[:4],'little') if external.value and length.value>=4 else None,'info_hex':buf.raw[:min(length.value,32)].hex()}

def verify_wof(p,current):
 info=current['wof_api'];assert info['isExternal'] and info['provider']==2 and info['algorithm']==1,'official API did not confirm FILE/LZX'
 assert 0<current['all_DATA_allocated_bytes']<current['bytes'],'actual all-DATA allocation not smaller than logical bytes'
 return {'official_WOF_API':info,'all_visible_DATA_allocated_bytes':current['all_DATA_allocated_bytes'],'method_calibration':'initial official compact query21802413 logical->15859712 stored exactly equaled FILE_STANDARD_INFO all-stream sum; no locale-dependent parse required'}

def append_journal(name,obj):
 with (OUT/name).open('a',encoding='utf-8') as f:f.write(json.dumps(obj,ensure_ascii=False)+'\n')

def finish_pilot():
 mutex();target=OUT/'wof_lzx_verified_pilot_receipt.json';receipt={'mode':'official WOF FILE/LZX verification plus actual rollback/recompress','before_free_GiB':free(),'errors':[],'deleted_files':0,'moved_files':0}
 def save():receipt['after_free_GiB']=free();target.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 try:
  p=Path(json.loads((OUT/'wof_pilot_readonly_diagnosis.json').read_text(encoding='utf-8'))['path']);validate(p,wof_ok=True);start={**state(p),**content(p)};receipt['initial_compressed']=start;receipt['initial_verified_storage']=verify_wof(p,start);save()
  receipt['rollback']=compact(p,['/U','/EXE']);back={**state(p),**content(p)};preserve(start,back);assert not back['wof_api']['isExternal'];receipt['uncompressed_original']=back;save()
  receipt['recompress']=compact(p,['/C','/EXE:LZX']);after={**state(p),**content(p)};preserve(back,after);receipt['after']=after;receipt['final_verified_storage']=verify_wof(p,after);receipt['actual_allocated_saved_bytes']=back['all_DATA_allocated_bytes']-after['all_DATA_allocated_bytes'];assert receipt['actual_allocated_saved_bytes']>0;save()
  t=OUT/'wof_append_independent_test.jsonl';assert not t.exists();line=(json.dumps({'timestamp':'2000-01-01T00:00:00Z','type':'test','payload':'preservation-test '*256})+'\n').encode();payload=line*256;t.write_bytes(payload);receipt['append_test']={'before':state(t)};receipt['append_test']['compress']=compact(t,['/C','/EXE:LZX']);ct=state(t);receipt['append_test']['compressed']=ct;receipt['append_test']['verified_storage']=verify_wof(t,ct);save()
  extra=b'{"timestamp":"2000-01-01T00:00:01Z","type":"append-test"}\n'
  with t.open('ab') as f:f.write(extra)
  result={**state(t),**content(t)};assert result['sha256']==hashlib.sha256(payload+extra).hexdigest() and result['jsonl_records']==257 and not result['wof_api']['isExternal'];receipt['append_test']['after_append']=result;receipt['append_test']['status']='PASS_transparent_decompression_on_append';receipt['status']='PASS';save();print(json.dumps({'PILOT':'PASS','allocated_saved_bytes':receipt['actual_allocated_saved_bytes'],'append_test':'PASS','free':free()},ensure_ascii=False),flush=True)
 except Exception as e:receipt['status']='STOPPED';receipt['errors'].append(repr(e));save();raise

def batch():
 mutex();assert json.loads((OUT/'wof_lzx_verified_pilot_receipt.json').read_text(encoding='utf-8'))['status']=='PASS'
 inv=json.loads((OUT/'rollout_tail_lznt1_samples.json').read_text(encoding='utf-8'));items=inv['roots'][0]['candidates'];old=json.loads((OUT/'ntfs_pilot_receipt.json').read_text(encoding='utf-8'))['items'][0]['before'];items.append({'path':old['path'],'bytes':old['logical_bytes'],'inode':old['inode'],'mtime_ns':old['mtime_ns']})
 items.extend(json.loads((OUT/'claude_projects_metadata.json').read_text(encoding='utf-8'))['items']);unique={x['path']:x for x in items};items=sorted(unique.values(),key=lambda x:-x['bytes'])
 receipt={'mode':'dormant exact JSONL WOF FILE LZX batch','started':time.strftime('%Y-%m-%d %H:%M:%S'),'before_free_GiB':free(),'items':[],'skipped':[],'errors':[],'actual_all_streams_allocated_saved_bytes':0,'deleted_files':0,'moved_files':0};target=OUT/('wof_lzx_batch_small_receipt.json' if sys.argv[1]=='batch-small' else 'wof_lzx_batch_receipt.json')
 def save():receipt['after_free_GiB']=free();target.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 save()
 for row in items:
  if free()['C']>=2.5:receipt['stop_reason']='C reached2.5GiB';break
  p=Path(row['path'])
  try:
   if wof_info(p)['isExternal']:receipt['skipped'].append({'path':str(p),'reason':'already externally WOF backed KEEP'});continue
   if p.stat().st_size+64*2**20>shutil.disk_usage('C:/').free:receipt['skipped'].append({'path':str(p),'reason':'insufficient peak headroom; preserve'});continue
   try:validate(p)
   except (AssertionError,OSError) as e:receipt['skipped'].append({'path':str(p),'reason':str(e)});continue
   z=p.lstat();assert (z.st_size,z.st_ino,z.st_mtime_ns)==(row['bytes'],row['inode'],row['mtime_ns']),'identity changed since read-only admission'
   before={**state(p),**content(p)};record={'path':str(p),'before':before,'actual_last_event':last_event(p),'free_before_GiB':free()};append_journal('wof_lzx_batch_small_manifest.jsonl' if sys.argv[1]=='batch-small' else 'wof_lzx_batch_manifest.jsonl',{'stage':'BEFORE','record':record});receipt['in_progress']=record;save()
   if before['attrs']&2048:
    record['ordinary_NTFS_uncompress']=compact(p,['/U']);plain={**state(p),**content(p)};preserve(before,plain);record['uncompressed_before_LZX']=plain
   record['compress']=compact(p,['/C','/EXE:LZX']);after={**state(p),**content(p)};preserve(before,after);record['after']=after;record['verified_storage']=verify_wof(p,after);saved=before['all_DATA_allocated_bytes']-after['all_DATA_allocated_bytes'];assert saved>0,'no actual storage saving; stop'
   record['actual_all_streams_allocated_saved_bytes']=saved;record['preservation']='PASS';record['free_after_GiB']=free();receipt['actual_all_streams_allocated_saved_bytes']+=saved;receipt['items'].append(record);receipt.pop('in_progress',None);append_journal('wof_lzx_batch_small_manifest.jsonl' if sys.argv[1]=='batch-small' else 'wof_lzx_batch_manifest.jsonl',{'stage':'AFTER_PASS','record':record});save();print(json.dumps({'file':str(p),'saved_bytes':saved,'done':len(receipt['items']),'C_free_GiB':free()['C'],'preservation':'PASS'},ensure_ascii=False),flush=True)
   if free()['C']>=2 and not (OUT/'C_ge2_ready.json').exists():
    notice={'C_free_GiB':free()['C'],'at':time.strftime('%Y-%m-%d %H:%M:%S'),'safe_controlled_Unity_threshold_reached':True};(OUT/'C_ge2_ready.json').write_text(json.dumps(notice),encoding='utf-8');print(json.dumps({'C_READY_FOR_UI':notice},ensure_ascii=False),flush=True)
  except Exception as e:receipt['errors'].append({'path':str(p),'error':repr(e)});receipt['stop_reason']='STOP_on_permission_policy_or_integrity_error';save();raise
 receipt.setdefault('stop_reason','approved_candidates_exhausted');receipt['finished']=time.strftime('%Y-%m-%d %H:%M:%S');save();print(json.dumps({k:v for k,v in receipt.items() if k not in ['items','skipped']},ensure_ascii=False),flush=True)

if __name__=='__main__':
 assert sys.argv[-1]=='disk_specialist_approved_cleanup.py'
 if sys.argv[1]=='verified-pilot':finish_pilot()
 elif sys.argv[1] in ['batch','batch-small']:batch()
 else:raise ValueError('explicit phase required')
