"""Verify score thresholds use a server-populated score; regional prices are not a conversion."""
import json
from datetime import datetime
from pathlib import Path
from police_probe import BASE, rows

OUT=Path(__file__).resolve().parent.parent/'PoliceChief'
raw=BASE/'code/ActivityAccumulateChargeData.lua'
derived=BASE/'code/ActivityAccumulateChargeData.decompiled.lua'
assert raw.read_bytes().startswith(b'\x1bLJ\x02')
text=derived.read_text(encoding='utf-8')
assert 'score = tonumber(params.score) or 0' in text
assert 'self.detail_.score = tonumber(params.score) or 0' in text
assert 'row:charge_points() <= self.detail_.score' in text
assert 'self.detail_.rewarded[taskId] = true' in text
assert 'maxOpenParam <= tonumber(openParam)' in text
assert 'xyd.utils.activity.checkOpenCondition(openType, openParam, activityId)' in text
charge=[r for r in rows('activity_accumulate_charge') if r['activity_id']=='10137']
assert len(charge)==5 and all(r['open_type']=='1' and r['open_param']=='0' for r in charge)
prices=rows('giftbag_price'); symbols=rows('giftbag_price_symbol')
assert len(prices)==16 and next(r for r in prices if r['id']=='1')['us_price']=='0.99'
assert next(r for r in symbols if r['area_code']=='us_price')['price_symbol']=='$'
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'scope':'reconstructed client score threshold flow, no game execution',
    'threshold_rows':charge,'client_model':str(derived),
    'score_origin':'populateDetail params.score and ACCUMULATE_CHARGE_SCORE_CHANGE_PUSH params.score replace cached score',
    'eligibility':'unclaimed row with charge_points <= cached score; reward response marks task IDs claimed',
    'regional_price_rows':len(prices),'price_id1_us_field':'0.99','us_symbol':'$',
    'limitations':['regional price table is not a mapping from purchase SKUs to accumulate-charge score',
                  'token_price99 is not proven identical to charge_points99; do not infer $300 threshold',
                  'open_type1/open_param0 retained, activity checkOpenCondition implementation not decoded',
                  'score assignment plus claimed flags support client cumulative-threshold reading, not server implementation/deduction verification',
                  'no runtime purchase, receipt, grant, regional SDK or live score response captured']}
(OUT/'charge_client_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','server_score_cache':True,'price_rows':16,'cash_conversion_resolved':False},ensure_ascii=False))
