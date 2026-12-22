"""Reuse corrected frozen daily definitions, retaining per-UID baseline/post totals."""
import concurrent.futures
import csv
import json
from pathlib import Path
from monitor import query,quote,CFG

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'其他任务_行为增长关联_20261031'

def main():
    OUT.mkdir(exist_ok=True)
    queries={}
    metrics=['招募完成水手','治疗完成水手','公会仓库捐献折银币','英雄升星信物','万能信物兑换']
    for kind in ['assets','orders','draw','battle']:
        src=ROOT/'行为增长对比_20261031'/('behavior_'+kind+'_daily_corrected.json')
        original=json.loads(src.read_text(encoding='utf-8'))['query']
        assert original.count(' SELECT u.day,c.cohort')==1
        prefix=original.split(' SELECT u.day,c.cohort')[0]
        assert "2026-10-31 10:00:00" in prefix
        select=" SELECT u.user_id,u.metric,sum(CASE WHEN CAST(u.day AS varchar) BETWEEN '2026-10-22' AND '2026-10-28' THEN u.quantity ELSE 0 END)/7.0 baseline,sum(CASE WHEN CAST(u.day AS varchar)='2026-10-30' THEN u.quantity ELSE 0 END) post,sum(CASE WHEN CAST(u.day AS varchar)='2026-10-31' THEN u.quantity ELSE 0 END) partial_post,sum(CASE WHEN CAST(u.day AS varchar) BETWEEN '2026-10-22' AND '2026-10-28' THEN u.early_quantity ELSE 0 END)/7.0 partial_baseline FROM u JOIN participants p ON p.user_id=u.user_id"
        if kind=='assets':select+=' WHERE u.metric IN ('+quote(metrics)+')'
        queries[kind+'_uid_totals']=prefix+select+' GROUP BY 1,2'
    # Type440 is asset-specific, so the non-diamond consumption tasks are
    # explicitly expanded to their Parameter1 IDs, rather than called diamonds.
    rows=list(csv.reader((ROOT/'config/ActvGuildRegatta__ActvGuildRegattaTask.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    tasks=[dict(zip(rows[5],x)) for x in rows[6:]]
    ids=sorted({'Item_'+x['Parameter1'] for x in tasks if x.get('TaskType')=='440' and x.get('Parameter1')!='1002'})
    pp=json.loads((ROOT/'钻石加速_任务关联_20261031/diamond_uid_daily.json').read_text(encoding='utf-8'))['query']
    cohort=pp.split(' SELECT a.user_id,')[0]
    w=f"a.partition_date BETWEEN '2026-10-22' AND '2026-10-31' AND a.created_at>=TIMESTAMP '2026-10-22 00:00:00' AND a.created_at<TIMESTAMP '2026-10-31 10:00:00' AND a.server_id IN ({quote(CFG['servers'])}) AND a.user_id<>'2105947'"
    val="a.change_type='2' AND a.reason_id NOT IN ('igame','del_item','item_op_activity_close_item_recycle','cfg:cap:recycle','cfg:apply:recycle')"
    queries['other_consumable_uid_totals']=cohort+f" SELECT a.user_id,a.asset_id metric,sum(CASE WHEN CAST(a.created_at AS date) BETWEEN DATE '2026-10-22' AND DATE '2026-10-28' THEN CAST(a.change_count AS double) ELSE 0 END)/7.0 baseline,sum(CASE WHEN CAST(a.created_at AS date)=DATE '2026-10-30' THEN CAST(a.change_count AS double) ELSE 0 END) post FROM v1090.ods_user_asset a JOIN participants p ON p.user_id=a.user_id WHERE {w} AND {val} AND a.asset_id IN ({quote(ids)}) GROUP BY 1,2"
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs={pool.submit(query,n,q,OUT):n for n,q in queries.items()}
        for f in concurrent.futures.as_completed(fs):
            rows=f.result();print(json.dumps({'query':fs[f],'rows':len(rows),'sample':rows[:1]},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
