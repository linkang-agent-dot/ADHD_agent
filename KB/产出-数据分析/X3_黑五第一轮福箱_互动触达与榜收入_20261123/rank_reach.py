import json,sys
from query import ROOT,query
sys.stdout.reconfigure(encoding='utf-8')
opens=json.loads((ROOT/'bf_opens.json').read_text(encoding='utf-8'))
players=sorted([r for r in opens if r['opens']>=2500],key=lambda r:-r['opens'])
assert len(players)==42
ids=','.join("'"+r['user_id']+"'" for r in players)
sql=f"""WITH t AS (
 SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.text') txt
 FROM iceberg.v1090.ods_pb_user_event
 WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23'
 AND created_at>=TIMESTAMP '2026-11-13 08:00:00'
 AND created_at<TIMESTAMP '2026-11-23 08:00:00'
 AND user_id IN ({ids})
 AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'
), l AS (
 SELECT user_id,created_at,split(line,chr(9)) f
 FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)
), f AS (
 SELECT user_id,created_at,element_at(f,2) typ,element_at(f,3) win,element_at(f,4) path
 FROM l WHERE cardinality(f)>=3
)
SELECT user_id,count(*) observed_lines,count_if(typ='W') visits,
 count_if(typ='C' AND path LIKE '%/BtnInteractPreview') clicks,
 count(distinct CASE WHEN typ='C' AND path LIKE '%/BtnInteractPreview'
 THEN date_format(created_at-INTERVAL '8' HOUR,'%Y-%m-%d') END) click_days,
 min(CASE WHEN typ='C' AND path LIKE '%/BtnInteractPreview' THEN created_at END) first_click
FROM f WHERE win='UIActvCrafting' GROUP BY 1"""
query('rank_reach_raw',sql)
