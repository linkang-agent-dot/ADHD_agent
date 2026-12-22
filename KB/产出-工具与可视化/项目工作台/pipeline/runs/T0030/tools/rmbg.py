import json,subprocess,sys,os,urllib.request,ssl
G=r"C:\Users\linkang\.agents\skills\grfal-api\scripts\call_grfal.py"
ctx=ssl._create_unverified_context()
def call(args):
    r=subprocess.run([sys.executable,G]+args,capture_output=True,text=True,encoding="utf-8")
    return json.loads(r.stdout[r.stdout.index("{"):r.stdout.rindex("}")+1])
for k,tid in (a.split("=") for a in sys.argv[1:]):
    j=call(["--check-task",tid])
    if not (j.get("success") and j.get("result")) or j.get("status")=="running": print(k,"not done",j.get("progress")); continue
    urls=j["result"] if isinstance(j["result"],list) else [j["result"]]
    d=os.path.join("raw",k); os.makedirs(d,exist_ok=True)
    for i,u in enumerate(urls,1):
        p=os.path.join(d,f"native_{i}.png")
        if not os.path.exists(p): open(p,"wb").write(urllib.request.urlopen(u,context=ctx).read())
        q=os.path.join(d,f"alpha_{i}.png")
        if os.path.exists(q): print(k,q,"exists"); continue
        rj=call(["--tool","remove_background","--params",json.dumps({"image_paths":[u]}),"--sync","--timeout","300"])
        ru=rj.get("result")
        while isinstance(ru,list): ru=ru[0] if ru else None
        if isinstance(ru,dict): ru=ru.get("url") or ru.get("result")
        if not ru: print(k,i,"RMBG FAIL",rj); continue
        open(q,"wb").write(urllib.request.urlopen(ru,context=ctx).read()); print(k,q)
