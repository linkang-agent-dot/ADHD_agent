"""单渔场图鉴承接大富翁全阶段奖：只出方案，不改TSV。"""
from pathlib import Path
import base64,collections,csv,io,json,subprocess,sys
import numpy as np
import markdown

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'单渔场图鉴阶段投放_20261106'
REPO=r'C:\x3-project'
FARM='21760001'
STAGES=[2,4,6,8,12,16,20,22,24,28,30,32]

def main():
    OUT.mkdir(exist_ok=True)
    # Rebuild from the same frozen source; another window may advance origin meanwhile.
    cost_source=OUT/'预期成本数据.json'
    stage_source=OUT/'阶段迁移数据.json'
    if cost_source.exists():ref=json.loads(cost_source.read_text('utf-8'))['ref']
    elif stage_source.exists():ref=json.loads(stage_source.read_text('utf-8'))['ref']
    else:ref=subprocess.check_output(['git','-C',REPO,'rev-parse','origin/dev_festival']).decode().strip()
    def read(name):
        raw=subprocess.check_output(['git','-C',REPO,'show',ref+':gdconfig/tsv/'+name+'.tsv'])
        rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
        return [dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]
    rw=read('Reward__Reward')
    voyage=read('ActvVoyage__ActvVoyageOtherReward')
    source=sorted([r for r in voyage if r['Group']=='113'],key=lambda r:int(r['NeedTime']))
    def reward(rid):
        goods=collections.Counter()
        for r in rw:
            if r['RewardID']!=rid:continue
            assert r['DropType']=='1' and r['DropPara']=='10000'
            assert not r['MaxNum'] or r['MaxNum']==r['MinNum']
            goods[r['ItemID']]+=int(r['MinNum'])
        return dict(goods)
    combined={}
    for r in source:
        n=int(r['NeedTime']);z=combined.setdefault(n,{'source_need':n,'source_row_ids':[],'source_rewards':[],'goods':collections.Counter()})
        z['source_row_ids'].append(r['ID']);z['source_rewards'].append(r['RewardID']);z['goods'].update(reward(r['RewardID']))
    assert len(source)==13 and len(combined)==12
    total=collections.Counter()
    for z in combined.values():total.update(z['goods'])
    assert dict(total)=={'52003':40,'180097':8},total
    fish=read('ActvFishingGameFish__ActvFishingGameFish')
    first=sorted([f for f in fish if f['FarmID']==FARM],key=lambda f:int(f['ID']))
    assert len(first)==32
    index={r['ID']:i for i,r in enumerate(first)}
    levels=sorted([r for r in read('ActvFishingGameLevel__ActvFishingGameLevel') if r['FarmID']==FARM],key=lambda r:int(r['ExpThreshold']))
    drops=read('ActvFishingGameDrop__ActvFishingGameDrop')
    cdfs=[];ids=[]
    for level in levels:
        pool=[r for r in drops if r['PoolID']==level['DropPoolID']]
        cdfs.append(np.cumsum(np.array([int(r['Weight']) for r in pool],dtype=float))/sum(int(r['Weight']) for r in pool))
        ids.append(np.array([index[r['FishID']] for r in pool],dtype=np.uint32))
    # Successful catch count only; no cash-depth equivalence is inferred.
    seed=20261106;players=5000;cap=10000;rng=np.random.default_rng(seed)
    mask=np.zeros(players,dtype=np.uint32);unique=np.zeros(players,dtype=np.int16)
    times=np.zeros((len(STAGES),players),dtype=np.int32)
    thresholds=[int(r['ExpThreshold']) for r in levels]
    quality_bait=np.array([int(f['ActivationBaitCount']) for f in first],dtype=np.int32)
    rebate=np.zeros(players,dtype=np.int32);rebates_at_stage=np.zeros_like(times)
    for catch in range(1,cap+1):
        lev=np.searchsorted(thresholds,catch-1,side='right')-1
        draw=ids[lev][np.searchsorted(cdfs[lev],rng.random(players),side='right')]
        bit=np.left_shift(np.uint32(1),draw);new=(mask&bit)==0
        mask|=bit;unique+=new;rebate+=new*quality_bait[draw]
        for k,count in enumerate(STAGES):
            hit=(times[k]==0)&(unique>=count)
            times[k,hit]=catch;rebates_at_stage[k,hit]=rebate[hit]
        if np.all(times[-1]):break
    assert np.all(times), 'censored trajectories must not be silently averaged'
    stats=[]
    for k,n in enumerate(STAGES):
        stats.append({'unique_fish':n,'mean_successful_catches':float(np.mean(times[k])),
                      'p50_successful_catches':float(np.quantile(times[k],.5)),
                      'p90_successful_catches':float(np.quantile(times[k],.9)),
                      'mean_first_fish_rebate_earned':float(np.mean(rebates_at_stage[k]))})
    proposed=[];cumulative=collections.Counter()
    for n,src,stat in zip(STAGES,combined.values(),stats):
        goods={('NEW_FISH_CARD' if k=='180097' else k):v for k,v in src['goods'].items()}
        cumulative.update(goods)
        proposed.append({**src,'goods':dict(src['goods']),'target_goods':goods,'target_unique_fish':n,
                         'cumulative':dict(cumulative),'material_reference_usd_excluding_card':goods.get('52003',0)*10,**stat})
    old_stages=[r for r in read('ActvFishingGameMilestone__ActvFishingGameMilestone') if r['FarmID']==FARM]
    old_goods=collections.Counter()
    for r in old_stages:old_goods.update(reward(r['RewardID']))
    # Preserve each daily fish's position/quality counterpart in the retained farm.
    fishbyid={f['ID']:f for f in fish};equiv={f['DisplayOrder']:f for f in first}
    rank_map=[]
    for r in read('ActvFishingGameRank__ActvFishingGameRank'):
        if r['Scope']!='DAILY_TARGET_MAX_WEIGHT':continue
        old=fishbyid[r['FishID']]
        if old['FarmID']==FARM:continue
        new=equiv[old['DisplayOrder']];assert old['Quality']==new['Quality']
        rank_map.append({'rank_id':r['ID'],'day':int(r['DayIndex'])+1,'old_fish':old['ID'],'new_fish':new['ID'],
                         'new_item':new['ItemID'],'new_min_gram':int(new['MinWeightGram']),'new_max_gram':int(new['MaxWeightGram'])})
    first_bait=sum(int(f['ActivationBaitCount']) for f in first)
    assert first_bait==196 and len(rank_map)==7
    data={'status':'proposed_mapping_not_configured','user_decisions':['只做一个渔场','大富翁全部阶段投放迁入钓鱼图鉴'],
          'assumption':'保留默认渔场21760001及其32鱼；用户未另指定64鱼合并，故先以现有单渔场32鱼出稿。',
          'ref':ref,'source_group':113,'source_rows':source,'source_reward_total':dict(total),
          'proposed_stages':proposed,'old_retained_farm_stage_goods':dict(old_goods),
          'replacement_rule':'替换旧图鉴阶段奖；首次鱼种返饵独立保留。不再另发350/700/1000/1500条成功钓鱼卡奖励。',
          'first_fish_bait_total':first_bait,'daily_rank_remap':rank_map,
          'simulation':{'players':players,'seed':seed,'cap':cap,'all_paths_complete':True,'last_simulated_catch':catch,
                        'assumptions':['新账号从0经验开始，成功钓1鱼加1经验，沿现有等级池','逐条钓、100%成功、无定向辅助、无概率/鱼池改动；批量档需另核批次锁池','鱼种数按每种鱼首次出现累计；阶段每档一次','返饵只记入已获得数量，不把返饵再按现金成本加入次数模拟','源NeedTime含义和两玩法实际付费深度需继续对齐，未断言门槛等价']},
          'config_changed':False}
    (OUT/'阶段迁移数据.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 单渔场图鉴承接大富翁阶段投放','',
           '**已定方向**：只做一个渔场，大富翁完整阶段投放迁到图鉴收集进度。**本稿门槛为建议**，不冒称已经改入游戏。',
           '', '先按保留默认渔场的32种鱼出稿。来源为黑五大富翁P1阶段组113：13条奖励行、12个不同门槛，合计万能传奇信物40个＋纪念卡8张；源1000门槛的卡2张与信物6个合并在同一图鉴档，均保留。',
           '', '## 完整阶段表（每档新增奖励）','',
           '|建议收集种数|源大富翁门槛|本档奖励|累计卡|累计信物|成功钓鱼次数：中位 / P90¹|',
           '|---|---|---|---|---|---|']
    for r in proposed:
        g=r['target_goods'];text='＋'.join(([f"万能传奇信物×{g['52003']}"] if g.get('52003') else [])+([f"钓鱼大师纪念卡×{g['NEW_FISH_CARD']}"] if g.get('NEW_FISH_CARD') else []))
        lines.append(f"|{r['target_unique_fish']}种|{r['source_need']}|{text}|{r['cumulative'].get('NEW_FISH_CARD',0)}|{r['cumulative'].get('52003',0)}|{r['p50_successful_catches']:.0f} / {r['p90_successful_catches']:.0f}|")
    lines+=['','¹按现有等级/概率，5000条新账号模拟轨迹，逐条钓、100%成功、无定向辅助。批量档需再核整批锁池与等级刷新。是钓鱼成功条数，不是外购饵数或现金；首次返饵、BP、礼包与失败率会改变现金路径。不是把大富翁原门槛机械换单位，也未证明两个玩法同付费深度。',
            '', '## 奖励预算与互斥', '',
            '- 大富翁阶段的40信物与8卡全部迁移，卡替换成新钓鱼卡；材料原数量保持。',
            '- 万能传奇信物沿X3价值口径$10/个，已知材料参考$400；卡没有独立公允美元锚，保留同款渠道数量守恒，不拿兑换机会成本冒充卡价。',
            '- 原保留渔场阶段的11深海自选箱＋15信物由新表替换；第二渔场整条阶段线取消。原第二渔场4种给的2定向辅助也随旧阶段退出，若需保留教学用途必须另列预算，不能隐性叠回。',
            '- 首次鱼种返饵3/5/10/20仍保留：32种合计196饵；不再按双场392饵计。重复钓同种不重复返。',
            '- 原草案按成功钓鱼350/700/1000/1500发8卡的独立线取消；8卡只在本图鉴的16/24/28/30种档发，避免同一份阶段卡双投。',
            '- 成就礼包6卡＋图鉴8卡＋兑换6卡＝20卡满级仍为现有配套草案；此次只确认阶段迁图鉴，未把所有赠饵、门槛或店价一并当成定稿。',
            '', '## 单渔场必须一起处理', '',
            '|日榜天数|旧目标鱼ID|建议新目标鱼ID|新鱼重量范围（克）|','|---|---|---|---|']
    for r in rank_map:lines.append(f"|{r['day']}|{r['old_fish']}|{r['new_fish']}|{r['new_min_gram']}～{r['new_max_gram']}|")
    lines+=['', '日榜现7条目标全指第二渔场。建议按同展示位置、同品质对应到保留渔场，并用新鱼自身Min/MaxWeight更新目标区间；不只隐藏切场按钮而留不可钓目标。',
            '', '配置/代码交接：默认场与唯一渔场列表→32鱼及8级鱼池→本图鉴12档→新Reward与新卡→日榜7目标。本期客户端只展示一个渔场，服务端也需拒绝本期第二场的切场/钓鱼请求；不能只隐藏页签。保留历史表行与已有资产，不为清理删除。正式ID由代码窗口统一分配。',
            '', '## 重算与限制', '',f'来源origin/dev_festival@{ref}；运行tools/single_farm_atlas.py生成JSON和本页。模拟seed={seed}，N={players}，上限{cap}，全部轨迹完整结束。门槛是可审建议；本轮未改TSV、未提交、未导表、未部署。']
    cost_path=OUT/'预期成本数据.json'
    if cost_path.exists():
        from atlas_cost import markdown_section
        cost=json.loads(cost_path.read_text('utf-8'))
        assert cost['ref']==ref,'成本源ref已过期，请先重算atlas_cost.py'
        position=lines.index('## 完整阶段表（每档新增奖励）')
        lines[position:position]=markdown_section(cost,proposed)
    text='\n'.join(lines)
    md=OUT/'单渔场图鉴阶段投放_方案.md';md.write_text(text,encoding='utf-8')
    css='body{margin:0;background:#edf1f1;color:#203640;overflow-wrap:anywhere;font:17px/1.75 "Microsoft YaHei",sans-serif}main{max-width:1120px;margin:auto;background:white;padding:30px}h1,h2{color:#145d6b}table{border-collapse:collapse;width:100%;font-size:16px}td,th{border:1px solid #ccd8dc;padding:10px;text-align:left}th{background:#e7f0f2}li{margin:10px 0}code{word-break:break-all}@media(max-width:700px){main{padding:18px 12px}.table-wrap{overflow:auto}table{min-width:820px}}'
    body=markdown.markdown(text,extensions=['tables','fenced_code']).replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
    out=OUT/'单渔场图鉴阶段投放_单文件.html';out.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>单渔场图鉴阶段投放</title><style>'+css+'</style><main>'+body+'</main></html>',encoding='utf-8')
    print(json.dumps({'path':str(out),'total':dict(total),'stages':[(r['target_unique_fish'],round(r['p50_successful_catches'])) for r in proposed],'last_catch':catch},ensure_ascii=False))

if __name__=='__main__':main()
