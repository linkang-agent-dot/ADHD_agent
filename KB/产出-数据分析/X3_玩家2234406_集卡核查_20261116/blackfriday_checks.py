import sys,json,csv,io,subprocess,concurrent.futures,datetime
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
from query import run,ROOT
def git(*args): return subprocess.check_output(['git','-C',r'C:\x3-project',*args],encoding='utf-8')
def source_check():
    cfg=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))['tables']
    items=cfg['Item__Item']; rewards=cfg['Reward__Reward']
    for item in items:
        if item['ID'] not in [str(i) for i in range(230000,230018)]:continue
        gid=item['UseParameter']; rows=[r for r in rewards if r['RewardID']==gid]
        print('PACK',item['ID'],item['Name'],'effect',item['UseEffect'],'gid',gid,'rewards',rows,flush=True)
    for path in ['server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.API.cs','client/Assets/Scripts/CSShared/Common/Endow/EndowHelper.cs','server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Endow.cs']:
        text=git('show','origin/master:'+path)
        (ROOT/Path(path).name).write_text(text,encoding='utf-8')
def latest_sql():
    jobs=[('snapshot_1115',"SELECT asset_id,balance FROM iceberg.v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-11-15' AND user_id='2234406' AND (asset_id LIKE 'Card_%' OR asset_id LIKE 'Item_230%') ORDER BY asset_id"),('login_latest',"SELECT * FROM iceberg.v1090.ods_user_login WHERE partition_date='2026-11-16' AND user_id='2234406' ORDER BY created_at DESC LIMIT 1"),('freshness',"SELECT max(created_at) global_asset_latest,max(CASE WHEN user_id='2234406' THEN created_at END) player_asset_latest FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-16'"),('all_items_1116',"SELECT created_at,server_id,asset_id,change_type,change_count,balance,reason_id,reason_sub_id FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-16' AND user_id='2234406' ORDER BY created_at")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs=[pool.submit(run,*j) for j in jobs]
        for f in concurrent.futures.as_completed(fs):f.result()
def logs(app=False, rawbi=False):
    for day in ['13','14','15','16']:
        start=f'2026-11-{day}T00:00:00+08:00'
        end=(datetime.datetime(2026,11,int(day))+datetime.timedelta(days=1)).strftime('%Y-%m-%dT00:00:00+08:00') if day!='16' else '2026-11-16T11:10:00+08:00'
        expr='{env="prod",type="bi/v1",serverid="2430",tbName="user_asset"} |= "2234406" |~ "2300|Card_"'
        if app:
            expr='{env="prod",type="app/v1",serverid="2430",module="PlayService"} |= "2234406" |~ "UseItem|CardChange|EndowReward|CardBook|ShopCardGallery|UseLimited"'
        if rawbi:
            # BI streams have no serverid label; exact pipe-delimited server/user filters.
            expr='{env="prod",type="bi/v1",tbName="user_asset"} |= "|2430|" |= "|2234406|" |~ "Card_|Item_2300|card_gallary"'
        cmd=['logcli','query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from='+start,'--to='+end,'--limit=1000','--output=jsonl','--quiet',expr]
        cp=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',timeout=90)
        prefix='bi_' if rawbi else ('app_' if app else 'loki_')
        (ROOT/(prefix+'11'+day+'.jsonl')).write_text(cp.stdout,encoding='utf-8')
        (ROOT/(prefix+'11'+day+'_stderr.txt')).write_text(cp.stderr,encoding='utf-8')
        print('LOKI',day,cp.returncode,len(cp.stdout.splitlines()),cp.stderr[:200],flush=True)
if __name__=='__main__':
    {'source':source_check,'sql':latest_sql,'logs':logs,'app':lambda:logs(True),'bi':lambda:logs(rawbi=True)}[sys.argv[1]]()
