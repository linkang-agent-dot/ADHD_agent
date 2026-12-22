import sys,json,csv,io,subprocess
from query import ROOT,batch,git
sys.stdout.reconfigure(encoding='utf-8')
opens=json.loads((ROOT/'hw_opens.json').read_text(encoding='utf-8'))
players=sorted([r for r in opens if r['opens']>=2500],key=lambda r:-r['opens'])
assert len(players)==51
ids=','.join("'"+r['user_id']+"'" for r in players)
ref=subprocess.run(['git','-C',r'C:\x3-project','rev-list','-1','--before=2026-10-26T08:34:44Z','origin/master'],capture_output=True,text=True,encoding='utf-8',errors='replace',check=True).stdout.strip()
snapshot={'ref':ref,'players':players}
for name,col,keys in [('HeroClubInteract__HeroClubInteract',1,{'1042'}),('Hero__HeroSkin',0,{'104202','104203'})]:
    rows=list(csv.reader(io.StringIO(git('gdconfig/tsv/'+name+'.tsv',ref)),delimiter='\t'))
    snapshot[name]=[r for r in rows if len(r)>col and r[col] in keys]
paths=['client/Assets/Scripts/UI/Club/HeroClubQtePreviewEntry.cs','client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs']
snapshot['new_entry_existed']={p:subprocess.run(['git','-C',r'C:\x3-project','cat-file','-e',ref+':'+p],capture_output=True).returncode==0 for p in paths}
(ROOT/'hw_interact_config.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
print('HW_SOURCE',ref,'CFG',snapshot['HeroClubInteract__HeroClubInteract'],'ENTRY',snapshot['new_entry_existed'],flush=True)
batch({
 'hw_rank_skin_unlocks':f"SELECT user_id,server_id,created_at,asset_id,change_type,change_count,balance,reason_id,reason_sub_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-10-16' AND '2026-10-26' AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND created_at<TIMESTAMP '2026-10-26 16:34:44' AND user_id IN ({ids}) AND (asset_id IN ('HeroSkin_104202','HeroSkin_104203','Item_5304203','Item_1238','Item_1239') OR lower(reason_id) LIKE '%interact%unlock%') ORDER BY user_id,created_at",
 'hw_interact_click_discovery':f"SELECT control_id,count(*) n,count(distinct user_id) users,min(json_attrs) example FROM iceberg.v1090.ods_pb_user_click WHERE partition_date BETWEEN '2026-10-16' AND '2026-10-26' AND created_at>=TIMESTAMP '2026-10-16 15:46:00' AND created_at<TIMESTAMP '2026-10-26 08:00:00' AND user_id IN ({ids}) AND (lower(control_id) LIKE '%club%' OR lower(control_id) LIKE '%interact%' OR lower(control_id) LIKE '%preview%') GROUP BY 1 ORDER BY n DESC",
 'hw_interact_application_events':f"SELECT event_name,count(*) n,count(distinct user_id) users,min(substr(json_attrs,1,1300)) example FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date BETWEEN '2026-10-16' AND '2026-10-26' AND user_id IN ({ids}) AND (lower(event_name) LIKE '%club%' OR lower(event_name) LIKE '%interact%') GROUP BY 1 ORDER BY n DESC"
})
