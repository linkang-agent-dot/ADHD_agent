import sys, json, pathlib, datetime, re, requests
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
requests.packages.urllib3.disable_warnings()
OUT=pathlib.Path(__file__).parent
STAMP=datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,x): (OUT/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def jira():
    a=pathlib.Path.home()/'.jira-credentials.json'
    ses=requests.Session(); ses.verify=False
    if a.exists(): ses.headers['Authorization']='Bearer '+json.loads(a.read_text(encoding='utf-8'))['token'].strip()
    else:
        src=pathlib.Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_jira.md').read_text(encoding='utf-8')
        token=re.search(r'linkang:([^"\s]+)',src).group(1); ses.auth=('linkang',token)
    queries=[('uid','text ~ "2077865" ORDER BY created DESC'),('marble','project in (X3NEW,AI,CS) AND text ~ "marble" AND created >= "2026-10-20" ORDER BY created DESC'),('window','project = X3NEW AND created >= "2026-10-20" ORDER BY created DESC'),('stuck','project in (AI,CS) AND component = X3 AND text ~ "stuck" AND created >= "2026-10-28" ORDER BY created DESC')]
    index=[]; candidates={}
    for name,jql in queries:
        pages=[]; start=0
        while True:
            r=ses.get('https://jira.tap4fun.com/rest/api/2/search',params={'jql':jql,'startAt':start,'maxResults':100,'fields':'summary,description,status,assignee,reporter,created,updated,comment,issuelinks,fixVersions,resolution,components'},timeout=45)
            data=r.json(); pages.append(data)
            if r.status_code!=200: break
            for i in data['issues']:
                f=i['fields']; txt=json.dumps(f,ensure_ascii=False)
                if name=='uid' or re.search(r'弹珠|弹弹乐|marble|2077865|左下角',txt,re.I): candidates[i['key']]=i
            start+=len(data['issues'])
            if start>=data['total'] or not data['issues'] or start>=1500: break
        save('jira_search_'+name+'.json',{'queried_at_utc':STAMP,'jql':jql,'pages':pages})
        index.append({'name':name,'jql':jql,'http':r.status_code,'total':data.get('total'),'fetched':start})
        print('jira',name,r.status_code,data.get('total'),start,flush=True)
    save('jira_queries.json',index)
    for k in candidates:
        r=ses.get('https://jira.tap4fun.com/rest/api/2/issue/'+k,params={'expand':'changelog'},timeout=45)
        save(k+'.json',r.json())
        f=r.json().get('fields',{}); print(k,f.get('summary'),(f.get('status') or {}).get('name'),flush=True)
def aics():
    auth=json.loads((pathlib.Path.home()/'.igame-auth.json').read_text(encoding='utf-8'))
    h={'authorization':'Bearer '+auth['token'],'clientid':auth.get('clientId') or auth.get('clientid'),'gameid':str(auth.get('gameId','1090')),'regionid':str(auth.get('regionId','201')),'origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
    ses=requests.Session();ses.verify=False;ses.headers.update(h)
    since=int(datetime.datetime(2026,10,28,tzinfo=datetime.timezone.utc).timestamp()*1000)
    found={}; index=[]
    for page in range(1,61):
        r=ses.post('https://webgw-cn.tap4fun.com/ark/ticket/all/page',json={'pageIndex':page,'pageSize':100,'waitTimeAsc':False},timeout=45)
        d=r.json(); rows=d.get('data') or []
        if not isinstance(rows,list): save('aics_list_error.json',d); print('aics response error',r.status_code,flush=True);break
        index.append({'page':page,'count':len(rows),'maxUpdated':max([t.get('updatedAt') or t.get('createdAt') or 0 for t in rows],default=0)})
        for t in rows:
            uid=str((t.get('deviceInfo') or {}).get('userId'))
            if uid=='2077865': found[t['id']]=t
        if page%5==0: print('aics page',page,'found',len(found),flush=True)
        if not rows or index[-1]['maxUpdated']<since: break
    save('aics_scan.json',{'queried_at_utc':STAMP,'method':'POST /ark/ticket/all/page read-only','body':{'pageIndex':'1..N','pageSize':100,'waitTimeAsc':False},'since_ms':since,'pages':index,'uid':'2077865','found':list(found)})
    for tid,t in found.items():
        r=ses.get('https://webgw-cn.tap4fun.com/ark/ticket-chat/ticket-message-all',params={'ticketId':tid},timeout=45)
        save('aics_'+tid+'.json',{'queried_at_utc':STAMP,'ticket':t,'messages_response':r.json()})
        print('aics',tid,t.get('createdAt'),t.get('status'),flush=True)
        for m in r.json().get('data') or []:
            txt=re.sub('<[^>]+>',' ',m.get('content') or '')
            print(m.get('createdAt'),m.get('sender'),m.get('messageType'),txt[:500],flush=True)
if __name__=='__main__': globals()[sys.argv[1]]()
