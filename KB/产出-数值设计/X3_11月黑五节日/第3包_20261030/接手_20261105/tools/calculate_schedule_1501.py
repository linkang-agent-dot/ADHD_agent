"""Document-only schedule/source scenarios. No repository writes or online calls."""
from pathlib import Path
from datetime import date,timedelta
import json,math,hashlib
import numpy as np

R=Path(__file__).resolve().parents[1];E=R/'档期顺延_1501_证据'
D=json.loads((R/'整体数值_用户口径_1443_证据/计算结果.json').read_text(encoding='utf-8-sig'))
T=json.loads((E/'parsed_tables.json').read_text(encoding='utf-8-sig'))
packs={x['ID']:x for x in T['Pack__Pack.tsv']};reward=T['Reward__Reward.tsv']
flashcfg=next(x for x in T['ActvFlashSale__ActvFlashSale.tsv'] if x['Id']=='8212')
assert flashcfg['PersonalLimitPerWindow']=='1' and flashcfg['PackGroup']=='82121'
flash=[]
for row in T['ActvFlashSale__ActvFlashSalePack.tsv']:
 if row['Group']!='82121':continue
 p=packs[row['PackId']];rs=[x for x in reward if x['RewardID']==p['Content']]
 compass=next((x for x in rs if x['ItemID']=='1057'),None)
 if compass is None:continue
 # R4 asks to restore pre-compass key value at ROI~4.25, not preserve the inflated current compass quantity.
 cents={'105':499,'111':1999,'115':9999}[row['Price']]
 base_count={499:25,1999:100,9999:500}[cents]
 gems={499:2500,1999:10000,9999:50000}[cents]
 vip=base_count
 A=round(base_count*125/100) # 31.25 ->31; all other rows exact.
 B=base_count;extra=base_count*125-B*100
 old_compass=int(compass['MinNum'])
 flash.append({'row':row['Id'],'pack':p['ID'],'reward_group':p['Content'],'cents':cents,'base_key':base_count,
  'current_compass':old_compass,'original_gems':gems,'vip_units':vip,'global_limit_per_window':int(row['GlobalLimit']),
  'A_S':A,'A_gems':gems,'A_ROI':(A*100+gems+vip*200)/(cents*5),
  'B_S':B,'B_extra_gems':extra,'B_gems':gems+extra,'B_ROI':(B*100+gems+extra+vip*200)/(cents*5),
  'retain_current_compass_value_S':old_compass*5,'current_compass_ROI':(old_compass*500+gems+vip*200)/(cents*5)})
assert len(flash)==4 and [x['A_S'] for x in flash]==[31,125,625,625]
assert [x['B_S'] for x in flash]==[25,100,500,500]
pre=next(x for x in T['Pack__ChainPack.tsv'] if x['ID']=='876');assert pre['CustomParameters']=='9|0|72|168|408'
assert date(2026,11,13)+timedelta(hours=408)==date(2026,11,30)

def free_dist(days,visits):
 if not visits:return [(days,1.)]
 n=5*days;k=sum(n>=x for x in [10,20,30,50]);base=days+n+6*k;trials=n+k
 return [(base+j,math.comb(trials,j)*(.25**j)*(.75**(trials-j))) for j in range(trials+1)]

def procurement(days,option,windows):
 offers=[(p['S'],p['cents'],p['daily_limit']*days) for p in D['packs']]
 if option in ['A','B']:offers += [(p[option+'_S'],p['cents'],windows) for p in flash]
 cap=sum(n*c for n,_,c in offers);dp=np.full(cap+1,10**15,dtype=np.int64);dp[0]=0
 for qty,cents,count in offers:
  for _ in range(count):dp[qty:]=np.minimum(dp[qty:],dp[:-qty]+cents)
 return np.minimum.accumulate(dp[::-1])[::-1],cap

