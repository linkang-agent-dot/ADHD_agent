import sys,os,json,re,urllib.parse,urllib.request,atexit,time
from pathlib import Path
from PIL import Image
G=Path.home()/'.claude/skills/grfal-api/scripts'
sys.path.insert(0,str(G))
import call_grfal as g
atexit.unregister(g._emit_skill_update_notice)
k=g._cached_access_token()
base=g.get_base_url(None)
W=Path('work/gpt')
def fail(msg):
    s=str(msg).replace(k,'***') if k else str(msg)
    s=re.sub(r'(?i)(bearer\s+|token=|api_key=|signature=)[^&\s"]+',r'\1***',s)
    Path('out/报告.md').write_text('# 极光圣夜馆 · GRFal 停止记录\n\n旧版已移到 out_v1_程序改色/。本轮已停止，未制作替代品。\n\n'+time.strftime('%Y-%m-%d %H:%M:%S')+'　'+str(sys.argv[1:])+'\n\n报错原文（如含凭证则遮蔽）\n\n```text\n'+s+'\n```\n',encoding='utf8')
    print(s[:800]);sys.exit(1)
if __name__=='__main__' and sys.argv[1]=='schema':
    d=g.fetch_tools(base,bearer_token=k)
    if not d.get('tools'):fail(d)
    for n in ['generate_image','remove_background']:
        t=d['tools'][n]
        print(n,list(t['params']),str(t['examples'])[:400])
        for key in ('model','aspect_ratio','resolution','size','image_paths','reference_images','quality'):
            if key in t['params']:print(key,str(t['params'][key])[:600])
    sys.exit()


def state(n):return W/(n+'.json')
def record(n,d):state(n).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
def check(e,n):
    if e.get('success') is False or e.get('status') in ['failed','cancelled','canceled','error'] or (isinstance(e.get('result'),dict) and e['result'].get('success') is False):
        fail(n+' '+str(e))
def submit(n,prompt,refs=[],ar='1:1',cut=False):
    if state(n).exists():return
    params={'image_paths':[]} if cut else {'reference_images':[],'model':'gpt','prompt':prompt,'num_images':1,'aspect_ratio':ar}
    if refs:params=g.inject_files(params,[('image_paths=' if cut else 'reference_images=')+str(f) for f in refs])
    tool='remove_background' if cut else 'generate_image'
    e=g.submit_task(base,tool,params,0,bearer_token=k)
    print(n,e.get('status'),e.get('task_id'),flush=True)
    check(e,n)
    if not e.get('task_id'):fail(str(e))
    record(n,dict(tool=tool,model='gpt' if not cut else 'remove_background',prompt=prompt,refs=list(map(str,refs)),ar=ar,id=e['task_id']))
def fetch(n):
    d=json.loads(state(n).read_text('utf8'))
    if d.get('files'):return True
    e=g.get_task(base,d['id'],bearer_token=k)
    print(n,d['id'],e.get('status'),flush=True)
    check(e,n)
    if e.get('status')!='completed':return False
    r=e['result']
    if isinstance(r,dict):r=r.get('result',r.get('images',r.get('url')))
    if isinstance(r,list) and r and isinstance(r[0],list):r=r[0]
    if isinstance(r,str):r=[r]
    if not r:fail('No image '+n+' '+str(list(e.keys())))
    d['files']=[]
    for i,u in enumerate(r):
        if isinstance(u,dict):u=u.get('url',u.get('image_url'))
        u=urllib.parse.urljoin(base,u)
        h={'Authorization':'Bearer '+k} if urllib.parse.urlsplit(u).netloc==urllib.parse.urlsplit(base).netloc else {}
        try:
            data=urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=100).read()
        except Exception as exc:fail(str(exc))
        import io
        im=Image.open(io.BytesIO(data));im.load()
        f=W/f"{n}_{i}_{im.width}x{im.height}.{im.format.lower()}"
        f.write_bytes(data)
        print(f,im.mode,flush=True);d['files'].append(str(f))
    record(n,d);return True
def raw(n):return json.loads(state(n).read_text('utf8'))['files'][0]
if __name__=='__main__':
    for n in sys.argv[1:]:fetch(n)



