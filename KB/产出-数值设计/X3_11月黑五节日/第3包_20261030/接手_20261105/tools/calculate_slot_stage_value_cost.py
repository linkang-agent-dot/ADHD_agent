"""Materials-only milestone values and explicit cash procurement costs.

Report-only. Cosmetics are listed but excluded, never guessed at a zero price.
Pure-chain cash retains actual order/limits/free chain gifts. Slot all-source
cash is a separate proposed BP/recharge/flash scenario, not mixed with box cash.
"""
from pathlib import Path
from collections import Counter
import csv,io,json,subprocess,datetime
import numpy as np
import slot_bp_flash_threshold_v3 as slot

R=Path(__file__).resolve().parents[1]
D=R/'累计奖励_对齐福箱_去双倍券_20261106'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
REF='7ad2759f901160203f563e5c3fc81a3196d1a220'
COSMETICS={'5304403','5304405','5304702','5304412','5304411'}
UNIT={'3791002':.048,'1243':.048,'3791005':1.6,'52003':10.,'11015':4.8,'11025':4.8,'11035':4.8}
cache={}
def table(name,ref='WT'):
    k=(name,ref)
    if k not in cache:
        raw=(W/'gdconfig/tsv'/f'{name}.tsv').read_bytes() if ref=='WT' else subprocess.check_output(['git','-C',str(W),'show',ref+':gdconfig/tsv/'+name+'.tsv'])
        a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));h=a[5]
        cache[k]={x[0]:dict(zip(h,x)) for x in a[6:] if x and x[0]}
    return cache[k]

def chain_options(cid,item,ref):
    c=table('Pack__ChainPack',ref)[str(cid)];packs=table('Pack__Pack',ref);price=table('Pack__PackPrice',ref);rw=table('Reward__Reward',ref)
    cash=coins=0;rows=[{'cash':0,'coins':0,'steps':[]}];steps=[];evidence=[]
    for pid in c['PackList'].split('|'):
        p=packs[pid];contents=[r for r in rw.values() if r['RewardID']==p['Content']]
        assert all(r['ItemType']=='1' and r['DropType']=='1' and r['DropPara']=='10000' for r in contents)
        qty=sum(int(r['MinNum']) for r in contents if r['ItemID']==item)
        cents=int(price[p['Price']]['Dollar']) if p['Price'] else 0
        limit=int(p['BuyCount']);assert limit>0
        evidence.append({'pack':pid,'cash_cents':cents,'entry_qty':qty,'limit':limit,'reward':p['Content']})
        for n in range(limit):
            cash+=cents;coins+=qty;steps=steps+[{'pack':pid,'copy':n+1,'cash_cents':cents,'entry_qty':qty}]
            rows.append({'cash':cash,'coins':coins,'steps':steps})
    # Free gifts reachable at equal cost dominate the preceding pre-claim state.
    unique={}
    for r in rows:
        if r['coins'] not in unique or r['cash']<unique[r['coins']]['cash']:unique[r['coins']]=r
    return list(unique.values()),evidence

def chain_dp(opts,days):
    cap=max(r['coins'] for r in opts)*days;inf=10**12
    dp=np.full(cap+1,inf,dtype=np.int64);dp[0]=0
    for day in range(days):
        nxt=np.full_like(dp,inf)
        for r in opts:
            q,c=r['coins'],r['cash']
            if q:nxt[q:]=np.minimum(nxt[q:],dp[:-q]+c)
            else:nxt=np.minimum(nxt,dp+c)
        dp=nxt
    def reach(g):
        ix=np.flatnonzero((dp<inf)&(np.arange(cap+1)>=g));minc=int(dp[ix].min());q=int(ix[np.flatnonzero(dp[ix]==minc)[-1]])
        return {'cash_cents':minc,'available_entries':q,'target_entries':g,'days':days}
    return reach

def valued_stages(stages,reach):
    cumulative=0.;out=[]
    for s in sorted(stages,key=lambda x:int(x['gate'])):
        value=0.;cos=[];details=[]
        for g in s['goods']:
            i=str(g['item']);q=int(g['qty'])
            if i in COSMETICS:cos.append(g);continue
            assert i in UNIT,(i,g)
            val=q*UNIT[i];value+=val;details.append({'item':i,'name':g['name'],'qty':q,'unit_USD':UNIT[i],'subtotal_USD':val})
        cumulative+=value;c=reach(int(s['gate']))
        out.append({**s,'material_details':details,'cosmetics_excluded':cos,'this_material_USD':round(value,8),'cumulative_material_USD':round(cumulative,8),'chain_only_cost':c,'stage_only_return_to_cash':cumulative/(c['cash_cents']/100) if c['cash_cents'] else None})
    return out

