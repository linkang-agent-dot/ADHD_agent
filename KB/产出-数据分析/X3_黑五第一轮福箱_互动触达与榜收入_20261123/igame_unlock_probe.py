import json,sys
from pathlib import Path
import requests
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
p=Path.home()/'.igame-auth.json'
assert p.exists(),'auth file missing'
a=json.loads(p.read_text(encoding='utf-8-sig'))
h={'Authorization':'Bearer '+a['token'],'clientid':a['clientId'],'gameid':'1090','regionid':'201','origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
mode=sys.argv[1] if len(sys.argv)>1 else 'categories'
if mode=='custom':
    u=json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows'][0]['user_id']
    sid=next(r['sid'] for r in json.loads((ROOT/'bf_opens.json').read_text(encoding='utf-8')) if r['user_id']==u)
    url='https://webgw-cn.tap4fun.com/ark/game_info/'+u+'/custom'
    params={'serverId':sid}
else:
    url='https://webgw-cn.tap4fun.com/ark/game_info/categories';params={}
r=requests.get(url,params=params,headers=h,timeout=45)
print('HTTP',r.status_code)
try:
    d=r.json();(ROOT/('igame_'+mode+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(d,ensure_ascii=False)[:5000])
except Exception:
    print(r.text[:500])
