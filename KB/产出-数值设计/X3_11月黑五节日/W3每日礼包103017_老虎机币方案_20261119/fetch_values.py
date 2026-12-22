from pathlib import Path
import subprocess,json
P=Path(__file__).parent
req={'args':['sheets','+read','--spreadsheet','1gOCYBTtnxUiviDNiGwIX1vMAGRgQIyv76Nmd7ngBDF0','--range','道具表!A1:K1000']}
r=subprocess.run(['node',r'C:\ADHD_agent\scripts\gws_stdin.js'],input=json.dumps(req,ensure_ascii=False).encode('utf-8'),capture_output=True,timeout=120)
(P/'value_table_live_raw.json').write_bytes(r.stdout)
if r.returncode:raise RuntimeError(r.stderr.decode('utf-8','replace')[:1000])
d=json.loads(r.stdout)
print('shape',type(d).__name__,list(d)[:8] if isinstance(d,dict) else len(d))
rows=d['values'] if isinstance(d,dict) and 'values' in d else d
assert isinstance(rows,list)
print('HEAD',rows[:2])
hits=[]
for i,row in enumerate(rows,1):
 if any(str(v) in {'1008','1057','52003','19003'} for v in row):hits.append({'row':i,'cells':row})
(P/'value_table_live_selected.json').write_text(json.dumps({'source_sheet':'1gOCYBTtnxUiviDNiGwIX1vMAGRgQIyv76Nmd7ngBDF0','range':'道具表!A1:K1000','headers':rows[:2],'selected':hits},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(hits,ensure_ascii=False))
