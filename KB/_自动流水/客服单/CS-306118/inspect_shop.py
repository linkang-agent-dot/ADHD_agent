import csv,json,sys,hashlib,subprocess
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');root=Path(r'C:\x3-project\gdconfig\tsv');p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118')
def read(name):
 rows=list(csv.reader((root/name).open(encoding='utf-8-sig',newline=''),delimiter='\t'));idx=next(i for i,r in enumerate(rows) if r and r[0]=='ID');return [dict(zip(rows[idx],r)) for r in rows[idx+1:] if r and r[0].isdigit()]
for name in ['Shop__ShopCfg.tsv','Shop__ShopGroupCfg.tsv','Shop__ShopItemCfg.tsv']:
 data=read(name);print(name,'KEYS',list(data[0]));print(json.dumps([x for x in data if x.get('ID')=='172' or any('弹珠' in v or '弹弹' in v for v in x.values())],ensure_ascii=False))
print('EX_FOR_CURRENCY',json.dumps([x for x in read('ActvExchange__ActvExchange.tsv') if x.get('NeedItem') in ['1215','1218']],ensure_ascii=False))
print('RECYCLE_REWARD',json.dumps([x for x in read('Reward__Reward.tsv') if x.get('ID') in ['2072','2074']],ensure_ascii=False) if (root/'Reward__Reward.tsv').exists() else 'find reward')
