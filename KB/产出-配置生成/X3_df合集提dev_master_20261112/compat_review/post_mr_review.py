import datetime,hashlib,json,urllib.request,winreg
from pathlib import Path
here=Path(__file__).resolve().parent
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    request=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(request,timeout=90) as r:return json.load(r)
body=(here/'兼容自查结论.md').read_text(encoding='utf-8')
receipts=[]
for iid,tip in [(5483,'b8b0c9949532d634daa8a4ba99a5234e88540f0c'),(5490,'743acb4750e0cbebfdce19069d0d5a2907466125')]:
    m=api(f'merge_requests/{iid}');assert m['sha']==tip,'MR source changed: reassess before replying'
    notes=api(f'merge_requests/{iid}/notes?per_page=100&sort=desc')
    same=[n for n in notes if n['body'].rstrip('\n')==body.rstrip('\n')]
    n=same[0] if same else api(f'merge_requests/{iid}/notes','POST',{'body':body})
    actual=api(f"merge_requests/{iid}/notes/{n['id']}")
    assert actual['body'].rstrip('\n')==body.rstrip('\n')
    receipt={'iid':iid,'tip':tip,'mr_state':m['state'],'note_id':n['id'],'note_url':m['web_url']+'#note_'+str(n['id']),'created_at':n['created_at'],'body_sha256':hashlib.sha256(actual['body'].encode()).hexdigest(),'readback_matches':True,'branch_unchanged':True,'posted_now':not bool(same)}
    receipts.append(receipt)
    (here/'mr_review_post_receipts.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False),flush=True)