def run():
    src=json.loads((D/'配置试配与数值.json').read_text(encoding='utf-8'))
    box=json.loads((D/'福箱累计奖励_现役参考.json').read_text(encoding='utf-8'))
    so,se=chain_options(3791,'3791001','WT');bo,be=chain_options(719,'1242',REF)
    assert max(r['coins'] for r in bo)==3001 and max(r['cash'] for r in bo)==68490
    sr=chain_dp(so,7);br=chain_dp(bo,10);br7=chain_dp(bo,7)
    ss=valued_stages(src['stages'],sr);bs=valued_stages(box['stages'],br)
    for s in bs:s['same7day_chain_cost']=br7(int(s['gate']))
    paid=slot.procurement();allc=slot.choose_many(paid,[(str(s['gate']),'gate',int(s['gate'])) for s in ss])
    for s in ss:
        c=allc[str(s['gate'])];s['proposed_all_source_cost']=c;s['stage_only_return_all_source']=s['cumulative_material_USD']/(c['cash']/100) if c['cash'] else None
    assert ss[-1]['cumulative_material_USD']==535.2 and bs[-1]['cumulative_material_USD']==909.6
    def mat_at(stages,n):return sum(x['this_material_USD'] for x in stages if int(x['gate'])<=n)
    same=[]
    for n in [1000,2000,3000,4000,5000]:
        sv=n*.70330736+mat_at(ss,n);bv=n*.77939358125135+mat_at(bs,n)
        sc=sr(n);bc=br(n)
        same.append({'entries':n,'slot_main_USD':n*.70330736,'slot_stage_USD':mat_at(ss,n),'slot_total_material_USD':sv,'slot_chain_cost':sc,'slot_material_return_ratio':sv/(sc['cash_cents']/100),
                     'box_main_USD':n*.77939358125135,'box_stage_USD':mat_at(bs,n),'box_total_material_USD':bv,'box_chain_cost':bc,'box_same7day_chain_cost':br7(n),'box_material_return_ratio':bv/(bc['cash_cents']/100),'slot_vs_box_value_change':sv/bv-1})
    data={'at':datetime.datetime.now().astimezone().isoformat(),'cosmetic_policy':'按用户要求，皮肤/头像框等外显不纳入材料价值或返还比；仅列获取，不定0价','unit_USD':UNIT,'slot_days':7,'box_days':10,'box_ref':REF,'slot_stages':ss,'box_stages':bs,'same_consumption_comparison':same,
          'chain_evidence':{'slot':se,'box':be},'cash_scope':['主表成本为各自实际窗口纯主链采购，slot7天/box10天；都包含链内可领免费档。','均不扣礼包附钻/VIP的价值，不计BP、累充、抢购、拜访、预购或每日任务。','老虎机另列推荐组合全来源最低：7天每日7币、主链原量、抢购+20%、BP和累充；BP费用计入。','没有福箱完整全来源最低模型，不拿福箱纯主链与老虎机全来源混算ROI。','最低采购可多买出余币；价值按目标实际耗币及已达阶段算，余币不冒充已开出奖励。','返还比仅本表主池和累计材料，不含礼包附赠/BP材料/每日/排行/其它全活动收益；不称完整活动ROI。','勋章每枚24钻是有限货架共同标尺，不是无限兑换价或结束回收价；箱按内容均值，随机非保证数量。'],
          'config_changed':False,'full_ROI':'not asserted; bounded exchange and remaining scopes unresolved'}
    (D/'价值成本计算.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    for s in ss:print('SLOT',s['gate'],s['this_material_USD'],s['cumulative_material_USD'],s['chain_only_cost']['cash_cents']/100,s['proposed_all_source_cost']['cash']/100)
    for x in same:print('SAME',x['entries'],x['slot_total_material_USD'],x['box_total_material_USD'],x['slot_chain_cost']['cash_cents']/100,x['box_chain_cost']['cash_cents']/100,x['slot_vs_box_value_change'])
    return data

if __name__=='__main__':run()
