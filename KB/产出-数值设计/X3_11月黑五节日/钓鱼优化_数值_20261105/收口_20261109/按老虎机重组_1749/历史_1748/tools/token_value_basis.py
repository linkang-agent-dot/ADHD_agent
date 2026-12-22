"""钓鱼美元换算唯一基础：从冻结官方道具值与实际商店读锚，不猜新道具价。"""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
GEMS_PER_USD=500

def official_unit_usd(item):
    d=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text(encoding='utf-8'))
    z=d.get(str(item))
    return z['gems']/GEMS_PER_USD if z and isinstance(z.get('gems'),(int,float)) else None

def fish_coin_valuation():
    shop=json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop']
    anchor=next(z for z in shop if z['id']==850110)
    assert anchor['x3_price']==60 and anchor['known_unit_gems']==800 and anchor['x3_quantity']==1
    unit=anchor['known_unit_gems']/GEMS_PER_USD/anchor['x3_price']
    # Preserve the old record shape so historical model data remains byte-for-byte untouched.
    return {'basis':'商店1小时通用加速：60鱼币兑换1个，官方价值800钻，500钻=1美元',
            'exchange_id':anchor['id'],'coin_per_unit':60,'unit_usd':1.6,'pro_rata_usd_per_coin':unit,
            'limit':anchor['x3_limit'],'source':'evidence/per_bait_value.json',
            'caveat':'按通用加速兑换比例折算的用途价值；须攒够60币且受限购约束，不是鱼币固定市价、单笔可提现价值或取得现金成本。'}

def coin_reference_usd():return fish_coin_valuation()['pro_rata_usd_per_coin']
def bait_recovery_usd():return 200/GEMS_PER_USD
def coin_recovery_usd():return official_unit_usd(1008)
