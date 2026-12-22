import sys
sys.dont_write_bytecode=True
import pathlib,json,datetime as dt,base64,importlib.util,argparse,re
ROOT=pathlib.Path(__file__).parent
TZ=dt.timezone(dt.timedelta(hours=8))
def save(n,d):
 p=ROOT/n
 if p.exists():raise RuntimeError('Refusing overwrite: '+n)
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def loadmod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def auth_check():
 p=pathlib.Path.home()/'.igame-auth.json'
 if not p.exists():raise RuntimeError('Missing auth file')
 a=json.loads(p.read_text(encoding='utf-8'));token=a.get('token','').removeprefix('Bearer ')
 payload=token.split('.')[1];claims=json.loads(base64.urlsafe_b64decode(payload+'='*((-len(payload))%4)))
 now=dt.datetime.now(TZ)
 assert claims.get('systemId')==101,'JWT is not production101'
 assert str(a.get('gameId'))=='1090' and str(a.get('regionId'))=='201','Wrong X3 context'
 assert claims.get('exp',0)>now.timestamp(),'Auth expired'
 return {'auth_exists':True,'jwt_systemId':101,'gameId':1090,'regionId':201,'not_expired':True,'has_clientId':bool(a.get('clientId')),'checked_at':now.isoformat(),'credentials_not_logged':True}
parser=argparse.ArgumentParser();parser.add_argument('--from-page',type=int,default=1);parser.add_argument('--to-page',type=int,default=1);args=parser.parse_args()
assert 1<=args.from_page<=args.to_page<=10
auth=auth_check();save('auth_preflight_pages_'+str(args.from_page)+'_'+str(args.to_page)+'.json',auth)
adapter=loadmod('read_only_adapter',r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控\bug_monitor.py')
old=adapter.existing_module()
for page in range(args.from_page,args.to_page+1):
 body={'pageIndex':page,'pageSize':100,'waitTimeAsc':False};rows=old.ark('/ticket/all/page',body)
 assert isinstance(rows,list),'Expected current verified list API list'
 save('page_'+str(page).zfill(2)+'.json',{'queried_at':dt.datetime.now(TZ).isoformat(),'path':'/ticket/all/page','body':body,'rows':rows})
 stamps={k:[r.get(k) for r in rows if isinstance(r.get(k),(float,int))] for k in ['createdAt','updatedAt']}
 info={'page':page,'rows':len(rows),'first_id':rows[0].get('id') if rows else None,'first_keys':list(rows[0]) if rows else [],'time_bounds':{k:{'min':min(v),'max':max(v),'descending':v==sorted(v,reverse=True)} for k,v in stamps.items() if v}}
 save('page_'+str(page).zfill(2)+'_audit.json',info)
 print(json.dumps(info,ensure_ascii=False),flush=True)
 if len(rows)<100:print('STOP_SHORT_PAGE',flush=True);break
