"""三目标唯一奖励参数；17:18用户定反馈方向，整轮预算守恒。"""
from pathlib import Path
import json

HIT_REWARDS=(2,5,10)
COMPLETE_REWARDS=(62,120,240)
ROUND_REWARDS=tuple(3*h+c for h,c in zip(HIT_REWARDS,COMPLETE_REWARDS))
THIRD_REWARDS=tuple(h+c for h,c in zip(HIT_REWARDS,COMPLETE_REWARDS))
RULE_VERSION='20261109_1718_completion_majority'

def reward_record():
    r=Path(__file__).resolve().parents[1]
    d=json.loads((r/'evidence/per_bait_value.json').read_text(encoding='utf-8'))
    anchor=next(z for z in d['fish_shop'] if z['x3_name']=='1小时通用加速')
    assert anchor['x3_price']==60 and anchor['known_unit_gems']==800 and anchor['x3_quantity']==1
    unit=anchor['known_unit_gems']/500/anchor['x3_price']
    return {'version':RULE_VERSION,'hit':list(HIT_REWARDS),'completion_extra':list(COMPLETE_REWARDS),
            'third_total':list(THIRD_REWARDS),'round_total':list(ROUND_REWARDS),
            'completion_share':[c/t for c,t in zip(COMPLETE_REWARDS,ROUND_REWARDS)],
            'valuation':{'basis':'商店1小时通用加速：60鱼币兑换1个，官方价值800钻，500钻=1美元',
                         'exchange_id':anchor['id'],'coin_per_unit':60,'unit_usd':1.6,'pro_rata_usd_per_coin':unit,
                         'limit':anchor['x3_limit'],'source':'evidence/per_bait_value.json',
                         'caveat':'按通用加速兑换比例折算的用途价值；须攒够60币且受限购约束，不是鱼币固定市价、单笔可提现价值或取得现金成本。'},
            'hit_reference_usd':[h*unit for h in HIT_REWARDS],
            'completion_reference_usd':[c*unit for c in COMPLETE_REWARDS]}
