import pathlib,json,datetime as dt,urllib.request,urllib.parse,concurrent.futures,sys
sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(__file__).resolve().parent
a=json.loads((pathlib.Path.home()/'.igame-auth.json').read_text(encoding='utf-8-sig'));assert str(a.get('gameId'))=='1090'
h={'authorization':'Bearer '+a['token'],'clientid':a['clientId'],'gameid':'1090','regionid':str(a.get('regionId','201'))}
def read(name,path,params):
 d={'queried_at':dt.datetime.now().astimezone().isoformat(),'method':'GET','path':path,'params':params}
 try:
  req=urllib.request.Request('https://webgw-cn.tap4fun.com/ark'+path+'?'+urllib.parse.urlencode(params),headers=h)
  with urllib.request.urlopen(req,timeout=30) as r:d.update(http_status=r.status,response=json.loads(r.read()))
 except Exception as e:d.update(error=type(e).__name__+': '+str(e))
 (R/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(name,d.get('http_status',d.get('error')),flush=True)
jobs=[]
for uid in ['2167197','2625964']:
 params={'userId':uid,'status':2,'pageSize':100,'pageIndex':1,'startTime':int(dt.datetime(2026,10,28,tzinfo=dt.timezone.utc).timestamp()*1000),'endTime':int(dt.datetime(2026,11,3,tzinfo=dt.timezone.utc).timestamp()*1000)-1}
 jobs.append((f'platform_orders_{uid}','/order/query_by_user_id',params))
for op in [6994,6995]:
 for endpoint in ['getProcess','detail']:jobs.append((f'gm_existing_{op}_{endpoint}','/gm-operate/'+endpoint,{'id':op}))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 for f in concurrent.futures.as_completed([p.submit(read,*j) for j in jobs]):f.result()
