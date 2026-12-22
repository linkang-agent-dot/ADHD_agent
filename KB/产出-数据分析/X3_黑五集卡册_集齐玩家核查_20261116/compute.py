import sys,json,datetime,collections,re,csv,math,statistics
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
LOAD=lambda n:json.loads((P/(n+'.json')).read_text(encoding='utf-8'))
PREV=P.parent/'X3_玩家2234406_集卡核查_20261116'
cfg=json.loads((PREV/'config.json').read_text(encoding='utf-8'))['tables']
cardcfg={r['Id']:r for r in cfg['CardGallary__CardGallary'] if int(r['Id'])>=11232601}
STAR={k:int(r['Star']) for k,r in cardcfg.items()}
ITEMS=['230012','230013','230016','230017']
CUTOFF=datetime.datetime(2026,11,16,11,18)
candidate=LOAD('candidates'); users=set(candidate['users']); claims=candidate['claims']
orders_by_key={}
for r in LOAD('all_cardbook_orders'):
    if datetime.datetime.fromisoformat(r['created_at'])<=CUTOFF:orders_by_key[(r['user_id'],str(r['order_id']),str(r['iap_id']))]=r
for file in P.glob('all_orders_live*.jsonl'):
    for line in file.read_text(encoding='utf-8').splitlines():
        f=json.loads(line)['line'].split('|')
        ts=datetime.datetime.fromisoformat(f[1])+datetime.timedelta(hours=8)
        if len(f)<19 or ts>CUTOFF or f[11] not in [str(i) for i in range(2081001,2081008)] or f[16]!='1':continue
        r=dict(created_at=ts.isoformat(' ',timespec='microseconds'),user_id=f[4],server_id=f[2],iap_id=f[11],pay_price=float(f[13]),pay_status=1,currency_type=f[14],order_id=f[18])
        orders_by_key.setdefault((r['user_id'],r['order_id'],r['iap_id']),r)
ALL_ORDERS=list(orders_by_key.values())
records={}
def add(r):
    ts=datetime.datetime.fromisoformat(str(r['created_at']))
    if ts>CUTOFF or str(r['user_id']) not in users:return
    x=dict(user=str(r['user_id']),server=str(r['server_id']),time=ts.isoformat(' ',timespec='microseconds'),event=str(r['event_id']),asset=r['asset_id'],ct=str(r['change_type']),qty=int(r['change_count']),balance=int(r['balance']),reason=r['reason_id'] or '',sub=r['reason_sub_id'] or '')
    key=tuple(x[k] for k in ['user','time','event','asset','ct','qty','balance','reason','sub'])
    records.setdefault(key,x)
for r in LOAD('cohort_assets'):add(r)
for file in sorted(P.glob('cohort_live_*.jsonl')):
    for line in file.read_text(encoding='utf-8').splitlines():
        f=json.loads(line)['line'].split('|')
        if len(f)<21 or f[4] not in users:continue
        ts=datetime.datetime.fromisoformat(f[1])+datetime.timedelta(hours=8)
        add(dict(created_at=ts,user_id=f[4],server_id=f[2],event_id=f[3],asset_id=f[16],change_type=f[18],change_count=f[19],balance=f[20],reason_id=f[11],reason_sub_id=f[12]))
