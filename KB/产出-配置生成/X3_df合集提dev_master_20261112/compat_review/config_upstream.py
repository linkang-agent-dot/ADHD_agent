import csv,io,json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;repo=r'C:\x3-project';ref='b8b0c9949532d634daa8a4ba99a5234e88540f0c';csv.field_size_limit(2147483647)
pattern=r'(^|[^0-9])(8501|8502|3749|9201074|9201076)([^0-9]|$)'
def git(*args):return subprocess.check_output(['git','-C',repo,*args])
paths=git('grep','-l','-E',pattern,ref,'--','gdconfig/tsv').decode().splitlines();out=[]
for obj in paths:
    path=obj.split(':',1)[1]
    if '/i18n/' in path:continue
    rows=list(csv.reader(io.StringIO(git('show',obj).decode('utf-8-sig')),delimiter='\t'));hdr=rows[5]
    for row in rows[6:]:
        if not row or not row[0]:continue
        matches=[{'column':hdr[i] if i<len(hdr) else str(i),'value':c} for i,c in enumerate(row) if re.search(pattern,c)]
        if matches:
            out.append({'table':path,'key':row[0],'matches':matches})
(HERE/'config_upstream.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for r in out:
    if not r['table'].endswith(('ActvExchange__ActvExchange.tsv','Reward__Reward.tsv','Item__Item.tsv')):print(json.dumps(r,ensure_ascii=False)[:800])
print('total',len(out))
