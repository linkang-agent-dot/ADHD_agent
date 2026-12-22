import json,requests,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118/evidence');a=json.loads(Path.home().joinpath('.igame-auth.json').read_text(encoding='utf-8'));h={'authorization':'Bearer '+a['token'],'clientid':a['clientId'],'gameid':'1090','regionid':'201','origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
for name,url in [('categories','/game_info/categories'),('custom','/game_info/1022870/custom?serverId=1620')]:
 r=requests.get('https://webgw-cn.tap4fun.com/ark'+url,headers=h,timeout=40);print(name,r.status_code);r.raise_for_status();d=r.json();(p/('igame_'+name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(d,ensure_ascii=False)[:6000])
