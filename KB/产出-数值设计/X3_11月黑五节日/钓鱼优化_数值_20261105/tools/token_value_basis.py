"""钓鱼美元换算唯一基础：从冻结官方道具值与实际商店读锚，不猜新道具价。"""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
GEMS_PER_USD=500

def official_unit_usd(item):
    d=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text(encoding='utf-8'))
    z=d.get(str(item))
    return z['gems']/GEMS_PER_USD if z and isinstance(z.get('gems'),(int,float)) else None

def legacy_speedup_valuation():
    shop=json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop']
    anchor=next(z for z in shop if z['id']==850110)
    assert anchor['x3_price']==60 and anchor['known_unit_gems']==800 and anchor['x3_quantity']==1
    unit=anchor['known_unit_gems']/GEMS_PER_USD/anchor['x3_price']
    # Preserve the old record shape so historical model data remains byte-for-byte untouched.
    return {'basis':'商店1小时通用加速：60鱼币兑换1个，官方价值800钻，500钻=1美元',
            'exchange_id':anchor['id'],'coin_per_unit':60,'unit_usd':1.6,'pro_rata_usd_per_coin':unit,
            'limit':anchor['x3_limit'],'source':'evidence/per_bait_value.json',
            'caveat':'按通用加速兑换比例折算的用途价值；须攒够60币且受限购约束，不是鱼币固定市价、单笔可提现价值或取得现金成本。'}

def fish_coin_valuation():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('policy')=='COPY_BOX16_1754':
        return {'basis':'17:54用户已定：1鱼币=1勋章，复制福箱25币换1神秘金属；600钻/个，500钻/USD','exchange_id':'COPY_135710','coin_per_unit':25,'unit_usd':1.2,'pro_rata_usd_per_coin':.048,'limit':100,'source':'同店同币反推_1754/对齐模型.json/基础16','caveat':'按同一商店原价作为统一比较尺；材料单档价值/币仍不同且有整份限购，非无限兑现币价。'}
    shop=json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop']
    anchor=next(z for z in shop if z['id']==850106)
    assert anchor['x3_item']=='55101' and anchor['x3_price']==1250 and anchor['x3_quantity']==34
    assert anchor['known_unit_gems']==600
    value=anchor['known_unit_gems']/GEMS_PER_USD*anchor['x3_quantity']
    return {'basis':'同款神秘金属共同标尺：1250鱼币换34金属；金属600钻/个，500钻=1美元',
            'exchange_id':850106,'coin_per_unit':1250,'unit_usd':value,
            'pro_rata_usd_per_coin':value/1250,'limit':anchor['x3_limit'],
            'source':'evidence/per_bait_value.json/850106 已核钻石价；老虎机参考同物品钻店30023=600钻',
            'caveat':'按同款金属做玩法横比；须整份兑换且限38份，不是无限可兑现的固定币价。'}

def coin_reference_usd():return fish_coin_valuation()['pro_rata_usd_per_coin']
def bait_recovery_usd():return 1/GEMS_PER_USD
def coin_recovery_usd():return official_unit_usd(1008)
