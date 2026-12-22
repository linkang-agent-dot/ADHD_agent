from pathlib import Path
from query import ROOT,query
p=ROOT/'reach_sample.sql'
s=p.read_text(encoding='utf-8')
prefix=s[:s.index('SELECT user_id,day,count_if')]
sql=prefix+"""SELECT coalesce(day,'ALL') d,count(distinct user_id) visitors,
count(distinct CASE WHEN typ='C' AND path LIKE '%/BtnInteractPreview' THEN user_id END) clickers,
count_if(typ='C' AND path LIKE '%/BtnInteractPreview') clicks,count_if(typ='W') visits
FROM f WHERE win='UIActvCrafting' GROUP BY GROUPING SETS ((day),()) ORDER BY d"""
query('reach_aggregate',sql)
