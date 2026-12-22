from fetch import *
from collections import Counter
def cli(xs):return ','.join("'"+str(x)+"'" for x in sorted(set(xs)))
p=tsv('Pack__Pack')
ap=tsv('Pack__AchievePack')
ao=tsv('ActvOnline__ActvOnline')
ca=tsv('Pack__ChainPack')
bp=tsv('ActvBattlePassScore__BattlePassScore')
def bpids(x):return bp[ao[x]['ContentID']]['Pack'].split('|')
base={'chain':ca['463']['PackList'].split('|'),'compass':'13017 13039 13018 13019 13020'.split()}
assert ao['102810']['ChainPackID']==ao['102804']['ChainPackID']=='463'
mapping={
'reg':base|{'pass':bpids('1022091'),'piggy':'280003 280006 280007'.split(),'ach':ap['105']['PackList'].split('|')},
'voy':base|{'pass':bpids('102256'),'piggy':'280002 280004 280005'.split(),'ach':ap['110']['PackList'].split('|')},
'nile':{'pass':bpids('102234'),'chain':'210602 210604 210606 210608 210610'.split(),'wheel':'210612 210613 210614 210615'.split(),'decor':'210616 210617 210630 210631 210632'.split()},
}
windows={'reg':(13,17),'nile':(19,28),'voy':(22,28)}
pairs=[]; 
for m,mp in mapping.items():
 for fam,ks in mp.items():
  for k in ks:
   assert k in p,k
   if p[k].get('Price'):pairs.append((m,fam,k))
w=', '.join(f"('{m}',{a},{b})" for m,(a,b) in windows.items())
f=', '.join("('%s','%s','%s')"%row for row in pairs)
mb=s+','+o+f""", mods(m,lo,hi) AS (VALUES {w}), sk(m,f,iap) AS (VALUES {f}),
vs AS (SELECT s.cohort, s.server_id,m,lo,hi FROM s CROSS JOIN mods WHERE s.cohort IN ('complete','recent') AND s.ndays>=hi),
size AS (SELECT cohort,m,count(*) ns,sum(hi-lo+1) sd FROM vs GROUP BY 1,2),
raw AS (
 SELECT vs.cohort, vs.m, o.server_id,o.user_id,d,iap_id,sk.f,cur,pay_price,num
 FROM vs JOIN (SELECT *,1 num FROM o) o ON o.server_id=vs.server_id AND o.d BETWEEN vs.lo AND vs.hi
 LEFT JOIN sk ON sk.m=vs.m AND sk.iap=o.iap_id),
"""
queries['early_voyage_nile_summary']=mb+f"""
roll AS (SELECT cohort,m,sum(pay_price) all_rev,count(DISTINCT {uids}) all_payers,
sum(if(f IS NULL,0,pay_price)) rev,count(DISTINCT if(f IS NULL,NULL,{uids})) buyers,count_if(f IS NOT NULL) orders,
sum(if(f IS NOT NULL AND cur='TOKEN',pay_price,0)) token
FROM raw GROUP BY 1,2)
SELECT roll.*,size.ns,size.sd FROM roll JOIN size ON roll.cohort=size.cohort AND roll.m=size.m ORDER BY 1,2"""
queries['early_voyage_nile_detail']=mb.rstrip().removesuffix(',')+f"""
SELECT cohort,m,f,iap_id AS sku,grouping(iap_id) is_family,sum(pay_price) rev,count(DISTINCT {uids}) buyers,count(*) orders
FROM raw WHERE f IS NOT NULL GROUP BY GROUPING SETS ((cohort,m,f,iap_id),(cohort,m,f)) ORDER BY 1,2,6 DESC"""
queries['early_voyage_nile_daily']=mb.rstrip().removesuffix(',')+f"""
SELECT cohort,m,d,sum(pay_price) all_rev,count(DISTINCT {uids}) all_payers,
sum(if(f IS NULL,0,pay_price)) rev,count(DISTINCT if(f IS NULL,NULL,{uids})) buyers,
count(DISTINCT server_id) ns
FROM raw GROUP BY 1,2,3 ORDER BY 1,2,3"""
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=3) as pool:
  list(pool.map(run,['early_voyage_nile_summary','early_voyage_nile_detail','early_voyage_nile_daily']))
