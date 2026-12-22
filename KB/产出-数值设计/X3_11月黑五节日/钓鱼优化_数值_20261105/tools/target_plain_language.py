"""三目标白话例子与同预算整期对比；复用现有购买/钓鱼规则。"""
from pathlib import Path
import json,hashlib
import numpy as np
from exchange_cost_20261109 import simulate,table
from exchange_cost_report import policy_text
from target_rewards import reward_record
from token_value_basis import coin_reference_usd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/三目标白话'

def calculate():
    OUT.mkdir(exist_ok=True)
    d=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))
    m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    ach=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text(encoding='utf-8'))
    stage=json.loads((ROOT/'单渔场图鉴阶段投放_20261106/图鉴阶段_当前调整.json').read_text(encoding='utf-8'))
    fish=sorted([f for f in m['fish'] if f['farm']==21760001],key=lambda f:f['id']);index={f['id']:i for i,f in enumerate(fish)}
    levels=[l for l in m['pool_model'] if l['farm']==21760001]
    thresholds=np.array([l['threshold'] for l in levels],np.int64);prob=np.zeros((8,32))
    drops=table('ActvFishingGameDrop__ActvFishingGameDrop')
    for li,l in enumerate(levels):
        rows=[z for z in drops if int(z['PoolID'])==l['pool']];total=sum(int(z['Weight']) for z in rows)
        for z in rows:prob[li,index[int(z['FishID'])]]=int(z['Weight'])/total
    cdf=np.cumsum(prob,axis=1);cdf[:,-1]=1
    cat=d['catalog']
    arr=lambda key:np.array([z[key] for z in cat],np.int64)
    args=(thresholds,prob,cdf,np.array([f['point'] for f in fish],np.int64),np.array([f['quality'] for f in fish],np.int64),
          np.array([f['bait'] for f in fish],np.int64),np.array([[50,30,20,0],[30,30,30,10],[10,30,40,20]],np.int64),
          arr('cents'),arr('bait'),arr('assist'),arr('limit'),np.array([z['successful_fish'] for z in ach['packs']],np.int64),
          np.empty(0,np.int64),np.empty(0,np.int64),np.array([s['target_unique_fish'] for s in stage['active_stages']],np.int64),
          np.array([s['target_goods'].get('NEW_FISH_CARD',0) for s in stage['active_stages']],np.int64))
    cap=9993;screen=[]
    for i,p in enumerate(d['policies']):
        stats=np.zeros((256,10),np.int64)
        simulate(256,20261209,np.array(p,np.int64),*args,cash_cap=cap,period_stats=stats)
        screen.append(float(stats[:,2].mean()))
    winner=int(np.argmax(screen));best=np.zeros((2048,10),np.int64)
    simulate(2048,20261219,np.array(d['policies'][winner],np.int64),*args,cash_cap=cap,period_stats=best)
    general=[]
    for j,z in enumerate(d['general_basis']['classes']):
        stats=np.zeros((z['n'],10),np.int64)
        simulate(z['n'],20261229+j*100000,np.array(z['policy'],np.int64),*args,cash_cap=cap,period_stats=stats)
        general.append(stats)
    general=np.concatenate(general)
    def summary(a):
        assert (a[:,0]<=cap).all() and np.array_equal(a[:,2],a[:,4]+a[:,5])
        assert np.array_equal(a[:,4],a[:,6]+a[:,7])
        assert np.array_equal(a[:,4],a[:,8]+a[:,9])
        return dict(actual_cash_usd=float(a[:,0].mean()/100),successful_fish=float(a[:,1].mean()),total_coin=float(a[:,2].mean()),
                    completed_rounds=float(a[:,3].mean()),target_coin=float(a[:,4].mean()),ordinary_coin=float(a[:,5].mean()),
                    completed_round_coin=float(a[:,6].mean()),unfinished_round_coin=float(a[:,7].mean()),
                    hit_coin=float(a[:,8].mean()),completion_extra_coin=float(a[:,9].mean()),
                    round_p10_p50_p90=np.quantile(a[:,3],[.1,.5,.9]).tolist(),players=len(a))
    result={'budget_cap_usd':cap/100,'days':7,'status':'CONDITIONAL_ON_UNCONFIRMED_TARGET_AMOUNTS',
            'optimal':summary(best),'optimal_policy_id':winner,'optimal_policy':d['policies'][winner],
            'optimal_policy_description':policy_text(d['policies'][winner]).replace('缺饵才补，够本目标鱼币即停。','缺饵才补，在预算内用完可得鱼饵；不足购买下一包的余款保留。'),'general':summary(general),
            'screening':{'policies':len(screen),'samples_each':256,'seed':20261209,'objective':'maximise total fishing coins under the same budget cap'},
            'validation_seed':20261219,'general_seed':20261229,'source_cost_model_sha256':hashlib.sha256((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_bytes()).hexdigest(),
            'reward_rules':reward_record(),
            'example':{'round_grade':'稀有','fish':['海蚌','海星','鲭鱼'],'fish_ids':[217700030,217700031,217700032],
                       'default_rod_reward':[2,2,64],'round_total':68,'extra_completion_reward':62},
            'notes':['同一预算上限99.93美元，不是所有玩家实测均值；实际花费逐行列出，余款不强花。',
                     '最优是102策略中以本期总鱼币最多为目标筛选，不是“轮数最多”或全局理论最优；筛选后独立样本估计。',
                     '一般沿兑换成本页的P2最终竿档映射规则；两个情景都7天免费任务做满、100%成功、首次返饵按到手计，不限制操作时间。',
                     '三目标币含已完成轮奖励和期末未集齐下一轮的命中奖，也含对应鱼竿倍率；不能简单拿轮数乘68。',
                     '普通鱼与三目标分开记，逐轨迹两者合计严格等于总鱼币；两组不含排行奖励或商店消费。']}
    (OUT/'同预算整期对比.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

def md_intro():
    d=json.loads((OUT/'同预算整期对比.json').read_text(encoding='utf-8'))
    rules=reward_record();unit=coin_reference_usd()
    lines=['### 先看规则：钓到就算，不用交单','',
       '每轮随机给你3种不重复的目标鱼，钓到就自动打勾，只给一小份基础鱼币。3种全部集齐，才额外发大奖，主要价值放在这一次，随后刷新下一轮。同一种鱼一批只推进一次，本批多出的鱼照常按自身积分（Point）卖鱼币。推进目标的那1条不重复出售，最后一种仍有基础奖，但集齐大奖只发一次。','',
       '### 举个真实鱼种的例子','',
       '假设本轮抽到“稀有奖励档”，目标是**海蚌、海星、鲭鱼**，你用免费鱼竿逐条钓：','',
       '|钓到什么|自动发生什么|这次实际得到什么|按通用加速折算的参考美元价值|','|---|---|---|---|',
       f'|先钓到海蚌|海蚌打勾，基础反馈|鱼币×2|约${2*unit:.4f}|',
       f'|再钓到海星|海星打勾，基础反馈|鱼币×2|约${2*unit:.4f}|',
       f'|最后钓到鲭鱼|基础反馈后，三种集齐触发大奖，再刷新|基础鱼币×2＋集齐大奖鱼币×62＝64鱼币|基础约${2*unit:.4f}＋大奖约${62*unit:.4f}|',
       f'|这一轮三目标合计|三份小奖＋一份大奖|鱼币×68；大奖占91.2%|约${68*unit:.4f}|','',
       '以上3条不再另卖普通鱼价。若中途又钓到已经打勾的海蚌，它不再推进目标，按普通鱼卖2鱼币，仍未计鱼竿倍率。若3种都是首次收集，图鉴还可另领每种3鱼饵，共9鱼饵；这是首次收集奖，不会每轮重复给。目标鱼种的品质和本轮奖励档位是两回事，本例按本轮抽到的“稀有奖励档”给钱。','',
       '### 单条小奖、集齐大奖，分别值多少','',
       '**美元价值口径：**统一引用第0节「代币价值」的鱼币用途参考与整份/限购约束；本历史分配的参考美元也不另设币价，不是立即可兑换金额、固定币价或玩家购包花费，也不与整期ROI重复相加。','',
       '|本轮奖励档|每种首次命中：基础反馈|基础参考USD／次|三种集齐：另发大奖|大奖参考USD／轮|大奖占整轮价值|整轮总币|',
       '|---|---|---|---|---|---|---|']
    for i,name in enumerate(['稀有','史诗','传说']):
        lines.append(f"|{name}|鱼币×{rules['hit'][i]}|约${rules['hit_reference_usd'][i]:.4f}|鱼币×{rules['completion_extra'][i]}|约${rules['completion_reference_usd'][i]:.4f}|{rules['completion_share'][i]:.1%}|{rules['round_total'][i]}|")
    lines += ['', '以上均为鱼竿加成前，免费／×5／×10／最高竿分别乘1／1.2／1.6／2，整批合计向下取整；同一轮不会多发一份“第三条合计”。反馈方向已由用户定稿，本次数量按方向重分配，整轮68／135／270币保持原预算。','',
       '### 一期一般和优化路线，分别能集齐多少轮','',
       '**用同一个7天预算上限$99.93比较**：两边都先计免费任务和首次返饵。一般路线沿P2竿档迁移的普通购包规则；优化路线在102条合法策略里选本期总鱼币最多的一条，并用独立样本估计。它不是所有玩家的实际平均，也不是全局理论最优。','',
       '|7天路线|预算上限|实际平均花费|平均钓鱼数|平均集齐轮数|三目标累计奖励|普通鱼累计鱼币|合计鱼币|',
       '|---|---|---|---|---|---|---|---|']
    for label,key in [('一般路线','general'),('候选最优路线','optimal')]:
        z=d[key];lines.append(f"|{label}|$99.93|${z['actual_cash_usd']:.2f}|{z['successful_fish']:.0f}条|{z['completed_rounds']:.2f}轮|鱼币×{z['target_coin']:.0f}|鱼币×{z['ordinary_coin']:.0f}|鱼币×{z['total_coin']:.0f}|")
    lines+=['', '轮数是多次模拟的平均，单个玩家只会集齐整数轮。三目标累计奖励含鱼竿加成，以及期末没集齐下一轮但已领取的命中奖；所以不能把轮数直接乘68。以上均按100%成功、7天任务做满、不限制操作时间，不含榜奖，也没扣商店兑换支出。','',
            '|7天路线|单条基础奖累计鱼币|基础奖参考USD|集齐大奖累计鱼币|大奖参考USD|',
            '|---|---|---|---|---|']
    for label,key in [('一般路线','general'),('候选最优路线','optimal')]:
        z=d[key];lines.append(f"|{label}|{z['hit_coin']:.1f}|约${z['hit_coin']*unit:.2f}|{z['completion_extra_coin']:.1f}|约${z['completion_extra_coin']*unit:.2f}|")
    lines+=['','上表拆账已含鱼竿倍率，大奖只在集齐时计入；整批结算舍入尾差归基础奖，逐轨迹基础＋大奖＝三目标总币。参考美元只解释价值分配，实际取得成本请看“兑换预期美元”。','',
            '**候选最优这期怎么买、怎么钓：**'+d['optimal_policy_description'],'',
            '**一般路线怎么走：**先用免费供给；按P2两期付费人群的最高竿档分布映射不买竿/×5/×10/逐档满竿；缺饵先看BP和存钱罐，其他可解锁成就与补给从低价往高价买，使用已购竿批量钓。','']
    return '\n'.join(lines)

if __name__=='__main__':calculate()
