"""原配置解析、逐项对照与期望模型；不定义新数值、不写游戏仓库。"""
import csv,json,collections,math
from research import ROOT,save,table

def p2(no):
    return list(csv.DictReader((ROOT/'sources/p2'/(str(no)+'_live.csv')).open(encoding='utf-8-sig')))
def x3(name):
    rows=table(name)
    return [{k:v for k,v in zip(rows[5],r) if k} for r in rows[6:] if r and r[0].isdigit()]
def J(name):return json.loads((ROOT/'evidence'/(name+'.json')).read_text(encoding='utf-8'))['data']
def rewards(rows):
    c=collections.Counter()
    for r in rows:
        if r['DropType']=='1' and r['DropPara']=='10000':
            assert not r['MaxNum'] or r['MaxNum']==r['MinNum'], 'not deterministic: '+r['RewardID']
            c[r['ItemID']]+=float(r['MinNum'])
    return dict(c)

def main():
    fish=x3('ActvFishingGameFish__ActvFishingGameFish');fmap={int(r['ID']):r for r in fish}
    pf={int(r['A_INT_id']):r for r in p2(2177) if r['A_INT_id'].isdigit()}
    drops=x3('ActvFishingGameDrop__ActvFishingGameDrop')
    pd={int(r['A_INT_id']):r for r in p2(2124) if r['A_INT_id'].isdigit()}
    mismatch=[];fish_list=[]
    for f in fish:
        old=pf[int(f['ID'])];w=json.loads(old['A_ARR_weight'])
        expected=[int(old['A_INT_quality']),int(old['A_INT_point']),*w]
        actual=[int(f[k]) for k in ['Quality','Point','MinWeightGram','MaxWeightGram']]
        if expected!=actual:mismatch.append({'fish':f['ID'],'p2':expected,'x3':actual})
        pr=json.loads(old['A_ARR_get_reward']);bait=sum(z['val'] for z in pr if z['id']==11112833)
        if int(f['ActivationBaitCount'])!=bait:mismatch.append({'activation_bait':f['ID'],'p2':bait,'x3':f['ActivationBaitCount']})
        fish_list.append({'id':int(f['ID']),'name':old['C_STR_comment'],'quality':int(f['Quality']), 'point':int(f['Point']),
                          'min_g':w[0],'max_g':w[1],'bait':bait,'farm':int(f['FarmID'])})
    pools=[];drop_errors=[]
    levels=x3('ActvFishingGameLevel__ActvFishingGameLevel')
    for lev in levels:
        rows=[r for r in drops if r['PoolID']==lev['DropPoolID']];total=sum(int(r['Weight']) for r in rows)
        original=json.loads(pd[int(lev['DropPoolID'])]['A_MAP_drop'])['args']
        a=sorted((int(r['FishID']),int(r['Count']),int(r['Weight'])) for r in rows)
        b=sorted((r['id'],r['num'],r['wgt']) for r in original)
        if a!=b:drop_errors.append({'pool':lev['DropPoolID'],'p2':b,'x3':a})
        quality={str(q):sum(int(r['Weight']) for r in rows if int(fmap[int(r['FishID'])]['Quality'])==q)/total for q in range(1,5)}
        exp=sum(int(r['Weight'])*int(r['Count'])*int(fmap[int(r['FishID'])]['Point']) for r in rows)/total
        pools.append({'farm':int(lev['FarmID']),'level':int(lev['Level']),'threshold':int(lev['ExpThreshold']),
                      'pool':int(lev['DropPoolID']),'fish_count':len(rows),'weight':total,'quality_probability':quality,'point_per_bait':exp})
    original_specs=json.loads((ROOT/'sources/p2/2121_fishing_rows.json').read_text(encoding='utf-8'))
    plev=[r for r in original_specs if r['A_STR_type'].strip()=='actv_fishing_lvl']
    lev_errors=[]
    for r in plev:
        st=json.loads(r['A_ARR_status']);threshold=next(z['val'] for z in st if z['typ']=='exp')
        for z in st:
            if z['typ']=='fish_farm':
                new=next(x for x in levels if int(x['Level'])==int(r['A_INT_arg1']) and int(x['FarmID'])==z['id'])
                if int(new['ExpThreshold'])!=threshold or int(new['DropPoolID'])!=z['val']:lev_errors.append(r)
    rods=[]
    for r in x3('ActvFishingGameRod__ActvFishingGameRod'):
        p=next(z for z in original_specs if z['A_INT_id']==r['ID'])
        bv=[z['arg1'] for z in json.loads(p['A_ARR_status'])]
        nv=[int(r[k]) for k in ['HitAreaBp','FishCoinBonusBp','MaxCatchCount','ScoreBonusBp','BigFishLowerBoundBp']]
        rods.append({**r,'p2_buff_values':bv,'matches':bv==nv,'score_per_bait_factor':1+int(r['ScoreBonusBp'])/10000,
                     'coin_per_order_factor':1+int(r['FishCoinBonusBp'])/10000})
    orders=[]
    for r in x3('ActvFishingGameOrderRule__ActvFishingGameOrderRule'):
        if r['RuleKind']!='REWARD_POOL':continue
        outcomes=json.loads(r['RewardOutcomeJson']);tot=sum(z['weight'] for z in outcomes)
        ev=sum(z['count']*z['weight'] for z in outcomes)/tot
        q=int(r['OrderQuality']);m=int(r['MatchCount'])
        old_id=21242170+(q-1)*3+max(m-1,0)
        old_args=json.loads(pd[old_id]['A_MAP_drop'])['args']
        equal=sorted((z['count'],z['weight']) for z in outcomes)==sorted((z['num'],z['wgt']) for z in old_args)
        orders.append({'quality':q,'matches':m, 'expected_coin':ev,
                       'outcomes':outcomes,'p2_drop':old_id,'matches_p2':equal})
    rw=x3('Reward__Reward');byreward=collections.defaultdict(list)
    for r in rw:byreward[r['RewardID']].append(r)
    items={r['ID']:r['Name'] if 'Name' in r else r.get('列1',r['ID']) for r in x3('Item__Item')}
    # Item display comments live at column 1, independent of localized key.
    raw=table('Item__Item');items={r[0]:r[1] for r in raw[6:] if r and r[0].isdigit()}
    prices={r['Id']:float(r['Dollar'])/100 for r in x3('Pack__PackPrice')}
    packs=[]
    for r in x3('Pack__Pack'):
        if not 4903063<=int(r['ID'])<=4903085:continue
        contents=rewards(byreward[r['Content']]);packs.append({'id':int(r['ID']),'price':prices[r['Price']],
            'limit':int(r['BuyCount']),'pre':r['Prepack'],'contents':contents,'bait':contents.get('9201070',0),
            'items_text':'、'.join(items.get(i,i)+'×'+str(q) for i,q in contents.items())})
    pex={int(r['A_INT_id']):r for r in p2(2116) if r['A_INT_id'].isdigit()}
    act=json.loads((ROOT/'sources/p2/2112_fishing_rows.json').read_text(encoding='utf-8'))[0]
    eids=[c['id'] for c in json.loads(act['A_ARR_activity_components']) if c['typ']=='exchange']
    exchanges=[]
    # Source component list was reordered after the port. Match by economic signature,
    # with explicit identity for the two 100000/1 skin slots; never zip adjacent IDs.
    exchange_rows=[r for r in x3('ActvExchange__ActvExchange') if r['ContentID']=='8502']
    used=set()
    for r in exchange_rows:
        if r['ID']=='850104':oldid=21162500
        elif r['ID']=='850116':oldid=21165382
        else:
            candidates=[i for i in eids if i not in used
                and json.loads(pex[i]['A_ARR_item_give'])[0]['asset']['val']==int(r['NeedItemNum'])
                and int(pex[i]['A_INT_limit_num'])==int(r['Limit'])]
            # Two 60-coin accelerators have the same price/limit only if limits change;
            # current signatures are unique and checked here.
            assert len(candidates)==1,(r['ID'],candidates)
            oldid=candidates[0]
        used.add(oldid)
        old=pex[oldid];give=json.loads(old['A_ARR_item_give'])[0]['asset'];get=json.loads(old['A_ARR_item_get'])[0]['asset']
        exchanges.append({'id':int(r['ID']),'p2_id':oldid,'p2_item':get['id'],'p2_quantity':get['val'],
            'p2_comment':old['N_STR_comment'],'p2_price':give['val'],'p2_limit':int(old['A_INT_limit_num']),
            'x3_item':r['ChangeItem'],'x3_name':items.get(r['ChangeItem'],r['ChangeItem']),
            'x3_quantity':int(r['ChangeItemNum']),'x3_price':int(r['NeedItemNum']),'x3_limit':int(r['Limit']),
            'price_limit_equal':give['val']==int(r['NeedItemNum']) and int(old['A_INT_limit_num'])==int(r['Limit'])})
    assert used==set(eids),'exchange reference mismatch'
    bpr=[r for r in x3('ActvBattlePassScore__BattlePassScoreReward') if r['Group']=='9204']
    pbr=[r for r in p2(2131) if r['A_INT_bp_id']=='21301539']
    bp={'levels':len(bpr),'threshold':sum(int(r['Count']) for r in bpr),'free':collections.Counter(),'paid':collections.Counter(),
        'p2_threshold':sum(int(r['A_INT_exp']) for r in pbr),'p2_free':collections.Counter(),'p2_paid':collections.Counter()}
    for r in bpr:
        for k,col in [('free','FreeReward'),('paid','SuperReward')]:bp[k].update(rewards(byreward[r[col]]))
    for r in pbr:
        for k,col in [('p2_free','A_ARR_free_rewards'),('p2_paid','A_ARR_pay_rewards')]:
            for z in json.loads(r[col]):bp[k][str(z['id'])]+=z['val']
    tasks=[]
    pt=json.loads((ROOT/'sources/p2/2115_fishing_rows.json').read_text(encoding='utf-8'))
    for r in x3('ActvTask__ActvTask'):
        if r['ContentID']!='34304':continue
        contents=rewards(byreward[r['Reward']]);tasks.append({**r,'contents':contents,
            'p2_task_id':211584608+len(tasks),'p2_daily_reset':int(pt[len(tasks)]['A_INT_daily_reset'])})
    bp['task_daily_xp']=sum(t['contents'].get('9201125',0) for t in tasks)
    rank_rewards=[]
    for r in x3('ActvFishingGameRank__ActvFishingGameRank'):
        rank_rewards.append(r)
    # No guessed item pricing: show original units and costs. A scenario is conditional on a chosen rod/farm.
    scenarios=[]
    for farm in [21760001,21760002]:
        ls=sorted([x for x in pools if x['farm']==farm],key=lambda x:x['threshold'])
        for count in [64,80,100,170,320,520,820,1320,2000,5000]:
            point=0.0;unlocked=0
            for i,level in enumerate(ls):
                end=ls[i+1]['threshold'] if i+1<len(ls) else count
                n=max(0,min(count,end)-level['threshold']);point+=n*level['point_per_bait']
                if count>=level['threshold']:unlocked=max(unlocked,4*level['level'])
            scenarios.append({'farm':farm,'bait':count,'expected_base_points':point,'max_unlocked_per_farm':unlocked,
                              'rod6_expected_points':2*point})
    gt={'fish':fish_list,'fish_comparison_errors':mismatch,'drop_comparison_errors':drop_errors,'level_comparison_errors':lev_errors,
        'pool_model':pools,'rods':rods,'orders':orders,'packs':packs,'exchange':exchanges,'bp':bp,'daily_tasks':tasks,
        'rank_rules':rank_rewards,'scenarios':scenarios,'item_names':items,
        'scope_notes':['P2新抓取配置是当前CSV，非2026年1月/6月逐版本冻结；历史真实数量以数仓为准。',
                       '概率期望模型不含定向卡/首次图鉴返饵；批量在起竿等级冻结，单条逐级模型仅为条件估计。']}
    save(ROOT/'evidence/model.json',gt)
    print('fish=',len(fish),'fish_errors=',len(mismatch),'drop_errors=',len(drop_errors),'level_errors=',len(lev_errors))
    print('pools',[(r['level'],round(r['point_per_bait'],4),r['quality_probability']) for r in pools if r['farm']==21760001])
    print('bp',bp);print('packs',[(r['id'],r['price'],r['bait']) for r in packs])
    print('exchange',len(exchanges),'pool_cost',sum(r['x3_price']*r['x3_limit'] for r in exchanges))
    print('rods matches',[r['matches'] for r in rods])

if __name__=='__main__':main()
