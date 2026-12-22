"""网页兜底购买实测：按 plan.json 逐笔走网页金砖买礼包，记录前后背包差额、礼包配置内容、累充白名单与所有活动变化。
用法: python x3_webactv_buytest.py plan.json out.json（本地服 WebActivityService 在 localhost:27080；plan 项 {actv,pack,why}）"""
import json,sys,time
import x3_webactv_buytest_cfg as cfg
from x3_webactv_rpc import call
def snap():
    d=call('snapshot',{})['data']; return d
def strip(a):
    a=dict(a); a.pop('description',None); return a
def diff_acts(b,a):
    B={x['id']:strip(x) for x in b['activities']}; out={}
    for x in a['activities']:
        y=B.get(x['id']); x=strip(x)
        if y is None: out[x['id']]={'cfgId':x['cfgId'],'title':x['title'],'new':True}; continue
        ch={}
        for k in set(x)|set(y):
            if x.get(k)!=y.get(k): ch[k]=(y.get(k),x.get(k))
        if ch: out[x['id']]={'cfgId':x['cfgId'],'title':x['title'],'changes':ch}
    return out
def inv_delta(b,a):
    keys=set(b['inventory'])|set(a['inventory'])
    return {k:int(a['inventory'].get(k,0))-int(b['inventory'].get(k,0)) for k in keys if int(a['inventory'].get(k,0))!=int(b['inventory'].get(k,0))}
plan=json.load(open(sys.argv[1],encoding='utf-8'))
results=[]
for p in plan:
    b=snap()
    act=next(x for x in b['activities'] if x['cfgId']==p['actv'])
    g=next((x for x in act['gifts'] if x['cfgID']==p['pack'] or (p.get('packId') and x.get('extraInfo'))),None)
    args={'giftId':g['id']}
    if p.get('packId'): args['packId']=str(p['packId'])
    t0=time.time()
    r=call('action',{'activityId':act['id'],'action':'buyGift','args':args})
    time.sleep(7)  # 等可靠消息补拉/活动刷新
    a=snap()
    pk=p.get('packId') or p['pack']
    rec={'plan':p,'ok':r.get('ok'),'err':r.get('error'),'ackRewards':(r.get('data') or {}).get('ack',{}).get('rewards'),
         'dollarCents':cfg.dollar(pk),'points':cfg.points(pk),'content':cfg.content(pk),'whitelistedIn':cfg.whitelisted(pk),
         'inv':inv_delta(b,a),'acts':diff_acts(b,a)}
    results.append(rec)
    print(p['pack'],'ok' if r.get('ok') else r.get('error'),'bricks',rec['inv'].get('1700'),'acts changed',len(rec['acts']),flush=True)
json.dump(results,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