def costs(dp,gate,dist,pre_owned=False):
 samples=[]
 for f,prob in dist:
  left=max(0,gate-f-(75 if pre_owned else 0))
  value=None if left>=len(dp) or dp[left]>=10**15 else int(dp[left])/100
  samples.append((value,prob))
 unreachable=sum(p for c,p in samples if c is None)
 if unreachable>1e-12:return {'expected':None,'unreachable_probability':unreachable,'min':None,'max':None,'P50':None,'P90':None}
 samples.sort();cum=0;quant={}
 for c,p in samples:
  cum+=p
  for q in [.5,.9]:
   if q not in quant and cum>=q-1e-12:quant[q]=c
 return {'expected':sum(c*p for c,p in samples),'min':samples[0][0],'max':samples[-1][0],
  'P50':quant[.5],'P90':quant[.9],'unreachable_probability':0}

late=[];dp7={}
for days in range(1,8):
 windows=3*min(days,2);fd=free_dist(days,True)
 result={'days':days,'entry_date':str(date(2026,12,7)-timedelta(days=days)),'complete_flash_windows_max':windows,
  'visits':5*days,'visit_stage_count':sum(5*days>=x for x in [10,20,30,50]),
  'free_min':fd[0][0],'free_max':fd[-1][0],'free_mean':sum(c*p for c,p in fd),'options':{}}
 for option in ['regular_only','A','B']:
  dp,cap=procurement(days,option,windows)
  if days==7:dp7[option]=dp
  result['options'][option]={'paid_capacity':cap,'total_capacity_with_visit_max':cap+fd[-1][0],
   'ordinary_no_visit':costs(dp,2500,free_dist(days,False)),
   'private_no_visit':costs(dp,4000,free_dist(days,False)),
   'ordinary_visit':costs(dp,2500,fd),'private_visit':costs(dp,4000,fd),
   'ordinary_pre_owned_visit_incremental':costs(dp,2500,fd,True),
   'private_pre_owned_visit_incremental':costs(dp,4000,fd,True),
   'ordinary_pre_owned_no_visit_incremental':costs(dp,2500,free_dist(days,False),True),
   'private_pre_owned_no_visit_incremental':costs(dp,4000,free_dist(days,False),True)}
 late.append(result)
scenarios=[];fd7=free_dist(7,True)
for budget in [0,4.99,49.99,199.96,299.97,399.96,499.95,599.94,799.92,1994.58]:
    row={'budget_ceiling':budget,'options':{}}
    for option in ['A','B']:
        dp=dp7[option];qty=int(np.flatnonzero(dp<=round(budget*100))[-1]);meanS=qty+sum(f*p for f,p in fd7)
        stage_book=sum(p*sum(rs.get('19003',0) for gate,rs in D['stages'] if qty+f>=gate) for f,p in fd7)
        stage_coin=sum(p*sum(rs.get('exchange_coin',0) for gate,rs in D['stages'] if qty+f>=gate) for f,p in fd7)
        row['options'][option]={'max_paid_S':qty,'selected_cash':float(dp[qty])/100,'total_S_mean':meanS,
         'total_S_min':qty+fd7[0][0],'total_S_max':qty+fd7[-1][0],
         'ordinary_probability':sum(p for f,p in fd7 if qty+f>=2500),'private_probability':sum(p for f,p in fd7 if qty+f>=4000),
         'books_mean':D['main_ev']['19003']*meanS+stage_book,'tokens_mean':D['main_ev']['52003']*meanS,
         'box4302_mean':D['main_ev']['4302']*meanS,'H_mean':D['main_ev']['CORE']*meanS,
         'E_main_plus_stage_mean_without_daily':D['main_ev']['COIN']*meanS+stage_coin}
    scenarios.append(row)
cap={}
for option in ['A','B']:
 sf=6*sum(x[option+'_S'] for x in flash);normal_max=9982+sf+91+75
 cap[option]={'flash_S_per_person':sf,'flash_cash_per_person':6*sum(x['cents'] for x in flash)/100,
  'flash_S_per_instance':6*sum(x[option+'_S']*x['global_limit_per_window'] for x in flash),
  'flash_cash_per_instance':6*sum(x['cents']*x['global_limit_per_window'] for x in flash)/100,
  'normal_rule_S_max_with_visit_and_pre':normal_max,
  'source_cash_with_pre':1994.58+6*sum(x['cents'] for x in flash)/100+99.99,
  'books_separate_upper':3*normal_max+303,'universal_tokens_separate_upper':2*normal_max+171,
  'preorder_direct_universal_tokens':45,'flash_stage_direct_universal_tokens':1,
  'direct_gems_including_pre':997500+6*sum(x[option+'_gems'] for x in flash)+50000,
  'main_EV_at_normal_max':{k:v*normal_max for k,v in D['main_ev'].items()},
  'flash_extra_gems_per_instance':6*sum((x[option+'_gems']-x['original_gems'])*x['global_limit_per_window'] for x in flash)}
