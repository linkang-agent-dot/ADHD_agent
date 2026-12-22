import subprocess,json,time,sys,re,urllib.request,os
sys.stdout.reconfigure(encoding='utf-8')
C=r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
OUT=os.path.dirname(os.path.abspath(__file__))
T={'video_upscale_669f2a7d_1790242634':'adina_skin04_obtain_up.mp4','video_upscale_aedf893e_1790242636':'adina_skin04_promo_up.mp4'}
done=set()
for _ in range(120):
    for t,fn in T.items():
        if t in done: continue
        r=subprocess.run([sys.executable,C,'--check-task',t],capture_output=True,text=True,encoding='utf-8',errors='replace').stdout
        m=re.search(r'https?://[^"\s]+\.mp4[^"\s]*',r)
        if '"completed"' in r or m:
            if m:
                urllib.request.urlretrieve(m.group(0),os.path.join(OUT,fn)); print('DONE',t,fn,flush=True)
            else: print('COMPLETED_NO_URL',t,r[-800:],flush=True)
            done.add(t)
        elif '"failed"' in r:
            print('FAILED',t,r[-800:],flush=True); done.add(t)
    if len(done)==len(T): break
    time.sleep(30)
print('END',done)
