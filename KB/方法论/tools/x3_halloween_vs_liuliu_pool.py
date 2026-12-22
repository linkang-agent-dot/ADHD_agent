import sys,importlib.util,re,os
sys.path.insert(0,r"C:\ADHD_agent\skills\ai-to-sql\scripts")
spec=importlib.util.spec_from_file_location("hw",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw=importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
from _datain_api import execute_sql
DAYS=int(sys.argv[1]); PART=sys.argv[2] if len(sys.argv)>2 else 'arpc'
s94=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'x3_liuliu_pool_servers_94.txt')).read().strip()
hp=sorted(set(hw.load_festival_packs()[0]))
FS=[dict(name="万圣",L="2026-10-16 15:46:00",rl="2026-10-15",srv=re.findall(r"IN \(([0-9, ]+)\)",hw.SERVER_FILTER)[0],pred="o.iap_id IN (%s)"%",".join("'%s'"%p for p in hp),vid=('nightrose_skin02_entrance','nightrose_skin03_entrance'),skin="Item_5304202"),
    dict(name="柳柳",L="2026-09-21 08:00:00",rl="2026-09-20",srv=s94,pred=hw.BENCHMARK_FEST_PRED,vid=('liuliu_skin01_entrance','liuliu_skin02_entrance'),skin="Item_53014")]
N={'ALL':'全部','chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R'}
out={}
for F in FS:
    L=F['L']; K=lambda a='': f"CAST(floor(date_diff('second', TIMESTAMP '{L}', {a}created_at)/86400.0) AS integer)"
    PD=lambda a='': f"{a}partition_date BETWEEN CAST(date(TIMESTAMP '{L}' - INTERVAL '1' DAY) AS varchar) AND CAST(date(TIMESTAMP '{L}' + INTERVAL '{DAYS+1}' DAY) AS varchar)"
    W=lambda a='': f"{a}created_at>=TIMESTAMP '{L}' AND {a}created_at<TIMESTAMP '{L}' + INTERVAL '{DAYS}' DAY"
    RL=f"rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{F['rl']}')"
    if PART=='arpc':
        q=f"""WITH {RL} SELECT {K('o.')} k, COALESCE(rl.rlevel,'nonR') r, count(distinct o.user_id) fp, sum(o.pay_price) frev
        FROM v1090.ods_user_order o LEFT JOIN rl ON o.user_id=rl.user_id WHERE o.pay_status=1 AND {PD('o.')} AND {W('o.')} AND TRY_CAST(o.server_id AS INTEGER) IN ({F['srv']}) AND {F['pred']} GROUP BY 1,2"""
    elif PART=='reach':
        v=" OR ".join(f"strpos(json_attrs,'{x}')>0" for x in F['vid'])
        q=f"""WITH {RL}, act AS (SELECT DISTINCT {K()} k, user_id FROM v1090.ods_user_login WHERE {PD()} AND {W()} AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']})),
        vd AS (SELECT DISTINCT {K()} k, user_id FROM v1090.ods_pb_client_application_log WHERE {PD()} AND {W()} AND event_name='Video_PlaySuccess' AND ({v}))
        SELECT a.k, COALESCE(rl.rlevel,'nonR') r, count(*) dau, count(vd.user_id) reach FROM act a LEFT JOIN vd ON a.k=vd.k AND a.user_id=vd.user_id LEFT JOIN rl ON a.user_id=rl.user_id GROUP BY 1,2"""
    else:
        q=f"""WITH {RL} SELECT k, COALESCE(rl.rlevel,'nonR') r, count(*) skin FROM (SELECT user_id, min({K()}) k FROM v1090.ods_user_asset WHERE {PD()} AND {W()} AND asset_id='{F['skin']}' AND change_type='1' AND TRY_CAST(server_id AS INTEGER) IN ({F['srv']}) GROUP BY 1) s LEFT JOIN rl ON s.user_id=rl.user_id GROUP BY 1,2"""
    for x in execute_sql(q,'TRINO_HF'):
        for key in (x['r'],'ALL'):
            o=out.setdefault((F['name'],x['k'],key),{})
            for c,v in x.items():
                if c not in ('k','r'): o[c]=o.get(c,0)+(v or 0)
for k in range(DAYS):
    print(f"== 开池第{k+1}天 [{PART}]")
    for r in ['ALL','chaoR','daR','zhongR','xiaoR']:
        a=out.get(("万圣",k,r),{}); b=out.get(("柳柳",k,r),{})
        if PART=='arpc': f=lambda x: f"${x.get('frev',0)/max(x.get('fp',0),1):6.1f}({x.get('fp',0)}人)"
        elif PART=='reach': f=lambda x: f"{100*x.get('reach',0)/max(x.get('dau',0),1):5.1f}%"
        else: f=lambda x: f"{x.get('skin',0)}人"
        print(f"  {N[r]:3} 万圣 {f(a):16} 柳柳 {f(b)}")
