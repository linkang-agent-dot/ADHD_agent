"""Read-only diamond/speed-up association; frozen cohort and observation window."""
import concurrent.futures
import csv
import json
from pathlib import Path
from monitor import query,quote,CFG

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'钻石加速_任务关联_20261031'
START='2026-10-29 07:00:00'
END='2026-10-31 10:00:00'

def main():
    OUT.mkdir(exist_ok=True)
    def w(a,start='2026-10-22 00:00:00'):
        return f"{a}.partition_date BETWEEN '{start[:10]}' AND '{END[:10]}' AND {a}.created_at>=TIMESTAMP '{start}' AND {a}.created_at<TIMESTAMP '{END}' AND {a}.server_id IN ({quote(CFG['servers'])}) AND {a}.user_id<>'2105947'"
    tw=w('t',START)+" AND t.activity_type='20' AND json_extract_scalar(t.attribute1,'$.activityCfgID')='109401'"
    cohort="participants AS (SELECT DISTINCT t.user_id FROM v1090.ods_user_activity t WHERE "+tw+")"
    r=list(csv.reader(Path(CFG['source_item_snapshot']).open(encoding='utf-8-sig'),delimiter='\t'))
    items=[dict(zip(r[5],x)) for x in r[6:]]
    speed=[('Item_'+x['ID'],int(x['UseParameter'].split('|')[0])/60) for x in items if x.get('Type')=='5' and x.get('SubType') in ['1','2','3','4','5'] and x.get('UseParameter')]
    vals=','.join(f"('{aid}',{minutes})" for aid,minutes in speed)
    valid="a.reason_id NOT IN ('igame','del_item','item_op_activity_close_item_recycle','cfg:cap:recycle','cfg:apply:recycle')"
    diamond="a.asset_id='Item_1002' AND a.change_type='2' AND "+valid
    scond="((a.change_type='2' AND "+valid+") OR (a.change_type='1' AND a.reason_id IN ('speed_up_return','speed_up_failed_return')))"
    dbase=f"FROM v1090.ods_user_asset a JOIN participants p ON p.user_id=a.user_id WHERE {w('a')} AND {diamond}"
    sbase=f"FROM v1090.ods_user_asset a JOIN participants p ON p.user_id=a.user_id JOIN speed s ON s.asset_id=a.asset_id WHERE {w('a')} AND {scond}"
    queries={
      'task_completions':f"SELECT t.server_id,t.user_id,t.activity_id,CAST(t.created_at AS varchar) created_at,t.attribute1 FROM v1090.ods_user_activity t WHERE {tw}",
      'diamond_uid_daily':f"WITH {cohort} SELECT a.user_id,CAST(a.created_at AS date) day,sum(CAST(a.change_count AS double)) quantity {dbase} GROUP BY 1,2",
      'speed_uid_daily':f"WITH {cohort},speed(asset_id,minutes) AS (VALUES {vals}) SELECT a.user_id,CAST(a.created_at AS date) day,sum(CAST(a.change_count AS double)*s.minutes*IF(a.change_type='2',1,-1)) quantity {sbase} GROUP BY 1,2",
      'diamond_reason_daily':f"WITH {cohort} SELECT CAST(a.created_at AS date) day,a.reason_id,a.reason_sub_id,count(DISTINCT a.user_id) users,sum(CAST(a.change_count AS double)) quantity {dbase} GROUP BY 1,2,3"
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs={pool.submit(query,n,q,OUT):n for n,q in queries.items()}
        for f in concurrent.futures.as_completed(fs):
            rows=f.result();print(json.dumps({'query':fs[f],'rows':len(rows),'sample':rows[:1]},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
