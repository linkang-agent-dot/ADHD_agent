import urllib.request,json,pathlib,sys,time
ROOT=pathlib.Path(__file__).parent
def invoke(payload,timeout=70):
    req=urllib.request.Request('http://127.0.0.1:21891/invoke',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as f:return json.load(f)
def run(code,name,timeout=70):
    t=time.time();r=invoke({'type':'MCPForUnity.Editor.Tools.ExecuteCode','member':'HandleCommand','kind':'call','args':[{'action':'execute','compiler':'roslyn','code':code}],'argTypes':['Newtonsoft.Json.Linq.JObject']},timeout)
    (ROOT/(name+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    print(name,'elapsed',round(time.time()-t,1),'ok',r.get('ok'),'success',r.get('result',{}).get('success'))
    if not r.get('ok') or not r.get('result',{}).get('success'):print(str(r)[:3000])
    return r
if __name__=='__main__':run(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'),sys.argv[2])
