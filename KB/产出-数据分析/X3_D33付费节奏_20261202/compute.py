from collections import Counter, defaultdict
from statistics import median
from enrich import *
def load(n): return json.loads((ROOT/'sql'/f'{n}.json').read_text('utf-8-sig'))
def dump(n,x): (ROOT/n).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
CATS = {
 'onboard':['开服破冰','#21b8a0'], 'hero':['英雄与皮肤','#4d87ec'],
 'siren':['海妖（含养成）','#8870e2'], 'ongoing':['常驻与周期补给','#40a887'],
 'normal':['其他非节日商品','#89a7c4'], 'nile':['尼罗之辉','#efa638'],
 'voy':['尼罗航行','#da705b'], 'calendar':['其他节日标记','#e38bb1'],
 'unknown':['归因待核','#adb2b8'],
}
COHORTS={'complete': ['最近完整样本','2900–3050',16], 'historic':['历史参照','2600–2890',30], 'recent':['11–12 月新服','3060–3210',16]}
ST=[(1,3),(4,7),(8,13),(14,15),(16,18),(19,21),(22,27),(28,32),(33,33)]
TITLE=['开服破冰','基础养成接棒','英雄上新与常规航海','提亚马特首发','上新退潮 / 候选开场','尼罗之辉开场','尼罗航行与竞品项并跑','阿斯忒里亚与 30 留','D33 边界']
TITLE[6]='尼罗航行与常驻活动并跑'
dim={str(x['iap_id']):x for x in load('dim_iap')}
bp=tsv('ActvBattlePassScore__BattlePassScore')
nile=set(map(str,list(range(210601,210618))+[210630,210631,210632]))
ony=set('10000 10001 10002 10009 10010 10011 2025001 2025002 2025003 2025004 2025005 2025006 130040 130041'.split())
voy_unique={'130055','130056'}|set(map(str,range(2808012,2808023)))
roll=set('207104 207106 207108 207110 207112 207130 13017 13039 13018 13019 13020 280002 280004 280005'.split())
usual={'280003','2026010','2026017','2026018','10034'}
shared_set=set(shared)
def classify(k,d):
 m=dim.get(k,{})
 form=m.get('form') or ''
 line=m.get('line') or ''
 sc=m.get('scene') or ''
 pk=P.get(k,{})
 name=m.get('name') or pk.get('Name') or ''
 if k in nile:return 'nile' if 19<=d<=28 else 'unknown'
 if k in voy_unique:return 'voy' if 19<=d<=28 else 'unknown'
 if k in shared_set or k=='130194':return 'unknown'
 if k in ony:return 'onboard'
 if line=='海妖' or any(w in name for w in ('提亚马特','阿斯忒里亚','传说海妖')):return 'siren'
 if k not in usual and sc=='节日活动':
  if m.get('family')=='节日礼包' and k in P and re.search(r'周年|圣诞|黑五|感恩|万圣|马戏|深海节|尼罗|春风|情人|世界杯|挖孔|鱼竿|节日|幸运转盘|钥匙|奖券',str(name)+str(pk.get('Name',''))): return 'calendar'
  return 'unknown'
 if form in ('每日/周期特惠','每日周期特惠','周礼包','月卡/订阅/手册','月卡订阅','常驻商城','储蓄罐/基金','钻石直充'):return 'ongoing'
 if line in ('英雄系','英雄皮肤') and k not in usual:return 'hero'
 if k in P or (name and sc in ('普通','推币机','赛季')):return 'normal'
 return 'unknown'
def shared_cls(row):
 k=row['iap_id']; active=set((row.get('aoc') or '').split(','))
 if k in ('130020','130021'):
  valid={q for q in active if A.get(q,{}).get('ActvType')=='22' and k in re.findall(r'\d+',bp.get(A[q]['ContentID'],{}).get('Pack',''))}
  if valid=={'102234'}:return 'nile'
  if valid and '102234' not in valid and valid<=calendar_ao:return 'calendar'
  return 'unknown'
 if k in roll:
  modes={q for q in active if A.get(q,{}).get('ActvType')=='28'}
  ny=modes & {'102808','102810'}
  if ny and modes<=ny:return 'voy'
  if not ny and modes and modes<={'102804','102803'}:return 'normal'
  if modes and not ny and modes<=calendar_ao:return 'calendar'
 return 'unknown'
