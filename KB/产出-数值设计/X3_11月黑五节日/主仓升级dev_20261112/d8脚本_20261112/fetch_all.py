import json,io,os,subprocess,sys
O=r'C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404\声音\台词_豆包克隆\多语言'
jobs=json.load(io.open(O+r'\jobs.json',encoding='utf-8'))
for n,t in jobs.items():
    p=os.path.join(O,'raw',n+'.wav')
    if os.path.exists(p) or not t: continue
    r=subprocess.run([sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_grfal_fetch.py',t,p,'30','15'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    print(n,r.returncode,(r.stdout+r.stderr).strip()[-160:])
