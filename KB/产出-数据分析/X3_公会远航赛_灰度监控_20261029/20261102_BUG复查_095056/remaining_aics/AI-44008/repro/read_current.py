"""Run the existing read-only GMGuildRegattaShow once; no arbitrary GM accepted."""
import pathlib,json,datetime as dt,urllib.request,subprocess,hashlib,time
R=pathlib.Path(__file__).resolve().parent
REF='b5630381ff322b0de5f61095bae9b30e3ef39206'
SOURCE='server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.Gm.cs'
source=subprocess.check_output(['git','-C',r'C:\x3-project','show',REF+':'+SOURCE])
(R/'ActivityMeta.GuildRegatta.Gm.cs').write_bytes(source)
text=source.decode('utf-8');method=text[text.index('private ValueTuple<ErrorCode, string> GMGuildRegattaShow()'):]
assert 'GuildRegattaSetTaskProgress' not in method and 'UpdateClientActivityData' not in method
auth=json.loads((pathlib.Path.home()/'.igame-auth.json').read_text(encoding='utf-8-sig'))
assert str(auth.get('gameId'))=='1090'
headers={'authorization':'Bearer '+auth['token'],'clientid':auth['clientId'],'gameid':'1090','regionid':str(auth.get('regionId','201')),'content-type':'application/json','origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
command={'serverIds':'2660','playerIds':'2599280','cmd':'guildregattashow','args':[]}
body={'operateType':3,'gmCommand':[json.dumps(command)]}
def now():return dt.datetime.now().astimezone().isoformat()
def save(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('read_only_audit.json',{'source_ref':REF,'source_path':SOURCE,'source_sha256':hashlib.sha256(source).hexdigest(),'reviewed_method':'GMGuildRegattaShow','method_behavior':'reads fields and builds strings; no state assignment, save, update, reward, event or GM forwarding','request':body,'environment':'prod','boundary':'current state only, not a historical snapshot','started_at':now()})
def request(path,data=None):
 req=urllib.request.Request('https://webgw-cn.tap4fun.com/ark'+path,headers=headers,data=None if data is None else json.dumps(data).encode(),method='GET' if data is None else 'POST')
 with urllib.request.urlopen(req,timeout=45) as response:return json.loads(response.read())
at=now();res=request('/gm-operate/add',body);save('read_only_gm_submit.json',{'at':at,'response':res})
assert res.get('success'), 'GM gateway rejected request; see saved result'
data=res['data'];op=data.get('id') if isinstance(data,dict) else data
print('read-only guildregattashow operation',op,flush=True)
for i in range(5):
 at=now();detail=request('/gm-operate/detail?id='+str(op));save('read_only_gm_detail.json',{'queried_at':at,'operation_id':op,'response':detail})
 contents=(detail.get('data') or {}).get('contents') or []
 if contents:
  print(json.dumps({'queried_at':at,'operation_id':op,'contents':contents},ensure_ascii=False),flush=True)
  break
 time.sleep(2)
else:raise RuntimeError('No GM result yet; inspect operation detail, do not resubmit')