sv=load('eligible_servers')
SERV={x['server_id']:x for x in sv};assert len(SERV)==62
O={(r['server_id'],r['d']):r for r in load('orders_daily')}
L={(r['server_id'],r['d']):r for r in load('login_daily')}
F={(r['server_id'],r['d']):r['first_buyers'] for r in load('first_daily')}
Q={(r['cohort'],r['d']):r for r in load('concentration')}
W={(r['cohort'],r['stage']):r for r in load('stage_window')}
AOBS=load('activity_selected');SORD=load('shared_orders')
assert len(AOBS)<50000 and len({x['server_id'] for x in AOBS})==62
assert all(r['orders']-r['no_id']<=r['distinct_order_ids']<=r['orders']-r['no_id']+1 for r in load('channel'))
assert set(O)==set(L)=={(x['server_id'],d) for x in sv for d in range(1,x['full']+1)}
assert max(x['max_ts'] for x in load('freshness') if x['src']=='order') > CUTOFF.isoformat(' ')
Ach=load('achievements_recent')
earlyach=[x for x in Ach if x['cohort']=='recent']
bymap=defaultdict(list)
for x in SORD:bymap[(x['cohort'],x['d'],x['iap_id'])].append(x)
def stat(rows,ds):
 ids=[(r['server_id'],d) for r in rows for d in ds if r['full']>=d]
 n=len(ids)
 if not n:return None
 svs=len(set(i[0] for i in ids))
 def so(k):return sum(O[i][k] for i in ids)
 rev,pay,dau=round(so('rev'),2),so('buyers'),sum(L[i]['dau'] for i in ids)
 tok,di=round(so('token'),2),round(so('direct'),2)
 assert abs(rev-tok-di)<0.01
 return dict(n=n,servers=svs,rev=rev,buyers=pay,dau=dau,revd=rev/n,daud=dau/n,arpu=rev/dau,arppu=rev/pay,rate=pay/dau,token=tok,direct=di,orders=so('orders'),first=sum(F.get(i,0) for i in ids))
def sr(d):
 q=P.get(d,{})
 m=dim.get(d,{})
 return [m.get('name') or q.get('Name') or '(无名称)',m.get('form') or '未标注', m.get('line') or '未标注',q.get('PackType') or '—']
topup=defaultdict(Counter)
for r in load('gold_topup'):
 assert r['shop_type']=='oap'
 topup[r['cohort']][r['d']]+=r['rev']
output={}
for c in COHORTS:
 rows=[r for r in sv if r['cohort']==c]
 sk=load('sku_'+c)
 day_rows=defaultdict(list)
 for row in sk:day_rows[row['d']].append(row)
 gross=Counter(); amt=Counter(); common=Counter(); byday=[]; skout=[]; detail=defaultdict(Counter); forms=Counter()
 for d in range(1,34):
  x=stat(rows,[d])
  if x is None:continue
  items=day_rows[d]; cols=Counter(); ff=Counter(); dr=Counter(); groups=defaultdict(Counter)
  assert abs(sum(r['rev'] for r in items)-x['rev'])<0.01,(c,d,'rev')
  assert sum(r['orders'] for r in items)==x['orders'],(c,d,'count')
  assert abs(sum(r['token'] for r in items)-x['token'])<0.01,(c,d,'token')
  for v in items:
   k=str(v['iap_id'] or '') ; name,form,line,ptype=sr(k)
   cls=classify(k,d); used=Counter()
   if k in shared_set:
    raw=bymap[(c,d,k)]
    assert abs(sum(r['rev'] for r in raw)-v['rev'])<0.01,(c,d,k)
    assert len(raw)==v['orders']
    for r in raw:
     t=shared_cls(r); used[t]+=round(r['rev']*100)
   else: used[cls]+=round(v['rev']*100)
   f=form if form not in ('',None) else '未标注'
   cols.update(used); ff[f]+=round(v['rev']*100)
   cats=','.join(sorted(used))
   skout.append([d,k,round(v['rev'],2),v['orders'],v['buyers'],cats,round(v['token'],2)])
   if d<=32:
    for k2,val in used.items():detail[k2][k]+=val
   if k in ('2009001','2009002','2009003'):dr['tiamat']+=round(v['rev']*100)
   if k in ('2009101','2009102','2009103'):dr['asteria']+=round(v['rev']*100)
  if d<=32: gross.update(cols);forms.update(ff)
  x|={'gold':round(topup[c][d],2),'d':d,'cat':{k:v/100 for k,v in cols.items()},'form':{k:v/100 for k,v in ff.items()},'anchors':{k:v/100 for k,v in dr.items()}}
  if (c,d) in Q:
   assert abs(Q[c,d]['rev']-x['rev'])<0.01
   x['top5_share']=Q[c,d]['top5']/x['rev']
   x['topone_share']=Q[c,d]['topone']/x['rev']
  byday.append(x)
 stages=[]
 for i,(a,b) in enumerate(ST,1):
  fixed=stat([x for x in rows if x['full']>=b],range(a,b+1))
  if fixed:
   stage_ci={k:round(sum(y['cat'].get(k,0) for y in byday if a<=y['d']<=b),2) for k in CATS} if c!='recent' else None
   fixed|={'a':a,'b':b,'title':TITLE[i-1],'cat':stage_ci,'windowBuyers':W[c,i]['buyers'] if c!='recent' else None}
   if c!='recent':assert abs(W[c,i]['rev']-fixed['rev'])<0.01
  stages.append(fixed)
 windows={}
 for k,(a,b) in {'firstweek':(1,7),'nile':(19,28),'nile_open':(19,21),'voy':(22,28),'soft':(16,18),'low':(25,27),'second':(28,29),'last':(32,33)}.items():
  x=stat([r for r in rows if r['full']>=b],range(a,b+1))
  if x and c!='recent':x['cat']={z:round(sum(y['cat'].get(z,0) for y in byday if a<=y['d']<=b),2) for z in CATS}
  windows[k]=x
 dates={str(n):[min(r['t0'][:10] for r in rows), max((datetime.fromisoformat(r['t0'])+timedelta(days=min(n,r['full']))).date().isoformat() for r in rows)] for n in (32,33)}
 output[c]={'dates':dates,'label':COHORTS[c][0],'range':COHORTS[c][1],'ns':len(rows),'daily':byday,'stages':stages,'window':windows,
   'gold':round(sum(day['gold'] for day in byday if day['d']<=32),2),'total':stat(rows,range(1,33)),'cat':{k:v/100 for k,v in gross.items()},'form':{k:v/100 for k,v in forms.items()},'sku':skout}
 assert abs(sum(gross.values())/100-output[c]['total']['rev'])<0.01
