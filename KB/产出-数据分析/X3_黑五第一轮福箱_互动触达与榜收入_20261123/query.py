import sys, os, json, subprocess, importlib.util, csv, io, ast
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).parent
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

def query(name, sql):
    target = ROOT / (name + '.json')
    (ROOT / (name + '.sql')).write_text(sql, encoding='utf-8')
    rows = execute_sql(sql, 'TRINO_HF')
    target.write_text(json.dumps(rows, ensure_ascii=False, default=str, indent=2), encoding='utf-8')
    print(name, 'rows='+str(len(rows or [])), json.dumps(rows[:3] if rows else [], ensure_ascii=False, default=str)[:1800], flush=True)
    return rows

def git(path, ref='origin/master'):
    return subprocess.run(['git','-C',r'C:\x3-project','show',f'{ref}:{path}'], capture_output=True, text=True, encoding='utf-8', errors='replace',check=True).stdout

def batch(jobs):
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(query,n,s):n for n,s in jobs.items()}
        for f in as_completed(futures):
            try: f.result()
            except Exception as e: print('ERROR',futures[f],str(e),flush=True)

def servers():
    tree=ast.parse(Path(r'C:\ADHD_agent\skills\x3-festival-monitor\x3_blackfriday_daily.py').read_text(encoding='utf-8-sig'))
    return {n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ['_BF_SERVERS','_HW_SERVERS_102']}

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='schema':
        batch({t:'SHOW COLUMNS FROM iceberg.v1090.'+t for t in ['ods_pb_user_click','ods_pb_user_event','ods_user_activity','ods_user_asset','ods_user_order']})
    elif mode=='config':
        names=['ActvOnline__ActvOnline','ActvCrafting__ActvCrafting','Rank__RankCfg','Rank__RankRewardSlotCfg','HeroClubInteract__HeroClubInteract','Pack__Pack']
        for name in names:
            data=git('gdconfig/tsv/'+name+'.tsv')
            (ROOT/(name+'.tsv')).write_text(data,encoding='utf-8')
            rows=[x.split('\t') for x in data.splitlines()]
            print(name,'HEADER',json.dumps(rows[:5],ensure_ascii=False)[:11000])
            wanted=[r for r in rows[5:] if (r and r[0] in ['101047','104703','1047']) or (len(r)>1 and ('黑五' in r[1] or '艾琳娜' in r[1]))]
            print('ROWS',json.dumps(wanted,ensure_ascii=False)[:16000])
    elif mode=='sql':
        p=Path(sys.argv[2]); query(p.stem,p.read_text(encoding='utf-8'))
    elif mode=='inspect':
        for name,keys,col in [('ActvOnline__ActvOnline',{'101047'},0),('ActvCrafting__ActvCrafting',{'1047'},0),('Rank__RankCfg',{'2034','2035'},0),('Rank__RankRewardSlotCfg',{'2034','2035'},1),('HeroClubInteract__HeroClubInteract',{'104703'},2)]:
            rows=list(csv.reader(io.StringIO((ROOT/(name+'.tsv')).read_text(encoding='utf-8')),delimiter='\t'))
            print(name,'fields',rows[5] if len(rows[5])>3 else rows[:8])
            print('MATCH',[r for r in rows if len(r)>col and r[col] in keys])
    elif mode=='explore':
        batch({
          'click_discovery':"SELECT control_id,from_page_id,to_page_id,count(*) n,count(distinct user_id) users,min(created_at) first_t,max(created_at) last_t,min(json_attrs) example FROM iceberg.v1090.ods_pb_user_click WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND (lower(control_id) LIKE '%interact%' OR lower(control_id) LIKE '%preview%' OR lower(from_page_id) LIKE '%craft%' OR lower(to_page_id) LIKE '%craft%') GROUP BY 1,2,3 ORDER BY n DESC LIMIT 100",
          'event_discovery':"SELECT event_name,count(*) n,min(json_attrs) example FROM iceberg.v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND (lower(event_name) LIKE '%video%' OR lower(event_name) LIKE '%qte%' OR lower(event_name) LIKE '%interact%') GROUP BY 1 ORDER BY n DESC LIMIT 60",
          'activity_instances':"SELECT activity_id,activity_type,min(activity_start_time) start_t,max(activity_end_time) end_t,min(created_at) first_t,max(created_at) last_t,count(distinct server_id) servers,count(distinct user_id) users,min(attribute1) attrs FROM iceberg.v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND attribute1 LIKE '%101047%' GROUP BY 1,2 ORDER BY first_t LIMIT 30"
        })
    elif mode=='probe2':
        batch({
          'tape_entry_probe':"SELECT event_name,count(*) n,count(distinct user_id) users,min(created_at) first_t,max(created_at) last_t,min(json_attrs) example FROM iceberg.v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND (json_attrs LIKE '%BtnInteractPreview%' OR json_attrs LIKE '%HeroClubQtePreview%') GROUP BY 1",
          'videos_probe':"SELECT event_name,json_extract_scalar(json_attrs,'$.urlPath') path,count(*) n,count(distinct user_id) users,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND (json_attrs LIKE '%elina%' OR json_attrs LIKE '%104703%') AND event_name LIKE 'Video_%' GROUP BY 1,2 ORDER BY n DESC LIMIT 60",
          'tape_schema_sample':"SELECT event_name,count(*) n,min(json_attrs) example FROM iceberg.v1090.ods_pb_user_event WHERE partition_date='2026-11-22' AND event_name IN ('ui_win','ui_tape') GROUP BY 1"
        })
    elif mode=='stats':
        sv=servers()
        jobs={}
        for label,svkey,a,b,key,sku in [
            ('bf','_BF_SERVERS','2026-11-13 08:00:00','2026-11-23 08:00:00','Item_1242',[212140,212142,212144,212146,212148,212150,130109,130110,130111,130112,130113,130114,130115]),
            ('hw','_HW_SERVERS_102','2026-10-16 15:46:00','2026-10-26 08:00:00','Item_1234',[212002,212004,212006,212008,212010,212012,130086,130087,130088,130089,130090,130084,130085])]:
            win=f"partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND try_cast(server_id AS integer) IN ({sv[svkey]})"
            ids=','.join("'"+str(i)+"'" for i in sku)
            jobs[label+'_payments']=f"SELECT user_id,max(server_id) sid,sum(pay_price) game_rev,sum(CASE WHEN iap_id IN ({ids}) THEN pay_price ELSE 0 END) box_rev,count_if(iap_id IN ({ids})) box_orders FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win} GROUP BY 1"
            jobs[label+'_opens']=f"SELECT user_id,max(server_id) sid,sum(change_count) opens FROM iceberg.v1090.ods_user_asset WHERE {win} AND asset_id='{key}' AND change_type='2' AND reason_id='activity_crafting' GROUP BY 1"
            jobs[label+'_sku']=f"SELECT iap_id,sum(pay_price) revenue,count(distinct user_id) users,count(*) orders FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND {win} GROUP BY 1 ORDER BY revenue DESC"
        jobs['bf_activity_rank']=f"SELECT activity_type,activity_rank_type,count(*) n,count(distinct user_id) users,min(activity_rank) min_rank,max(activity_rank) max_rank,max(activity_score) max_score,max(activity_step) max_step,min(attribute1) attrs FROM iceberg.v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND json_extract_scalar(attribute1,'$.activityCfgID')='101047' GROUP BY 1,2"
        batch(jobs)
    elif mode=='rewards':
        for name in ['Reward__Reward','HeroSkin__HeroSkin']:
            try:
                txt=git('gdconfig/tsv/'+name+'.tsv')
                (ROOT/(name+'.tsv')).write_text(txt,encoding='utf-8')
                rows=list(csv.reader(io.StringIO(txt),delimiter='\t'))
                wanted={'104702','104703'} if name.startswith('HeroSkin') else {str(x) for x in range(67021,67039)}
                print(name,'HEADER',rows[5])
                print('ROWS',[r for r in rows if r and r[0] in wanted])
            except Exception as e: print(e)
    elif mode=='reach':
        sv=servers()['_BF_SERVERS']
        filt=f"partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND sid IN ({sv})"
        cte=f"""WITH t AS (SELECT user_id,sid,created_at,json_extract_scalar(json_attrs,'$.t0') t0,json_extract_scalar(json_attrs,'$.text') txt FROM iceberg.v1090.ods_pb_user_event WHERE {filt} AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'), l AS (SELECT user_id,sid,created_at,t0,split(line,chr(9)) f FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)), f AS (SELECT *,date_format(created_at-INTERVAL '8' HOUR,'%Y-%m-%d') day,element_at(f,2) typ,element_at(f,3) win,element_at(f,4) path FROM l WHERE cardinality(f)>=3) """
        click="typ='C' AND win='UIActvCrafting' AND path LIKE '%/BtnInteractPreview'"
        batch({
            'reach_daily':cte+f"SELECT coalesce(day,'ALL') d,count(distinct user_id) visitors,count(distinct CASE WHEN {click} THEN user_id END) clickers,count_if({click}) clicks,count_if(typ='W') visits FROM f WHERE win='UIActvCrafting' GROUP BY GROUPING SETS ((day),()) ORDER BY d",
            'reach_clickers':cte+f"SELECT user_id,min(created_at) first_click,count(*) clicks FROM f WHERE {click} GROUP BY 1",
            'reach_paths':cte+"SELECT typ,win,path,count(*) n,count(distinct user_id) users FROM f WHERE win='UIActvCrafting' AND (path LIKE '%Preview%' OR path LIKE '%Qte%' OR path LIKE '%QTE%') GROUP BY 1,2,3 ORDER BY n DESC LIMIT 50"
        })
