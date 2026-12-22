import sys,json,re,collections,concurrent.futures,datetime
from pathlib import Path
from query_population import run,P,ASSETS
from query_live import query,NOW
sys.stdout.reconfigure(encoding='utf-8')
def candidates():
    progress={r['user_id']:r for r in json.loads((P/'progress.json').read_text(encoding='utf-8'))}
    recent=collections.defaultdict(set);claims={}
    for file in P.glob('recent_cards_*.jsonl'):
        for line in file.read_text(encoding='utf-8').splitlines():
            f=json.loads(line)['line'].split('|')
            if f[18]=='1' and f[16].startswith('Card_'):recent[f[4]].add(f[16])
    for file in P.glob('claim_*.jsonl'):
        for line in file.read_text(encoding='utf-8').splitlines():
            r=json.loads(line);m=re.search(r'ID\[(\d+)\]-Name\[(.*?)\]-UID',r['line'])
            if m:claims[m[1]]=dict(name=m[2],server_id=r['labels'].get('serverid'),claim=r['timestamp'])
    users=set(claims)|{u for u,r in progress.items() if r['n_cards']==54}
    for u,cs in recent.items():
        if progress.get(u,{}).get('n_cards',0)+len(cs)>=54:users.add(u)
    data=dict(users=sorted(users),claims=claims,recent_card_users=len(recent),recent_distinct_total=sum(map(len,recent.values())))
    (P/'candidates.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('CANDIDATES',data,flush=True)
    return data
def sql():
    us=candidates()['users']; ids=','.join("'"+u+"'" for u in us)
    jobs=[('cohort_assets',f"""SELECT created_at,user_id,server_id,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,event_id
      FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16'
      AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND user_id IN ({ids})
      AND (asset_id IN ({ASSETS}) OR asset_id BETWEEN 'Item_230000' AND 'Item_230020'
      OR reason_id LIKE '%card_gallary%' OR (asset_id='Item_1002' AND reason_id='shopitem_buy_item'))
      ORDER BY user_id,created_at"""),
      ('cohort_orders',f"""SELECT created_at,user_id,server_id,iap_id,pay_price,pay_status,currency_type,order_id
      FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16'
      AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND user_id IN ({ids}) AND pay_status=1 ORDER BY user_id,created_at""")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        fs=[pool.submit(run,*j) for j in jobs if not (P/(j[0]+'.json')).exists()]
        for f in concurrent.futures.as_completed(fs):f.result()
def live():
    us=candidates()['users']; expr='{env="prod",type="bi/v1",tbName="user_asset"} |~ "'+'|'.join(us)+'" |~ "Card_1123|Item_2300|card_gallary|shopitem_buy_item"'
    start=datetime.datetime(2026,11,16,10,tzinfo=NOW.tzinfo);jobs=[]
    while start<NOW:
        end=min(start+datetime.timedelta(minutes=10),NOW);jobs.append(('cohort_live_'+start.strftime('%H%M'),start,end,expr));start=end
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        fs=[pool.submit(query,*j) for j in jobs]
        for f in concurrent.futures.as_completed(fs):f.result()
    print('COHORT_CUTOFF',NOW.isoformat(),flush=True)
def live_orders():
    us=json.loads((P/'candidates.json').read_text(encoding='utf-8'))['users']
    expr='{env="prod",type="bi/v1",tbName="user_order"} |~ "'+'|'.join(us)+'"'
    query('cohort_orders_live',datetime.datetime(2026,11,16,10,tzinfo=NOW.tzinfo),datetime.datetime(2026,11,16,11,18,tzinfo=NOW.tzinfo),expr)
if __name__=='__main__':{'sql':sql,'live':live,'candidates':candidates,'orders':live_orders}[sys.argv[1]]()