byuser=collections.defaultdict(list)
for r in sorted(records.values(),key=lambda r:r['time']):byuser[r['user']].append(r)
complete=[];incomplete=[];ledger=[]
for u,rows in byuser.items():
    first={}
    for r in rows:
        if r['ct']=='1' and r['asset'].startswith('Card_') and r['asset'][5:] in STAR:first.setdefault(r['asset'][5:],r)
    if len(first)!=54:
        incomplete.append(dict(user=u,cards=len(first)));continue
    end=max(r['time'] for r in first.values());start=min(r['time'] for r in first.values())
    before=[r for r in rows if r['time']<=end];events=collections.defaultdict(list)
    for r in before:events[r['event']].append(r)
    own=set(); opens=[]; star_tot=collections.Counter(); star_new=collections.Counter(); sources=collections.Counter(); other_first=collections.Counter(); old_cross=[]
    for eid,ers in sorted(events.items(),key=lambda kv:min(r['time'] for r in kv[1])):
        consumes=[r for r in ers if r['ct']=='2' and r['asset'][5:] in ITEMS and r['asset'].startswith('Item_')]
        outs=[r for r in ers if r['ct']=='1' and r['asset'].startswith('Card_') and r['asset'][5:] in STAR]
        old=[r for r in ers if r['ct']=='2' and r['asset'] in ['Item_'+str(i) for i in range(230000,230007)]]
        if old and outs:old_cross.append(dict(event=eid,old=old,cards=outs))
        news=collections.Counter();tot=collections.Counter();detail=[]
        for r in outs:
            cid=r['asset'][5:];s=STAR[cid];n=int(cid not in own);own.add(cid);tot[s]+=r['qty'];news[s]+=n
            detail.append(dict(card=cid,star=s,qty=r['qty'],new=n,repeats=r['qty']-n))
            if not consumes and n:other_first[r['reason']]+=n
        if consumes:
            if len(consumes)!=1:raise ValueError('Ambiguous item attribution '+u+' '+eid)
            c=consumes[0];star_tot.update(tot);star_new.update(news)
            o=dict(user=u,time=c['time'],event=eid,item=c['asset'][5:],used=c['qty'],cards=sum(tot.values()),new=sum(news.values()),repeat=sum(tot.values())-sum(news.values()),by_star={str(s):dict(total=tot[s],new=news[s],repeat=tot[s]-news[s]) for s in [3,4,5,6]},detail=detail)
            opens.append(o);ledger.append(o)
        for r in ers:
            if r['ct']=='1' and r['asset'] in ['Item_'+s for s in ITEMS]:sources[(r['asset'][5:],r['reason'],r['sub'])]+=r['qty']
    counts={s:sum(o['used'] for o in opens if o['item']==s) for s in ITEMS}
    diamond=sum(r['qty'] for r in before if r['ct']=='2' and r['asset']=='Item_1002' and r['reason']=='shopitem_buy_item' and r['sub'].startswith(('1602_','1603_')))
    orders=[r for r in ALL_ORDERS if r['user_id']==u and datetime.datetime.fromisoformat(r['created_at'])<=datetime.datetime.fromisoformat(end)]
    select_sources=collections.Counter((r['reason'],r['sub']) for r in before if r['ct']=='1' and r['asset']=='Item_230014' for _ in range(r['qty']))
    first_reason_star=collections.Counter((STAR[cid],r['reason']) for cid,r in first.items())
    b,p,o,r=[counts[s] for s in ITEMS]
    misses={3:(1-1/32)**b*(1-.8/32)**p*(1-.7/32)**(2*o)*(1-.6/32)**(2*r),4:(1-1/13)**p*(1-.2/13)**p*(1-.22/13)**(2*o)*(1-.25/13)**(2*r),5:(1-1/6)**o*(1-.08/6)**(2*o)*(1-.1/6)**(2*r),6:(1-1/3)**r*(1-.05/3)**(2*r)}
    pred=sum(n*(1-misses[s]) for s,n in [(3,32),(4,13),(5,6),(6,3)])
    one=dict(user=u,name=claims.get(u,{}).get('name',''),server=rows[-1]['server'],first=start,completed=end,minutes=(datetime.datetime.fromisoformat(end)-datetime.datetime.fromisoformat(start)).total_seconds()/60,counts=counts,boxes=sum(counts.values()),random_cards=sum(star_tot.values()),random_new=sum(star_new.values()),random_repeats=sum(star_tot.values())-sum(star_new.values()),by_star={str(s):dict(total=star_tot[s],new=star_new[s],repeat=star_tot[s]-star_new[s]) for s in [3,4,5,6]},other_first=dict(other_first),sources=[dict(item=k[0],reason=k[1],sub=k[2],qty=v) for k,v in sources.items()],orders=orders,diamond=diamond,box_model_expected_unique=pred,old_cross=old_cross,claim=claims.get(u,{}).get('claim'))
    one.update(select_sources=[dict(reason=k[0],sub=k[1],qty=v) for k,v in select_sources.items()],first_reason_star=[dict(star=k[0],reason=k[1],n=v) for k,v in first_reason_star.items()],box_cash_price=round(sum(float(o['pay_price']) for o in orders),2),skin_bought=any(str(o['iap_id'])=='2081007' for o in orders))
    complete.append(one)
complete.sort(key=lambda r:r['completed'])
progress=LOAD('progress'); participant_users={r['user_id'] for r in progress}
for file in P.glob('recent_cards_*.jsonl'):
    for line in file.read_text(encoding='utf-8').splitlines():
        f=json.loads(line)['line'].split('|');ts=datetime.datetime.fromisoformat(f[1])+datetime.timedelta(hours=8)
        if f[18]=='1' and f[16].startswith('Card_') and f[16][5:] in STAR and ts<=CUTOFF:participant_users.add(f[4])
paidusers={r['user_id'] for r in ALL_ORDERS};skinusers={r['user_id'] for r in ALL_ORDERS if str(r['iap_id'])=='2081007'};passusers={r['user_id'] for r in ALL_ORDERS if str(r['iap_id'])=='2081006'};dailyusers={r['user_id'] for r in ALL_ORDERS if str(r['iap_id']) in [str(i) for i in range(2081001,2081006)]}
paidstats={}
for key,us in [('any_cardbook_order',paidusers),('skin_49_99',skinusers),('pass_19_99',passusers),('daily_pack',dailyusers)]:paidstats[key]=dict(buyers=len(us),completed=sum(r['user'] in us for r in complete),users=sorted(us))
result=dict(cutoff=CUTOFF.isoformat(' '),participants=len(participant_users),completed_count=len(complete),claimed_observed=sum(bool(r['claim']) for r in complete),completed=complete,incomplete_candidates=incomplete,asset_records=len(records),ledger=ledger,paid_paths=paidstats,orders=ALL_ORDERS)
(P/'ground_truth.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for r in complete:print({k:r[k] for k in ['user','name','server','first','completed','minutes','counts','boxes','random_cards','random_repeats','other_first','by_star','box_model_expected_unique','diamond']})
print('TOTAL',len(complete),'PARTICIPANTS',len(participant_users),'CLAIMED',result['claimed_observed'],'INCOMPLETE_CANDIDATES',incomplete)
print('OLDCROSS',[(r['user'],len(r['old_cross'])) for r in complete])
print('PAID_PATHS',{k:{z:v[z] for z in ['buyers','completed']} for k,v in paidstats.items()})
print('EXTRAS',[(r['user'],r['skin_bought'],r['box_cash_price'],r['select_sources'],[x for x in r['first_reason_star'] if x['star']>=5]) for r in complete])
with (P/'集齐玩家逐次开箱.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['UID','北京时间','道具ID','开启数','产卡数','新卡','重复','事件ID','逐星明细','卡ID及数量'])
    for r in ledger:w.writerow([r['user'],r['time'],r['item'],r['used'],r['cards'],r['new'],r['repeat'],r['event'],json.dumps(r['by_star']),json.dumps(r['detail'])])
