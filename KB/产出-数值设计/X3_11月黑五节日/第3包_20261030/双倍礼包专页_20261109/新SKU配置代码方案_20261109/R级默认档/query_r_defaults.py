"""Read-only, reproducible R-tier SKU aggregation. SQL and raw results stay beside this file."""
from pathlib import Path
import concurrent.futures,json,sys,time
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from get_game_info import get_game_info
from query_trino import execute_sql
from rag_search import search_metrics
ROOT=Path(__file__).resolve().parent

def save(name,data):
    (ROOT/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str),encoding='utf-8')

def query(name,sql):
    (ROOT/(name+'.sql')).write_text(sql,encoding='utf-8')
    start=time.time();result=execute_sql(sql,limit=100000,datasource='TRINO_HF')
    assert result['row_count']<100000,'possible truncation'
    result.update(queried_at=time.strftime('%Y-%m-%d %H:%M:%S'),datasource='TRINO_HF',seconds=round(time.time()-start,2))
    save(name,result);print(name,result['row_count'],flush=True)
    return result

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='metadata':
        info=get_game_info();save('permissions',info)
        assert any(str(g.get('game_cd'))=='1090' and g.get('datasource')=='TRINO_HF' for g in info['games'])
        required=['iceberg.v{game_cd}.ods_user_order','iceberg.v{game_cd}.dl_user_rlevel_all_info']
        if not info['full_access']:
            assert all(t in info['tables'] for t in required), 'required table permission missing'
        jobs={
            'order_columns':lambda:query('order_columns','SHOW COLUMNS FROM iceberg.v1090.ods_user_order'),
            'rlevel_columns':lambda:query('rlevel_columns','SHOW COLUMNS FROM iceberg.v1090.dl_user_rlevel_all_info'),
            'rlevel_reference':lambda:save('rlevel_reference',search_metrics('X3 R级 rlevel dl_user_rlevel_all_info 档位 付费分层',game_cds=['1090'],top_n=4))}
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            futures={pool.submit(fn):name for name,fn in jobs.items()}
            failures=[]
            for f in concurrent.futures.as_completed(futures):
                try:f.result()
                except Exception as exc:failures.append((futures[f],str(exc)))
            assert not failures,failures
    else:
        query(mode,(ROOT/(mode+'.sql')).read_text(encoding='utf-8'))