def age_date(s,dt):return (datetime.fromisoformat(dt).date()-datetime.fromisoformat(SERV[s]['t0']).date()).days+1
def timeline(name,ids,tag,config_note,live_start=None,live_end=None):
 ids=set(ids)
 byco={}
 for c in COHORTS:
  seen={}
  for x in AOBS:
   if x['cohort']!=c or x['cfg'] not in ids or x['u']<3:continue
   st=age_date(x['server_id'],x['st'])
   # Fixed server-side schedule normally starts near BI day boundary. Use per-server earliest record.
   if st<1 or st>33:continue
   end=age_date(x['server_id'],(datetime.fromisoformat(x['en'])-timedelta(hours=8)).isoformat()) if str(x['en']).startswith('2026-') or str(x['en']).startswith('2027-') else None
   k=x['server_id']
   if k not in seen or st<seen[k][0] or (st==seen[k][0] and (end or 0)>(seen[k][1] or 0)):seen[k]=(st,end)
  modes=Counter(v[0] for v in seen.values())
  st=modes.most_common(1)[0][0] if modes else None
  ends=Counter(v[1] for v in seen.values() if v[0]==st and v[1] is not None)
  en=ends.most_common(1)[0][0] if ends else None
  byco[c]=[len(seen),st,en]
 return {'label':name,'ids':sorted(ids),'tag':tag,'note':config_note,'cohorts':byco,'a':live_start if live_start is not None else byco['complete'][1], 'b':live_end if live_end is not None else byco['complete'][2]}
