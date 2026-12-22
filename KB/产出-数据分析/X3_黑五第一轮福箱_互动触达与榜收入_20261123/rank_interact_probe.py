import sys,json
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
rs=json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows']
ids=','.join("'"+r['user_id']+"'" for r in rs)
cte=f"""WITH t AS (SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.text') txt FROM iceberg.v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND user_id IN ({ids}) AND event_name='ui_tape' AND json_attrs LIKE '%HeroClubQtePreview%'), l AS (SELECT user_id,created_at,line,split(line,chr(9)) f FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)) """
batch({
 'rank_preview_paths':cte+"SELECT user_id,element_at(f,2) typ,element_at(f,3) win,element_at(f,4) path,count(*) n,min(line) example FROM l WHERE cardinality(f)>=4 AND element_at(f,4) LIKE '%HeroClubQtePreview%' GROUP BY 1,2,3,4 ORDER BY 1,n DESC",
 'daily_schema':'SHOW COLUMNS FROM iceberg.v1090.ods_user_daily',
 'hero_schema':'SHOW COLUMNS FROM iceberg.v1090.ods_user_hero',
 'event_schema':'SHOW COLUMNS FROM iceberg.v1090.ods_user_event'
})