assert cap['A']['flash_S_per_person']==8436 and cap['B']['flash_S_per_person']==6750
assert cap['A']['normal_rule_S_max_with_visit_and_pre']==18584
assert cap['B']['normal_rule_S_max_with_visit_and_pre']==16898

# Exact free-only H-tail, mixture over the proposed integer visit grant distribution.
fd=free_dist(7,True);h=np.array([1.]);tails={}
for n in range(99):
 tails[n]=float(h[80:].sum())
 h=np.convolve(h,[.688005,.241995,0,.07])
free={'dist':fd,'S_mean':sum(n*p for n,p in fd),'S_min':fd[0][0],'S_max':fd[-1][0],
 'frame_80_H_probability_x1':sum(p*tails[n] for n,p in fd),
 'H_mean':sum(n*p for n,p in fd)*D['main_ev']['CORE'],
 'direct_EV':{k:v*sum(n*p for n,p in fd) for k,v in D['main_ev'].items()}}
free['frame_probability_by_multiplier']={}
for multiplier in [1,5,10]:
    total=0.
    atom=np.zeros(multiplier*3+1);atom[0]=.688005;atom[multiplier]=.241995;atom[3*multiplier]=.07
    for n,prob in fd:
        h=np.array([1.])
        for _ in range(n//multiplier):h=np.convolve(h,atom)
        for _ in range(n%multiplier):h=np.convolve(h,[.688005,.241995,0,.07])
        total+=prob*float(h[80:].sum())
    free['frame_probability_by_multiplier'][str(multiplier)]=total
assert abs(free['S_mean']-69.5)<1e-9
model={'version':'SCHEDULE_20261105_1501_DOCUMENT_PROPOSALS','source_commit':'3632a379b6e160a12cc19377ee3330d533cc080b',
 'window':{'first_box':'2026-11-13/2026-11-22','slot':'2026-11-30/2026-12-06','slot_days':7,'festival_end':'2026-12-06','flash':'2026-12-05/2026-12-06'},
 'price_conditional':{'S_per_USD_approx':5,'nominal_gems_per_S':100,'key_gems':125,'VIP_2022_unit_gems_R4':200,
  'warning':'R4 nominal package accounting only; not pure sale price or slot EV. Prices still proposed.'},
 'preorder':{'chain':876,'configured_hours':408,'original_D14_pack':19406,'reward_group':15921906,'keys':60,'proposed_S':75,'unchanged_52003':5,'price_USD_D0':99.99},
 'flash':flash,'late_entry':late,'caps':cap,'free_with_35_visits':free,'budget_scenarios':scenarios,
 'limits':['Six full windows assumes arrival before the first eligible sale and adequate stock; use actual remaining windows otherwise.',
 'Personal/global caps describe normal purchase checks. Paid callback best-effort acceptance requires separate runtime reconciliation.',
 'Full daily invitation claims, 35 successful visits, three reached stages, no extra invitation source are assumptions.',
 'P50/P90 reflect the perfect-information minimum-cash lower envelope over proposed visit randomness, not conversion data or automatically an executable adaptive policy. Independent daily-state check matches seven-day B; A differs by USD0.000416.',
 'Pre-owned preorder costs are incremental only; add99.99 for total cash if purchased for this route; other pre-rewards not assigned zero value.',
 'ROI~4.25 is the flash package nominal R4 measure, not a free reward ROI or a whole-slot ROI.'],
 'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in E.iterdir() if p.is_file() and p.suffix in ['.tsv','.cs']}}
(E/'计算结果.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'flash':[(x['pack'],x['A_S'],x['B_S'],x['A_ROI'],x['B_ROI']) for x in flash],
 'caps':cap,'free':{k:v for k,v in free.items() if k not in ['dist','direct_EV']},'late7':late[-1],'late1':late[0]},ensure_ascii=False)[:7500])
