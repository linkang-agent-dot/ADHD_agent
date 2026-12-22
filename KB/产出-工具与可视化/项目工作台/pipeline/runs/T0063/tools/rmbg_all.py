import subprocess,json,sys,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
G=r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
U='http://172.20.90.45:6018/api/output/image_generation/2026-12-22/'
M={'A_sack':['17979262169605','17979262034268'],'B_scope':['17979262271744','17979262191822'],'C_musket_dice':['17979262519812','17979262280677'],'D_medallion':['17979262348786','17979262330207']}
done={('A_sack',2):'http://172.20.90.45:6018/api/output/remove_background/2026-12-22/17979263707368_0_0.png'}
def job(k,i,n):
    url=done.get((k,i))
    if not url:
        r=subprocess.run([sys.executable,G,'--tool','remove_background','--params',json.dumps({"image_paths":[U+n+'_0_0.png'],"format":"png"}),'--url','http://172.20.90.45:6018','--public-url','none','--timeout','150','--no-auth-interactive','--sync'],capture_output=True,text=True,timeout=240)
        d=json.loads(r.stdout.strip()); url=d['result'][0][0]
    p=f'raw/{k}/alpha_{i}.png'
    data=urllib.request.urlopen(url,timeout=60).read()
    assert len(data)>1000
    open(p,'wb').write(data); return p,url
with ThreadPoolExecutor(4) as ex:
    fs=[ex.submit(job,k,i,n) for k,v in M.items() for i,n in enumerate(v,1)]
    for f in fs:
        try: print(f.result())
        except Exception as e: print('ERR',e)
