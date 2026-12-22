"""Read-only evidence lease using existing specialist process mutex. No delete/move API."""
from pathlib import Path
import sys,os,time,json,hashlib,ctypes,ctypes.wintypes as w,stat,shutil,importlib.util,psutil
OUT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\20261122_网页续做');TAG=sys.argv[1];assert sys.argv[2]=='disk_specialist_approved_cleanup.py'
ROOTS=[Path(r'C:\Users\linkang\AppData\Local\npm-cache\_cacache'),Path(r'C:\Users\linkang\.cache\whisper'),Path(r'C:\Users\linkang\AppData\Local\Temp\et1joa5n')]
K=ctypes.WinDLL('kernel32',use_last_error=True);K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE;K.CloseHandle.argtypes=[w.HANDLE];K.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];K.GetFileInformationByHandleEx.restype=w.BOOL
class S(ctypes.Structure):_fields_=[('AllocationSize',ctypes.c_longlong),('EndOfFile',ctypes.c_longlong),('NumberOfLinks',w.DWORD),('DeletePending',w.BOOLEAN),('Directory',w.BOOLEAN)]
def free():return {d:round(shutil.disk_usage(d+':/').free/2**30,6) for d in 'CDE'}
def meta(p):
 s=p.lstat();return {'inode':s.st_ino,'device':s.st_dev,'bytes':s.st_size,'mtime_ns':s.st_mtime_ns,'attrs':s.st_file_attributes,'nlink':s.st_nlink}
def tree(root,hash_files=False):
 rows=[];stack=[root]
 while stack:
  p=stack.pop();s=p.lstat();assert not s.st_file_attributes&1024,'reparse '+str(p)
  if stat.S_ISDIR(s.st_mode):stack.extend(p.iterdir());continue
  row={'path':str(p),**meta(p)}
  if hash_files:
   h=hashlib.sha256()
   with p.open('rb') as f:
    while b:=f.read(1024*1024):h.update(b)
   row['sha256']=h.hexdigest()
  else:
   h=K.CreateFileW(str(p),0x80000000,0,None,3,0x00200000,None)
   if h==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
   try:
    x=S();assert K.GetFileInformationByHandleEx(h,1,ctypes.byref(x),ctypes.sizeof(x));assert x.NumberOfLinks==1;row['allocated_bytes']=x.AllocationSize
   finally:K.CloseHandle(h)
  rows.append(row)
 rows.sort(key=lambda x:x['path'])
 if hash_files:return {'count':len(rows),'logical_bytes':sum(x['bytes'] for x in rows),'tree_sha256':hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()}
 return rows
res={'scope':[str(p) for p in ROOTS],'authorization':'new explicit human instruction 2026-11-22: 你赶紧修一下，可以删内容; exact3 previously disclosed caches only','before_free_GiB':free(),'items':[],'protected':{},'errors':[],'lease_pid':os.getpid()}
ready=OUT/(TAG+'.ready.json');release=OUT/(TAG+'.release.json');receipt=OUT/(TAG+'.receipt.json')
try:
 spec=importlib.util.spec_from_file_location('guard',Path(r'C:\ADHD_agent\KB\方法论\tools\disk_cleanup_specialist_guard.py'));guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard);assert not guard.blockers(),'other cleanup running'
 ancestors={os.getpid()};proc=psutil.Process()
 while proc.parent():proc=proc.parent();ancestors.add(proc.pid)
 commands=[]
 for proc in psutil.process_iter(['pid','name','cmdline']):
  try:
   if proc.pid not in ancestors:commands.append((proc.pid,proc.info['name'],' '.join(proc.info['cmdline'] or []).replace('/','\\').lower()))
  except (psutil.NoSuchProcess,psutil.AccessDenied):pass
 assert not any('disk_cleanup_specialist_guard.py' in cmd for _,_,cmd in commands),'guard running'
 for root in ROOTS:
  assert root.is_dir() and root.resolve()==root;assert not [(pid,name) for pid,name,cmd in commands if str(root).lower() in cmd],'process references root'
  for q in [root,*root.parents]:assert not q.lstat().st_file_attributes&1024
  rows=tree(root);res['items'].append({'path':str(root),'identity':meta(root),'files':rows,'allocated_bytes':sum(x['allocated_bytes'] for x in rows),'logical_bytes':sum(x['bytes'] for x in rows)})
 for root in [Path(r'C:\Users\linkang\AppData\Local\npm-cache\_npx'),Path(r'C:\Users\linkang\AppData\Local\npm-cache\_logs')]:res['protected'][str(root)]={'root':meta(root),'content':tree(root,True)}
 for root in [Path(r'C:\Users\linkang\AppData\Local\uv'),Path(r'C:\Users\linkang\AppData\Local\Temp\vscode-stable-user-x64'),Path(r'C:\ADHD_agent\.git'),Path(r'D:\_codex_archive\sessions')]:res['protected'][str(root)]={'root':meta(root)}
 ready.write_text(json.dumps({'status':'READY','scope':res['scope'],'items':[{'path':x['path'],'files':len(x['files']),'allocated_bytes':x['allocated_bytes']} for x in res['items']],'lease_pid':os.getpid()},ensure_ascii=False,indent=2),encoding='utf-8')
 deadline=time.monotonic()+180
 while not release.exists() and time.monotonic()<deadline:time.sleep(.2)
 assert release.exists(),'native shell did not release within180s';res['native_result']=json.loads(release.read_text(encoding='utf-8-sig'))
 for row in res['items']:row['currently_absent']=not Path(row['path']).exists()
 res['actual_allocated_bytes_removed']=sum(x['allocated_bytes'] for x in res['items'] if x['currently_absent'])
 for name,before in res['protected'].items():
  root=Path(name);after=meta(root);assert (before['root']['inode'],before['root']['device'])==(after['inode'],after['device']),'protected root identity changed '+name
  if 'content' in before:assert before['content']==tree(root,True),'protected content changed '+name
 res['preservation']='PASS';res['status']='PASS' if all(x['currently_absent'] for x in res['items']) and res['native_result']['status']=='PASS' else 'PARTIAL'
except Exception as e:
 res['errors'].append(repr(e));res['status']='STOPPED'
 if not ready.exists():ready.write_text(json.dumps({'status':'STOPPED','error':repr(e)},ensure_ascii=False),encoding='utf-8')
finally:
 res['after_free_GiB']=free();receipt.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in res.items() if k not in ['items','protected']},ensure_ascii=False),flush=True)