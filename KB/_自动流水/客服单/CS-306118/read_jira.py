import requests,re,json,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118')
m=Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_jira.md').read_text(encoding='utf-8')
a=re.search(r'curl -u "([^:"]+):([^"\n]+)"',m)
r=requests.get('https://jira.tap4fun.com/rest/api/2/issue/CS-306118',auth=(a[1],a[2]),timeout=45)
print('HTTP',r.status_code)
r.raise_for_status();j=r.json();(p/'evidence/jira_issue.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
f=j['fields'];print(json.dumps({k:v for k,v in f.items() if v and k not in ['attachment','comment','worklog','watches','votes','progress','aggregateprogress']},ensure_ascii=False,indent=2));print('COMMENTS',json.dumps(f.get('comment'),ensure_ascii=False));print('ATTACHMENTS',json.dumps(f.get('attachment'),ensure_ascii=False))
