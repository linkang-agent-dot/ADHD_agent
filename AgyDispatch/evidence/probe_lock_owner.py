import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
class UP(c.Structure):_fields_=[('pid',w.DWORD),('start',w.FILETIME)]
class PI(c.Structure):_fields_=[('process',UP),('app',w.WCHAR*256),('service',w.WCHAR*64),('type',w.DWORD),('status',w.ULONG),('session',w.DWORD),('restartable',w.BOOL)]
r=c.WinDLL('rstrtmgr');r.RmStartSession.argtypes=[c.POINTER(w.DWORD),w.DWORD,w.LPWSTR];r.RmRegisterResources.argtypes=[w.DWORD,w.UINT,c.POINTER(w.LPCWSTR),w.UINT,c.c_void_p,w.UINT,c.c_void_p];r.RmGetList.argtypes=[w.DWORD,c.POINTER(w.UINT),c.POINTER(w.UINT),c.POINTER(PI),c.POINTER(w.DWORD)]
for p in (Path.home()/'.gemini'/'antigravity-cli'/'presence').glob('*.lock'):
 h=w.DWORD(); key=c.create_unicode_buffer(33);assert r.RmStartSession(c.byref(h),0,key)==0
 try:
  files=(w.LPCWSTR*1)(str(p));ret=r.RmRegisterResources(h,1,files,0,None,0,None)
  need=w.UINT();n=w.UINT(20);a=(PI*20)();reason=w.DWORD();ret=r.RmGetList(h,c.byref(need),c.byref(n),a,c.byref(reason));print(p.stem,ret,[(a[i].process.pid,a[i].app) for i in range(n.value)] if ret==0 else [])
 finally:r.RmEndSession(h)
