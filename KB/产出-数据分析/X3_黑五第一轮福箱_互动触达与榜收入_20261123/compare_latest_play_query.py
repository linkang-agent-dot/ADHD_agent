import sys,json
from datetime import datetime,timedelta
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
stage=sys.argv[1]
if stage=='watermark':
    ids=','.join("'"+r['user_id']+"'" for r in json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows'])
    batch({
      'bf_latest_app_watermark':"SELECT max(created_at) max_event_time,max(etl_time) max_etl_time FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date='2026-11-23'",
      'bf_latest_skin_assets':f"SELECT user_id,created_at,asset_id,change_type,change_count,balance FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00' AND user_id IN ({ids}) AND asset_id='HeroSkin_104703' ORDER BY created_at"
    })
elif stage=='events':
    wm=json.loads((ROOT/'bf_latest_app_watermark.json').read_text(encoding='utf-8'))[0]
    m=datetime.fromisoformat(wm['max_event_time'])
    end=min((m+timedelta(seconds=1)).replace(minute=0,second=0,microsecond=0),datetime.now().replace(minute=0,second=0,microsecond=0))
    assert datetime(2026,11,23,16)<=end<=datetime.now()
    hours=(end-datetime(2026,11,23,8)).total_seconds()/3600
    window=dict(watermark=wm,bf_end=end.isoformat(sep=' '),hours=hours,
                hw_end=(datetime(2026,10,26,8)+timedelta(hours=hours)).isoformat(sep=' '))
    (ROOT/'latest_play_window.json').write_text(json.dumps(window,ensure_ascii=False,indent=2),encoding='utf-8')
    ids=','.join("'"+r['user_id']+"'" for r in json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows'])
    filt=f"partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00' AND created_at<TIMESTAMP '{window['bf_end']}' AND user_id IN ({ids}) AND event_name='Video_PlaySuccess' AND json_extract_scalar(json_attrs,'$.urlPath') LIKE '%HeroClubVideo/%104703_interact_%'"
    batch({
      'bf_latest_play_events':f"SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.urlPath') path FROM iceberg.v1090.ods_pb_client_application_log WHERE {filt} ORDER BY user_id,created_at",
      'bf_latest_play_count':f"SELECT count(*) n,count(distinct user_id) users FROM iceberg.v1090.ods_pb_client_application_log WHERE {filt}"
    })
    print(json.dumps(window,ensure_ascii=False))
else:raise ValueError(stage)
