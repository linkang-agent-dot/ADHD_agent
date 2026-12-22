import os, sys, json, pathlib, datetime, subprocess, hashlib, winreg, concurrent.futures
sys.stdout.reconfigure(encoding='utf-8')
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql, fetch_games, fetch_tables
if not os.environ.get('DATAIN_API_KEY'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as k:
        os.environ['DATAIN_API_KEY'] = winreg.QueryValueEx(k, 'DATAIN_API_KEY')[0]
SHA = 'ece52c462aeece9fca6828d80be7240aefd13fb7'
def save(name, value):
    (ROOT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
def query(name, sql):
    (ROOT / (name+'.sql')).write_text(sql, encoding='utf-8')
    start = datetime.datetime.now(datetime.timezone.utc)
    result = {'query_start_utc': start.isoformat(), 'datasource': 'TRINO_HF', 'sql_file': name+'.sql'}
    try:
        rows = execute_sql(sql, 'TRINO_HF')
        result.update(rows=rows, row_count=len(rows), possible_truncation=len(rows)>=50000)
        print(name, len(rows), flush=True)
    except Exception as e:
        result['error'] = str(e)
        print(name, str(e)[:300], flush=True)
    result['query_end_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save(name+'.json',result)
def snapshot():
    paths = ['gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/ActvMarble__ActvMarble.tsv',
        'gdconfig/tsv/ActvMarble__ActvMarbleReward.tsv','gdconfig/tsv/ActvMarble__ActvMarbleAngle.tsv',
        'gdconfig/tsv/Item__Item.tsv','gdconfig/tsv/Server__Server.tsv',
        'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs',
        'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.Marble.cs',
        'client/Assets/Scripts/UI/Activity/UIActvMarble.cs',
        'client/Assets/Scripts/UI/ActvMarble/MarbleManager.cs',
        'client/Assets/Scripts/UI/ActvMarble/Marble.cs']
    folder = ROOT/'source'; folder.mkdir(exist_ok=True)
    manifest=[]
    for path in paths:
        b=subprocess.check_output(['git','-C',r'C:\x3-project','show',SHA+':'+path])
        name=('server_' if path.startswith('server/') else 'client_' if path.startswith('client/') else '')+path.rsplit('/',1)[1]
        (folder/name).write_bytes(b)
        manifest.append({'git_path':path,'snapshot':'source/'+name,'commit':SHA,'sha256':hashlib.sha256(b).hexdigest()})
    hist=subprocess.check_output(['git','-C',r'C:\x3-project','log','-1','--format=%H %cI %s','--before=2026-10-31T00:00:00Z',SHA],encoding='utf-8').strip()
    save('source_manifest.json',{'master_snapshot_commit':SHA,'latest_ancestor_before_incident':hist,'files':manifest})
def init():
    games=fetch_games()
    save('games.json',games)
    try:
        tables=fetch_tables()
    except Exception as e:
        save('permissions_error.json',{'error_type':type(e).__name__,'message':'Datain tables metadata read timeout; no API key recorded'})
        raise RuntimeError('Datain tables metadata unavailable; retry init') from None
    save('permissions.json',{'games':games,'tables':tables})
    sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
    from rag_search import search_metrics
    save('metric_reference.json',search_metrics('玩家 资产变动 活动奖励 弹珠',['1090'],3))
    query('asset_columns','SHOW COLUMNS FROM v1090.ods_user_asset')
    query('activity_columns','SHOW COLUMNS FROM v1090.ods_user_activity')
    query('login_columns','SHOW COLUMNS FROM v1090.ods_user_login')
def player():
    # Desired UTC [Oct30 00:00, Nov1 00:00); ODS filtering uses Beijing UTC+8.
    w="a.partition_date BETWEEN '2026-10-30' AND '2026-11-01' AND a.user_id='2077865' AND a.created_at>=TIMESTAMP '2026-10-30 08:00:00' AND a.created_at<TIMESTAMP '2026-11-01 08:00:00'"
    query('player_assets_48h',"SELECT a.created_at,a.created_at_str,a.timestamps,a.time_zone_name,a.server_id,a.user_id,a.event_id,a.asset_id,a.change_type,a.change_count,a.balance,a.reason_id,a.reason_sub_id,a.reason_sub_id_level,a.reason_status,a.session_id,a.event_buffer,a.attribute1,a.activity_id,a.repeat_count,a.partition_date FROM v1090.ods_user_asset a WHERE "+w+" AND (a.asset_id IN ('Item_1214','Item_1215','Item_1216','Item_1217') OR lower(a.reason_id) LIKE '%marble%') ORDER BY a.created_at LIMIT 49999")
    query('player_marble_activity_48h',"SELECT a.created_at,a.created_at_str,a.timestamps,a.time_zone_name,a.server_id,a.user_id,a.event_id,a.activity_id,a.activity_type,a.activity_score,a.activity_step,a.activity_total_step,a.attribute1,a.reason_id,a.session_id,a.repeat_count,a.partition_date FROM v1090.ods_user_activity a WHERE "+w+" AND a.activity_type='17' ORDER BY a.created_at LIMIT 49999")
    query('player_login_48h',"SELECT a.created_at,a.created_at_str,a.timestamps,a.time_zone_name,a.server_id,a.user_id,a.session_id,a.attribute4,a.appversion,a.partition_date FROM v1090.ods_user_login a WHERE "+w+" ORDER BY a.created_at LIMIT 49999")
def loki():
    exe=r'C:\Users\linkang\bin\logcli\logcli.exe'
    windows=[('focus','2026-10-31T00:00:00Z','2026-10-31T01:00:00Z'),('oct30','2026-10-30T00:00:00Z','2026-10-31T00:00:00Z'),('oct31','2026-10-31T00:00:00Z','2026-11-01T00:00:00Z')]
    for name,lo,hi in windows:
        selector='{env="prod",type="app/v1",serverid="2290"} |= "2077865"'
        if name!='focus':
            selector+=' |~ "(?i)marble|LoginReq|PlayerLogin|PlayerLogout|disconnect|OnLogin|OnLogout"'
            name+='_marble_login'
        args=[exe,'query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from='+lo,'--to='+hi,'--limit=1000','--forward','--output=jsonl',selector]
        start=datetime.datetime.now(datetime.timezone.utc).isoformat()
        p=subprocess.run(args,capture_output=True)
        (ROOT/('loki_'+name+'.jsonl')).write_bytes(p.stdout)
        (ROOT/('loki_'+name+'.stderr.txt')).write_bytes(p.stderr)
        count=len(p.stdout.splitlines())
        save('loki_'+name+'.metadata.json',{'query_start_utc':start,'query_end_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'argv':args,'exit_code':p.returncode,'line_count':count,'at_limit':count>=1000})
        print('loki',name,p.returncode,count,flush=True)
def followup():
    w="a.partition_date BETWEEN '2026-10-30' AND '2026-11-01' AND a.user_id='2077865' AND a.created_at>=TIMESTAMP '2026-10-30 08:00:00' AND a.created_at<TIMESTAMP '2026-11-01 08:00:00'"
    query('player_login_48h_corrected',"SELECT a.created_at,a.created_at_str,a.timestamps,a.time_zone_name,a.server_id,a.real_server_id,a.user_id,a.session_id,a.attribute4,a.app_version,a.partition_date FROM v1090.ods_user_login a WHERE "+w+" ORDER BY a.created_at LIMIT 49999")
    query('player_stage_item_1241_48h',"SELECT a.created_at,a.created_at_str,a.timestamps,a.server_id,a.user_id,a.event_id,a.asset_id,a.change_type,a.change_count,a.balance,a.reason_id,a.reason_sub_id,a.session_id,a.attribute1,a.repeat_count FROM v1090.ods_user_asset a WHERE "+w+" AND a.asset_id='Item_1241' ORDER BY a.created_at LIMIT 49999")
    query('asset_count_control_48h',"SELECT a.server_id,a.partition_date,a.reason_id,a.asset_id,a.change_type,count(*) AS row_count,sum(a.change_count) AS quantity FROM v1090.ods_user_asset a WHERE "+w+" AND (a.asset_id IN ('Item_1214','Item_1215','Item_1216','Item_1217') OR lower(a.reason_id) LIKE '%marble%') GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5")
if __name__=='__main__':
    globals()[sys.argv[1]]()
