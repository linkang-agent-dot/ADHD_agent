import json,subprocess,sys,os,urllib.request,ssl
G=r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
jobs=dict(a.split("=") for a in sys.argv[1:])  # key=grfal_task_id
ctx=ssl._create_unverified_context()
for k,tid in jobs.items():
    r=subprocess.run([sys.executable,G,"--check-task",tid],capture_output=True,text=True,encoding="utf-8")
    try: j=json.loads(r.stdout[r.stdout.index("{"):])
    except Exception: print(k,"PARSE",r.stdout[:300],r.stderr[:300]); continue
    if not (j.get("success") and j.get("result")): print(k,"not done",str(j)[:200]); continue
    urls=j["result"] if isinstance(j["result"],list) else [j["result"]]
    d=os.path.join("raw",k); os.makedirs(d,exist_ok=True)
    for i,u in enumerate(urls,1):
        p=os.path.join(d,f"native_{i}.png")
        if not os.path.exists(p): open(p,"wb").write(urllib.request.urlopen(u,context=ctx).read())
        print(k,p,u)
