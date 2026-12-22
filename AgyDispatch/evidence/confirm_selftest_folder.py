import sys,ctypes as C
sys.path.insert(0,r'C:\ADHD_agent\AgyDispatch')
from plain_console import Console, INPUT, KEY
# Only the ordinary agy process created by our isolated visible-launch test.
pid=162692
c=Console(pid)
try:
 s=c.snapshot();assert 'Do you trust the contents of this project?' in '\n'.join(s['lines'])
 assert any(r'C:\ADHD_agent\AgyDispatch\evidence\probe_workspace' in x for x in s['lines'])
 a=(INPUT*2)()
 for i in range(2):a[i].type=1;a[i].event.key=KEY(not i,1,13,28,'\r',0)
 n=C.c_ulong();assert c.k.WriteConsoleInputW(c.input,a,2,C.byref(n));assert n.value==2
 print('Confirmed trust on isolated self-test folder only')
finally:c.close()
