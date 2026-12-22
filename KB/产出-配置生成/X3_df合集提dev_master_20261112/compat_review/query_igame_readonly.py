import datetime,json,urllib.parse,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
auth=json.loads((Path.home()/'.igame-auth.json').read_text(encoding='utf-8'))
headers={'authorization':'Bearer '+auth['token'],'clientid':auth.get('clientId') or auth.get('clientid'),'gameid':'1090','regionid':'201','origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
allrows=[];pages=[];complete=False
for page in range(1,21):
    url='https://webgw-cn.tap4fun.com/ark/activity/list?'+urllib.parse.urlencode({'pageIndex':page,'pageSize':300})
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as r:obj=json.load(r)
    except Exception as e:
        print(type(e).__name__,str(e)[:200]);pages.append({'page':page,'error':str(e)[:200]});break
    if not isinstance(obj.get('data'),list):
        pages.append({'page':page,'shape':type(obj.get('data')).__name__,'response':obj});print('unexpected response',json.dumps(obj,ensure_ascii=False)[:400]);break
    rows=obj['data'];pages.append({'page':page,'count':len(rows),'metadata':{k:v for k,v in obj.items() if k!='data'}})
    ids={r.get('id') for r in allrows}
    if rows and all(r.get('id') in ids for r in rows):pages[-1]['repeated_page']=True;break
    allrows.extend(rows);print('page',page,'rows',len(rows),flush=True)
    if len(rows)<300:complete=True;break
hits=[r for r in allrows if str(r.get('activityConfigId','')).startswith('100721') or str(r.get('activityConfigId','')) in ['108501','108502'] or any(w in str(r.get('name','')) for w in ['钓鱼','Fishing','捕鱼'])]
report={'queried_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'environment':'prod iGame game1090 region201','complete_page_enumeration':complete,'pages':pages,'rows_seen':len(allrows),'hits':hits,'limits':'iGame submitted deployment records are not live per-server memory or player state; no-hit is not proof of never opened.'}
(HERE/'igame_activity_readonly.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('rows',len(allrows),'complete',complete,'hits',len(hits))
for r in hits:print(json.dumps({k:r.get(k) for k in ['id','activityConfigId','name','status','startTime','endTime','servers']},ensure_ascii=False))
