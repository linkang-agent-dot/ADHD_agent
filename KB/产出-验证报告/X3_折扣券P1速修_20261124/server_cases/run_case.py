import sys,json,subprocess,time
tpl=open(r"C:\x3wt\p1_verify\srv_case.tpl",encoding="utf-8").read()
label,setup=sys.argv[1],sys.argv[2]
order=f"qa_p1_{label}_{int(time.time())}"
code=(tpl.replace("__GIFTID__","7709428780588072960").replace("__TIER__",sys.argv[3] if len(sys.argv)>3 else "207104").replace("__PRICE__",sys.argv[4] if len(sys.argv)>4 else "104")
      .replace("__AMOUNT__","3.99").replace("__ORDER__",order).replace("__SETUP__",setup))
f=rf"C:\x3wt\p1_verify\{label}.cs"; open(f,"w",encoding="utf-8").write(code)
r=subprocess.run([sys.executable,"-X","utf8",r"C:\x3-project\.agents\skills\DebugUtils\scripts\telnet_eval.py","--port","26080","--timeout","20","--command-file",f],capture_output=True,text=True,encoding="utf-8",errors="replace")
d=json.loads(r.stdout); open(rf"C:\x3wt\p1_verify\{label}.json","w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=1))
print(order, d.get("ok"), d.get("output","")[:1500])
