# 只读 Jira：AI / X3NEW 项目 updated>=11-16，关键词命中折扣券/省省卡/半价券
import json,re,requests,sys,urllib3
from pathlib import Path
urllib3.disable_warnings();sys.stdout.reconfigure(encoding='utf-8')
kw=re.compile(r"折扣券|折扣|省省|半价|优惠券|coupon|voucher|discount|half.?price|скидк|купон|1278|1279|1277|999998|PackAllowance|useDiscount",re.I)
auth=json.loads((Path.home()/'.jira-auth.json').read_text(encoding='utf-8-sig'))
issues=[]
for start in range(0,5000,100):
 r=requests.get('https://jira.tap4fun.com/rest/api/2/search',auth=(auth['user'],auth['token']),params={'jql':'project in (AI,X3NEW) AND updated >= "2026-11-16" ORDER BY created DESC','startAt':start,'maxResults':100,'fields':'summary,description,created,updated,status,comment'},verify=False,timeout=60);r.raise_for_status();d=r.json()
 issues+=d['issues']
 if start+len(d['issues'])>=d['total']:break
hits=[]
for i in issues:
 f=i['fields'];txt=json.dumps({'s':f.get('summary'),'d':f.get('description'),'c':[c.get('body') for c in (f.get('comment') or {}).get('comments',[])]},ensure_ascii=False)
 m=kw.findall(txt)
 if m:hits.append({'key':i['key'],'summary':f.get('summary'),'status':(f.get('status') or {}).get('name'),'created':f.get('created'),'updated':f.get('updated'),'kw':sorted(set(x.lower() for x in m))})
Path(__file__).with_name('j01_jira_hits.json').write_text(json.dumps({'scanned':len(issues),'hits':hits},ensure_ascii=False,indent=1),encoding='utf-8')
print('scanned',len(issues),'hits',len(hits))
for h in hits:print(h['key'],h['status'],h['created'][:16],h['kw'],(h['summary'] or '')[:90])
