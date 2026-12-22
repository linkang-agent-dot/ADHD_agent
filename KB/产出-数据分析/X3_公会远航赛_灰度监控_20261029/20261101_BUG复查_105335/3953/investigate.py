import datetime as dt, importlib.util, json, os, pathlib, sys, urllib.request, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parent
TZ=dt.timezone(dt.timedelta(hours=8))
def save(name,data): (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str),encoding='utf8')
if sys.argv[1]=='source':
    base='https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project'
    def get(path):
        req=urllib.request.Request(base+path,headers={'PRIVATE-TOKEN':os.environ['GITLAB_TAP4FUN_TOKEN']})
        return urllib.request.urlopen(req,timeout=90).read()
    branch=json.loads(get('/repository/branches/master'))
    save('master.json',{'sha':branch['commit']['id'],'committed_date':branch['commit']['committed_date'],'checked_at':dt.datetime.now(TZ).isoformat()})
    paths=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','server/GameServer.Hotfix/UnionMeta/Activity/UnionActivityMeta.GuildRegatta.cs','client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs','client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.GuildRegatta.cs']
    for path in paths:
        out=ROOT/'source'/path; out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(get('/repository/files/'+urllib.parse.quote(path,safe='')+'/raw?ref='+branch['commit']['id']))
    print('master',branch['commit']['id'],len(paths),'sources saved')
elif sys.argv[1]=='logs':
    helper=ROOT.parents[1]/'20261030_正式池故障排查'/'post_hotfix_verify.py'
    spec=importlib.util.spec_from_file_location('verify',helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    now=dt.datetime.now(TZ)
    for day in ['2026-10-29','2026-10-30','2026-10-31','2026-11-01']:
        start=dt.datetime.fromisoformat(day+'T00:00:00+08:00'); end=min(start+dt.timedelta(days=1),now)
        if start>=end: continue
        queries={'app':'{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280" |= "GuildRegatta"', 'bi':'{env="prod",type="bi/v1",tbName="user_activity"} |= "2599280" |= "109401"'}
        for name,q in queries.items():
            rows=mod.logs(q,start,end,ROOT/(day+'_'+name+'_focused.json'))
            print(day,name,len(rows),flush=True)
elif sys.argv[1]=='bi':
    sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
    from _datain_api import execute_sql
    sql="SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-01' AND user_id='2599280' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' ORDER BY created_at"
    rows=execute_sql(sql,'TRINO_HF');save('warehouse_activity.json',{'query':sql,'queried_at':dt.datetime.now(TZ).isoformat(),'rows':rows});print(json.dumps(rows,ensure_ascii=False))


