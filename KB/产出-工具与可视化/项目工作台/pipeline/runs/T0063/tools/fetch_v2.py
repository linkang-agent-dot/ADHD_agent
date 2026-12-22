import subprocess,json,sys,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
G=r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'; URL='http://172.20.90.45:6018'
T={'A_sack_v2':'generate_image_826c0333_1797927068','B_scope_v2':'generate_image_63660840_1797927047'}
def run(args,to=240):
    r=subprocess.run([sys.executable,G,*args,'--url',URL,'--public-url','none'],capture_output=True,text=True,timeout=to); return json.loads(r.stdout.strip())
def get(url,p):
    data=urllib.request.urlopen(url,timeout=60).read(); assert len(data)>1000; open(p,'wb').write(data)
def job(k,i,u):
    get(u,f'raw/{k}/native_{i}.png')
    d=run(['--tool','remove_background','--params',json.dumps({"image_paths":[u],"format":"png"}),'--timeout','150','--no-auth-interactive','--sync'])
    get(d['result'][0][0],f'raw/{k}/alpha_{i}.png'); return k,i,u,d['result'][0][0]
jobs=[]
for k,t in T.items():
    d=run(['--check-task',t],60); print(k,d.get('success'),d.get('status'))
    for i,u in enumerate(d['result'],1): jobs.append((k,i,u))
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda a:job(*a),jobs): print(r)
