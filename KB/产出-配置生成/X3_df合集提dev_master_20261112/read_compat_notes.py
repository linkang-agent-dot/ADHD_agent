import json,urllib.request,winreg
from pathlib import Path
here=Path(__file__).resolve().parent/'compat_review';here.mkdir(exist_ok=True)
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
url='https://git.tap4fun.com/api/v4/projects/2859/merge_requests/5483/notes?per_page=100&sort=asc'
with urllib.request.urlopen(urllib.request.Request(url,headers={'PRIVATE-TOKEN':token}),timeout=90) as r:notes=json.load(r)
(here/'MR5483_notes.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2),encoding='utf-8')
for n in notes:
    if 'compat' in n['body'].lower() or 'chenxiaoli' in n.get('author',{}).get('username','').lower():
        print(n['id'],n['created_at'],n.get('author',{}).get('username'));print(n['body'])
