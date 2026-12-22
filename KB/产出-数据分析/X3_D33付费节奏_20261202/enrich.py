from fetch import *
from collections import Counter
import re
A=tsv('ActvOnline__ActvOnline');P=tsv('Pack__Pack');T=tsv('TimeCycle__TimeCycle')
GROUPS={
'开服基础':['109001','109002','101108','102901','102903','102248','104001','100613'],
'前期常驻活动':['106501','106504','100701','102203','102253'],
'英雄节奏':['100506','104403','103415','101001','101002','101010','102271','104406','104407','104408','102703','100576'],
'海妖节奏':['105591','105592','105901','105904','105922','101050','100575'],
'旧钓鱼':['101702','101703','101704','101705','101706','101707'],
'常规航海':['102804','1022091','101332'],
'尼罗之辉':['100594','101023','101334','101825','102234','105602','105010','10071801'],
'尼罗航行':['102808','102810','102256','101345','101832'],
'钓鱼大师':['10072106','10072113'],
'晚期前置':['103908','103905','103909','100687','103605'],
}
for k,r in A.items():
 st=T.get(r.get('TimeController'),{}).get('StartTime','')
 if r.get('TimeController') in {'5902','5903','5914','571','572','617','694'} or re.search('冠军之路|相片墙|提亚马特|阿斯忒里亚',r.get('_remark','')+r.get('ActvName','')):
  GROUPS.setdefault('其他关键活动',[]).append(k)
calendar_ao={k for k,r in A.items() if r.get('TimeController') in ('','0') and re.search('万圣|黑五|周年|圣诞|感恩|情人节|深海节|世界杯|马戏节|夏日节',r.get('_remark','')+' '+r.get('ActvName',''))}
prior=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/前期付费空档_sql/festival_cfgs.txt')
if prior.is_file(): calendar_ao|=set(re.findall(r'\d+',prior.read_text('utf-8-sig')))
def strlist(xs): return ','.join("'"+str(x)+"'" for x in sorted(set(xs)))
aids={x for ids in GROUPS.values() for x in ids}
cands=aids|calendar_ao
c="try(json_extract_scalar(attribute1,'$.activityCfgID'))"
activity_source=f"""activity_type='0' AND {c} IN ({strlist(cands)})"""
activity_no_cut="""f.created_at < TIMESTAMP '2026-12-02 08:15:00' AND activity_start_time >= s.t0 - INTERVAL '2' DAY
 AND activity_start_time < date_add('day',s.ndays,s.t0) AND activity_end_time> s.t0"""
queries['activity_selected']=s+f"""
SELECT f.server_id,s.cohort,{c} cfg,cast(activity_start_time as varchar) st,cast(activity_end_time as varchar) en,count(DISTINCT user_id) u
FROM v1090.ods_user_activity f JOIN s ON s.server_id=f.server_id WHERE {part} AND {activity_source} AND {activity_no_cut}
GROUP BY 1,2,3,4,5 ORDER BY 1,3,4"""
# Generic SKUs are resolved only if the server had the relevant episode at the moment of purchase.
shared=['130020','130021','280002','280004','280005','207104','207106','207108','207110','207112','207130','13017','13039','13018','13019','13020','1002001','130192','130193']
watch={k:r for k,r in A.items() if r.get('ActvType') in ('22','28','50') and (r.get('GroupId') or k in aids)}
sh_a=set(watch)|cands
queries['shared_orders']=s+f""", inst_raw AS (
SELECT f.server_id,{c} cfg,activity_start_time st,activity_end_time en,count(DISTINCT user_id) u
FROM v1090.ods_user_activity f JOIN s ON s.server_id=f.server_id WHERE {part} AND activity_type='0' AND {c} IN ({strlist(sh_a)}) AND {activity_no_cut}
GROUP BY 1,2,3,4
), inst AS (SELECT * FROM inst_raw WHERE u>=3)
SELECT f.server_id,s.cohort,{age} d,f.iap_id,cast(f.created_at as varchar) ts, f.pay_price rev,
if({money}='TOKEN',f.pay_price,0) token, array_join(array_sort(array_distinct(array_agg(i.cfg) FILTER (WHERE i.cfg IS NOT NULL))),',') aoc
FROM v1090.ods_user_order f JOIN s ON s.server_id=f.server_id
LEFT JOIN inst i ON i.server_id=f.server_id AND f.created_at>=i.st AND f.created_at<=i.en
WHERE f.{part} AND {window} AND f.pay_status=1 AND f.actual_charge>0 AND f.pay_price>0 AND f.iap_id IN ({strlist(shared)})
GROUP BY f.server_id,s.cohort,3,4,5,6,7,f.order_id
ORDER BY 2,3,4,5"""
if __name__=='__main__':
 write('activity_config',{'groups':GROUPS,'calendar':list(sorted(calendar_ao)), 'shared':shared})
 with ThreadPoolExecutor(max_workers=2) as ex:
  list(ex.map(run,sys.argv[1:] or ['activity_selected','shared_orders']))
