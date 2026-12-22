import csv,json,re,requests,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8'); p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118'); root=Path(r'C:\x3-project\gdconfig\tsv')
def read(name):
 rows=list(csv.reader((root/name).open(encoding='utf-8-sig',newline=''),delimiter='\t')); idx=next(i for i,r in enumerate(rows) if r and r[0]=='ID');return [dict(zip(rows[idx],r)) for r in rows[idx+1:] if r and r[0].isdigit()]
ao=read('ActvOnline__ActvOnline.tsv');mar=read('ActvMarble__ActvMarble.tsv');ex=read('ActvExchange__ActvExchange.tsv');items=read('Item__Item.tsv')
for x in ao:
 if x['ID']=='101042' or ('兑换' in str(x) and any(w in str(x) for w in ['弹珠','弹弹','万圣'])):print('AO',json.dumps(x,ensure_ascii=False))
print('MARBLE',json.dumps([x for x in mar if x['ID']=='8511'],ensure_ascii=False))
print('ITEM_KEYS',list(items[0]));print('ITEMS',json.dumps([x for x in items if x['ID'] in ['1214','1215','1217','1218']],ensure_ascii=False))
(p/'evidence/parsed_config_initial.json').write_text(json.dumps({'ao':ao,'mar':mar,'ex':ex,'items_selected':[x for x in items if x['ID'] in ['1214','1215','1217','1218']]},ensure_ascii=False,indent=2),encoding='utf-8')
j=json.loads((p/'evidence/jira_issue.json').read_text(encoding='utf-8')); m=Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_jira.md').read_text(encoding='utf-8');a=re.search(r'curl -u "([^:"]+):([^"\n]+)"',m)
for x in j['fields']['attachment']:
 r=requests.get(x['content'],auth=(a[1],a[2]),timeout=40);r.raise_for_status();(p/'evidence'/x['filename']).write_bytes(r.content)
u='https://tgsus3-assets.cdn.a3games.com/x3-goldus3/character_1022870/aics/8cb3923e-afb9-4b0f-8bf1-ee3cdd12294c';r=requests.get(u,timeout=40);print('original_image_http',r.status_code,r.headers.get('Content-Type'));r.raise_for_status();(p/'evidence/player_original_image.png').write_bytes(r.content)
auth=json.loads(Path.home().joinpath('.igame-auth.json').read_text(encoding='utf-8')); h={'authorization':'Bearer '+auth['token'],'clientid':auth['clientId'],'gameid':'1090','regionid':'201','origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
r=requests.get('https://webgw-cn.tap4fun.com/ark/game_info/1022870/basic',params={'serverId':'1620'},headers=h,timeout=40);print('basic_http',r.status_code);j=r.json();(p/'evidence/igame_basic.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print('BASIC',json.dumps(j,ensure_ascii=False))