sched=[
 timeline('开服转化组合',['109001','109002','101108','102901','102903'],'baseline','D1 起的队列、酒馆礼包、三选一和新手累充，到期各自不同。这里只画收入集中 D1–3。',1,3),
 timeline('开服推币机',['106501'],'baseline','常规服龄活动。按主样本事件，非节日。'),
 timeline('赛米拉 / 夜玫瑰',['100506','104403','103415'],'baseline','D8 开始的英雄养成、武道、商会入口。不同活动到期不同；图按夜玫瑰武道核心窗口。',8,12),
 timeline('克里斯塔尔转盘Ⅰ',['101001'],'baseline','TC1021，另有同窗传奇战令。'),
 timeline('常规航海之路',['102804'],'baseline','AO102804 / TC2702；不是尼罗航行。它和尼罗航行会共用部分罗盘 SKU。'),
 timeline('提亚马特主峰',['105591','105592'],'anchor','提亚马特链 2009001–003，主段用订单峰值 D14–15 画；不是活动全时长。',14,15),
 timeline('旧钓鱼·夜玫瑰',['101705'],'baseline','TC1705，不是新钓鱼大师；D17–19。'),
 timeline('尼罗之辉',['100594','102234','101023'],'festival','AO100594/102234/101023，TC1032/1023，默认 D19–28。'),
 timeline('尼罗航行大富翁',['102810'],'festival','线上 master TC2708，16/16 D22 开；早期曾由 iGame AO102808 D19 开。'),
 timeline('旧钓鱼·阿迪娜',['101706'],'baseline','TC1706，D23–25。'),
 timeline('阿斯忒里亚主峰',[],'anchor','链 2009101–003 的放量带 D28–29；与 30 留内容同在，不用本图推单项因果。',28,29),
 timeline('30 留大转盘',['101010'],'baseline','TC1010，D29 起。'),
 timeline('克里斯塔尔转盘Ⅱ',['101002'],'baseline','TC1022，D33 开，作为比较边界。'),
 timeline('钓鱼大师 · 待上线',['10072113'],'plan','dev_festival AO10072113，TC374901 D16×7。df 随后的兑换子活动提交另把尼罗航行 TC2708 解除，主线未见该 AO，数仓未见。',16,22)
]
nilehist=Path('C:/ADHD_agent/KB/产出-数据分析/X3_前期服_尼罗与大富翁_20261127/sql/ground_truth.json')
prev=json.loads(nilehist.read_text('utf-8-sig'))
mods=prev['complete_all']
prev_fish=Path('C:/ADHD_agent/KB/产出-数据分析/X3_黑五_钓鱼整期回归_20261130/ground_truth.json')
fishgt=json.loads(prev_fish.read_text('utf-8-sig'))
overall=output['complete']; low=overall['daily']
evidence={'ach':{'servers':sorted({x['server_id'] for x in earlyach}), 'orders':sum(x['n'] for x in earlyach),'rev':round(sum(x['rev'] for x in earlyach),2)},
 'tophot':{str(i):[low[i-1]['top5_share'],low[i-1]['topone_share']] for i in [14,28,29,31]},
 'calendarCoverage':{c:sorted({x['server_id'] for x in AOBS if x['cohort']==c and x['u']>=10 and x['cfg'] in calendar_ao and x['cfg'] not in aids and A.get(x['cfg'],{}).get('GroupId') in {'147','172','173','178','186'}}) for c in COHORTS},
 'nilePrior':{'base':mods,'winmix':prev['window_mix'],'schedule':prev['by_schedule']},
 'fishingPrior':{k:fishgt[k] for k in fishgt if k in ('period','daily','meta','family')}}
# BI definitions/pointers only, no player identifiers
data={'cutoff':'2026-12-02 08:15','sha':SHA[:11],'df':DEV[:11],'cohorts':output,
 'cats':CATS,'timeline':sched,'stages':ST,'skuMeta':{k:sr(k)[:3] for k in {rr[1] for v in output.values() for rr in v['sku']}},
 'evidence':evidence, 'validation': {'historic_missing_order_ids':sum(r['no_id'] for r in load('channel') if r['cohort']=='historic'),'server_days':len(O),'sku_count':sum(len(output[c]['sku']) for c in output),'activity_rows':len(AOBS),'shared_orders':len(SORD)}}
e=(ROOT/'sql/first_sku.json')
data['firstSku']=json.loads(e.read_text('utf-8'))
for c in ('complete','historic'):
 for stage,lo,hi in [('D1–3',1,3),('D4–7',4,7)]:
  assert sum(r['firsts'] for r in data['firstSku'] if r['cohort']==c and r['win']==stage)==sum(x['first'] for x in data['cohorts'][c]['daily'] if lo<=x['d']<=hi)
data['skuWindows']={}
for r in json.loads((ROOT/'sql/sku_windows.json').read_text('utf-8')):
 c=str(r['cohort']); w=str(r['w'])
 a=data['skuWindows'].setdefault(c,{}).setdefault(w,{'buyers':None,'sku':{}})
 if r['is_total']:
  a['buyers']=r['buyers']; a['rev']=r['rev']
 else:
  a['sku'][str(r['iap_id'] or '')]=r['buyers']
for c,co in data['cohorts'].items():
 assert abs(data['skuWindows'][c]['0']['rev']-co['total']['rev'])<.01
 for i,(a,b) in enumerate(data['stages'],1):
  rev=sum(d['rev'] for d in co['daily'] if a<=d['d']<=b)
  assert abs(data['skuWindows'][c].get(str(i),{}).get('rev',0)-rev)<.01
dump('ground_truth.json',data)
print('BIOUT',data['validation'])
for c,g in output.items():
 print(c,g['total']['rev'],g['cat'],g['form'])
 print('window nile',g['window']['nile'])
print('ACH',evidence['ach'],'calendar',evidence['calendarCoverage'])
print('NILE KEYS',[(k,list(mods[k]) if isinstance(mods[k],dict) else mods[k]) for k in ('nile','voy')])
print('FISH KEYS',list(fishgt))
for x in sched:print(x['label'],x['a'],x['b'],x['cohorts'])
