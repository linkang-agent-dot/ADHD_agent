import ctypes as c,json,sys
from ctypes import wintypes as w
sys.stdout.reconfigure(encoding='utf-8')
k=c.WinDLL('kernel32',use_last_error=True);u=c.WinDLL('user32',use_last_error=True)
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,c.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.GetConsoleWindow.restype=w.HWND;k.GetConsoleTitleW.argtypes=[w.LPWSTR,w.DWORD]
k.ReadConsoleOutputCharacterW.argtypes=[w.HANDLE,w.LPWSTR,w.DWORD,w.DWORD,c.POINTER(w.DWORD)]
k.CloseHandle.argtypes=[w.HANDLE]
class COORD(c.Structure):_fields_=[('X',w.SHORT),('Y',w.SHORT)]
class RECT(c.Structure):_fields_=[('Left',w.SHORT),('Top',w.SHORT),('Right',w.SHORT),('Bottom',w.SHORT)]
class INFO(c.Structure):_fields_=[('size',COORD),('cursor',COORD),('attr',w.WORD),('window',RECT),('maxsize',COORD)]
k.GetConsoleScreenBufferInfo.argtypes=[w.HANDLE,c.POINTER(INFO)]
k.FreeConsole()
for pid in [113620,162324,156080]:
 ok=k.AttachConsole(pid);print('pid',pid,'attach',ok,'err',c.get_last_error())
 if not ok:continue
 title=c.create_unicode_buffer(1024);k.GetConsoleTitleW(title,1024);hw=k.GetConsoleWindow()
 print('title',title.value,'hwnd',hw,'visible',u.IsWindowVisible(hw))
 h=k.CreateFileW('CONOUT$',0x80000000,3,None,3,0,None);i=INFO()
 if k.GetConsoleScreenBufferInfo(h,c.byref(i)):
  print('size',i.size.X,i.size.Y,'cursor',i.cursor.X,i.cursor.Y,'window',i.window.Top,i.window.Bottom)
  b=c.create_unicode_buffer(i.size.X*(i.window.Bottom-i.window.Top+1));n=w.DWORD();pos=(i.window.Top<<16)
  if k.ReadConsoleOutputCharacterW(h,b,len(b),pos,c.byref(n)):
   lines=[b.value[q:q+i.size.X].rstrip() for q in range(0,n.value,i.size.X)]
   print('screen tail',json.dumps(lines[-16:],ensure_ascii=False))
 k.CloseHandle(h);k.FreeConsole()
