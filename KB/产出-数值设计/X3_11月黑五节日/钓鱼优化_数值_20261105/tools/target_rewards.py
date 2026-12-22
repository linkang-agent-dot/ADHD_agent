"""三目标唯一奖励参数；17:18用户定反馈方向，整轮预算守恒。"""
from pathlib import Path
import json
from token_value_basis import fish_coin_valuation

HIT_REWARDS=(2,5,10)
COMPLETE_REWARDS=(62,120,240)
ROUND_REWARDS=tuple(3*h+c for h,c in zip(HIT_REWARDS,COMPLETE_REWARDS))
THIRD_REWARDS=tuple(h+c for h,c in zip(HIT_REWARDS,COMPLETE_REWARDS))
RULE_VERSION='20261109_1718_completion_majority'

def reward_record():
    valuation=fish_coin_valuation();unit=valuation['pro_rata_usd_per_coin']
    return {'version':RULE_VERSION,'hit':list(HIT_REWARDS),'completion_extra':list(COMPLETE_REWARDS),
            'third_total':list(THIRD_REWARDS),'round_total':list(ROUND_REWARDS),
            'completion_share':[c/t for c,t in zip(COMPLETE_REWARDS,ROUND_REWARDS)],
            'valuation':valuation,
            'hit_reference_usd':[h*unit for h in HIT_REWARDS],
            'completion_reference_usd':[c*unit for c in COMPLETE_REWARDS]}
