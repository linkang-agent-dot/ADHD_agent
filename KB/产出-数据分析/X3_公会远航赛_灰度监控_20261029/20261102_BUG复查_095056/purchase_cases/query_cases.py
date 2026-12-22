import sys
sys.dont_write_bytecode = True
import pathlib, json, datetime as dt, urllib.request, urllib.parse, os, importlib.util
ROOT = pathlib.Path(__file__).resolve().parent
TZ = dt.timezone(dt.timedelta(hours=8))
def save(name, obj):
    (ROOT/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding='utf8')
def loadmod(name, path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
if sys.argv[1]=='source':
    base='https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project'
    def get(path):
        return urllib.request.urlopen(urllib.request.Request(base+path,headers={'PRIVATE-TOKEN':os.environ['GITLAB_TAP4FUN_TOKEN']}),timeout=90).read()
    branch=json.loads(get('/repository/branches/master'));sha=branch['commit']['id']
    save('master.json',{'sha':sha,'committed_date':branch['commit']['committed_date'],'checked_at':dt.datetime.now(TZ).isoformat()})
    paths=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','client/Assets/Scripts/CSSharedHotfix/Common/Utils/GuildRegattaAlgorithm.cs','client/Assets/Scripts/CSSharedHotfix/Common/Utils/GuildRegattaUtils.cs','client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.GuildRegatta.cs','client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs','gdconfig/tsv/ActvGuildRegatta__ActvGuildRegatta.tsv','gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaLeague.tsv']
    for path in paths:
        output=ROOT/'source'/path;output.parent.mkdir(parents=True,exist_ok=True)
        output.write_bytes(get('/repository/files/'+urllib.parse.quote(path,safe='')+'/raw?ref='+sha))
    print(sha,'sources',len(paths))
elif sys.argv[1]=='warehouse':
    mod=loadmod('monitor',r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控\monitor.py')
    for uid in ['2086290','2531305']:
        where="partition_date BETWEEN '2026-10-30' AND '2026-11-02' AND user_id='"+uid+"'"
        qs={'assets_'+uid:"SELECT created_at_str,server_id,user_id,asset_id,change_type,change_count,reason_id FROM v1090.ods_user_asset WHERE "+where+" AND reason_id='guild_regatta' ORDER BY created_at",'tasks_'+uid:"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+where+" AND activity_type='20' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' ORDER BY created_at",'watermark_'+uid:"SELECT 'asset' source,max(created_at_str) latest FROM v1090.ods_user_asset WHERE "+where+" UNION ALL SELECT 'activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE "+where}
        for name,sql in qs.items():
            rows=mod.query(name,sql,ROOT);print(name,len(rows),json.dumps(rows[-5:],ensure_ascii=False),flush=True)
elif sys.argv[1]=='logs':
    mod=loadmod('verify',r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261030_正式池故障排查\post_hotfix_verify.py')
    now=dt.datetime.now(TZ)
    for uid,server in [('2086290','2280'),('2531305','2580')]:
        for day in ['2026-11-01','2026-11-02']:
            begin=dt.datetime.fromisoformat(day+'T00:00:00+08:00');end=min(begin+dt.timedelta(days=1),now)
            query='{env="prod",type="app/v1",module="PlayService",serverid="'+server+'"} |= "ServerPlayer['+uid+'].ActivityMeta->GuildRegatta"'
            rows=mod.logs(query,begin,end,ROOT/('app_'+uid+'_'+day+'.json'));print(uid,day,len(rows),flush=True)
