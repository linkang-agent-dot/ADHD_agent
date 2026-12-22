# 读 raw/*.json -> ground_truth.json（README 所有数字出自这里）
import json, statistics, os
here = os.path.dirname(os.path.abspath(__file__))
L = lambda n: json.load(open(os.path.join(here,'raw',n+'.json'),encoding='utf-8'))['data']
TEST = {'2105947'}  # 内部测试号（实付0），见 workflow_data_analysis_must_check
own = [r for r in L('10_owners') if str(r['user_id']) not in TEST]
rl = {(r['asset_id'],str(r['user_id'])): r for r in L('14_rlevel_at_get')}
sp = {(r['asset_id'],str(r['user_id'])): r for r in L('11_turntable_spend')}
NAME = {'Item_530592':'赛博街头(一期)','Item_530593':'军装礼服(二期)','Item_530594':'黑天鹅(三期)'}
def pct(v,p):
    v=sorted(v); k=(len(v)-1)*p; f=int(k); c=min(f+1,len(v)-1); return round(v[f]+(v[c]-v[f])*(k-f),1)
def desc(v): return {'n':len(v),'min':min(v),'P25':pct(v,.25),'中位':pct(v,.5),'P75':pct(v,.75),'P90':pct(v,.9),'max':max(v)} if v else {}
BK=[(0,7,'D0-7'),(8,14,'D8-14'),(15,30,'D15-30'),(31,60,'D31-60'),(61,90,'D61-90'),(91,180,'D91-180'),(181,99999,'D180+')]
def tier(x):
    x=float(x or 0); return '超R' if x>=1000 else '大R' if x>=200 else '中R' if x>=50 else '小R' if x>0 else '非付费'
RLV={'chaoR':'超R','daR':'大R','zhongR':'中R','xiaoR':'小R',None:'未命中快照'}
out={}
for a in NAME:
    rows=[r for r in own if r['asset_id']==a]
    res={}
    for scope,rs in [('全部渠道',rows),('仅转盘',[r for r in rows if r['reason']=='activity_reward'])]:
        life=[int(r['life_day']) for r in rs]; srv=[int(r['srv_day']) for r in rs]
        b={lab:sum(1 for x in life if lo<=x<=hi) for lo,hi,lab in BK}
        res[scope]={'人数':len(rs),'生命周期天数':desc(life),'生命周期分段':b,'服龄天数':desc(srv),
          '获得时等级':desc([int(r['lvl']) for r in rs]),
          'R级_获得前累计付费口径':{t:sum(1 for r in rs if tier(r['pay_before'])==t) for t in ['超R','大R','中R','小R','非付费']},
          'R级_数仓快照_获得前一天':{t:sum(1 for r in rs if RLV[rl[(a,str(r['user_id']))]['rlevel_before_get']]==t) for t in RLV.values()},
          'R级_数仓快照_当前':{t:sum(1 for r in rs if RLV[r['rlevel']]==t) for t in RLV.values()},
          '近7天活跃(>=2026-10-14登录)':sum(1 for r in rs if (r['last_login'] or '')>='2026-10-14'),
          '获得前累计付费$_中位':pct([float(r['pay_before'] or 0) for r in rs],.5) if rs else None,
          '至今累计付费$_中位':pct([float(r['ltv'] or 0) for r in rs],.5) if rs else None}
    t=[sp[(a,str(r['user_id']))] for r in rows if r['reason']=='activity_reward']
    res['转盘花费']={'拿到皮肤时消耗券数':desc([int(x['tickets_to_get']) for x in t]),
        '整期转盘券礼包花费$_到拿皮为止':desc([round(float(x['pay_ticketpack_to_get'] or 0),2) for x in t]),
        '整期转盘券礼包花费$_全窗口':desc([round(float(x['pay_ticketpack_window'] or 0),2) for x in t]),
        '该4天窗口全游戏付费$':desc([round(float(x['pay_window'] or 0),2) for x in t])}
    res['明细']=[{k:r[k] for k in ['user_id','sid','reason','sub','lvl','t_get','t_reg','life_day','srv_day','last_login','rlevel','pay_before','ltv']} for r in rows]
    out[NAME[a]]=res
out['_剔除测试号']=sorted(TEST)
json.dump(out,open(os.path.join(here,'ground_truth.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for k,v in out.items():
    if k.startswith('_'): continue
    print('=====',k); 
    for s in ['全部渠道','仅转盘']: print(s, json.dumps({x:y for x,y in v[s].items()},ensure_ascii=False))
    print('花费', json.dumps(v['转盘花费'],ensure_ascii=False))
