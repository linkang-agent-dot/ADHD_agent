import pathlib,json,datetime as dt,urllib.request
R=pathlib.Path(__file__).resolve().parent
a=json.loads((pathlib.Path.home()/'.igame-auth.json').read_text(encoding='utf-8-sig'))
assert str(a.get('gameId'))=='1090'
h={'authorization':'Bearer '+a['token'],'clientid':a['clientId'],'gameid':'1090','regionid':str(a.get('regionId','201'))}
out={'operation_id':6994,'queried_at':dt.datetime.now().astimezone().isoformat()}
for endpoint in ['getProcess','detail']:
 req=urllib.request.Request('https://webgw-cn.tap4fun.com/ark/gm-operate/'+endpoint+'?id=6994',headers=h)
 with urllib.request.urlopen(req,timeout=30) as r:out[endpoint]=json.loads(r.read())
(R/'read_only_gm_final_status.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'queried_at':out['queried_at'],'statuses':[x['status'] for x in out['getProcess']['data']],'contents':out['detail']['data']['contents']},ensure_ascii=False))
