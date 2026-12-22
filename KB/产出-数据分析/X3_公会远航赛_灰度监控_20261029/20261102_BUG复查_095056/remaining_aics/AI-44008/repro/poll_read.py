import pathlib,json,datetime as dt,urllib.request,time
R=pathlib.Path(__file__).resolve().parent
auth=json.loads((pathlib.Path.home()/'.igame-auth.json').read_text(encoding='utf-8-sig'))
assert str(auth.get('gameId'))=='1090'
h={'authorization':'Bearer '+auth['token'],'clientid':auth['clientId'],'gameid':'1090','regionid':str(auth.get('regionId','201')),'origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
for i in range(10):
 q=urllib.request.Request('https://webgw-cn.tap4fun.com/ark/gm-operate/detail?id=6994',headers=h)
 with urllib.request.urlopen(q,timeout=30) as x:r=json.loads(x.read())
 record={'queried_at':dt.datetime.now().astimezone().isoformat(),'operation_id':6994,'response':r}
 (R/'read_only_gm_detail.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 contents=(r.get('data') or {}).get('contents') or []
 if any(c.get('returnInfo') or c.get('errMsg') or c.get('status') is False for c in contents):
  print(json.dumps(record,ensure_ascii=False));break
 print('detail pending',i+1,flush=True);time.sleep(3)
