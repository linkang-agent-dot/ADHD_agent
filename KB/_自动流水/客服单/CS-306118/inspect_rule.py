import csv,json,subprocess,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118');repo=r'C:\x3-project';out=p/'evidence/config';b=subprocess.run(['git','-C',repo,'show','origin/master:gdconfig/tsv/RuleTips__RuleTips.tsv'],capture_output=True,check=True).stdout;(out/'RuleTips__RuleTips.tsv').write_bytes(b)
rows=list(csv.reader(b.decode('utf-8-sig').splitlines(),delimiter='\t'));i=next(i for i,r in enumerate(rows) if r and r[0]=='ID');print('ruleheader',rows[i]);print('rule',[r for r in rows[i+1:] if r and r[0]=='40004'])
rows=list(csv.reader((out/'i18n__Text__Text.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'));print('event_text',[(r[0],r[3],r[4]) for r in rows[4:] if len(r)>4 and ('TXT_ActvOnline_ActvName_101042' in r[0] or ('40004' in r[0] and 'Rule' in r[0]))])
