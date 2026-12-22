import sys,subprocess,time,os
name=sys.argv[1];out=r'D:\X3PrestigeMerge_Handbook_20261120\selftest-1123\shots\%s.png'%name
os.makedirs(os.path.dirname(out),exist_ok=True)
if os.path.exists(out):os.remove(out)
code='UnityEngine.ScreenCapture.CaptureScreenshot(@"%s");return "queued";'%out
subprocess.run([sys.executable,'-X','utf8',r'D:\X3PrestigeMerge_Handbook_20261120\selftest-1123\tools\run.py','-c',code,'shot-'+name],check=True)
for _ in range(40):
    if os.path.exists(out) and os.path.getsize(out)>0: time.sleep(0.5);print(out);break
    time.sleep(0.5)
else: print('NO FILE')
