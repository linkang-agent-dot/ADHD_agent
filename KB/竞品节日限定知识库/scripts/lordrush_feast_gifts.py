"""Trace selected feast add-on groups to tables, payment values and server-controlled stock."""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/lordrush/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'Lordrush'
def table(name):
    with (BASE/'tables'/('game_config_default_'+name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return {r['__key']:r for r in csv.DictReader(f)}
def block(name,needles):
    text=(BASE/'code'/name).read_text(encoding='utf-8')
    found=[p for p in text.split('-- BYTECODE --') if all('"'+n+'"' in p for n in needles)]
    assert len(found)==1,(name,needles,len(found))
    return found[0]
gifts=table('thanksgiving_feast_gift');offers=table('thanksgiving_feast_gift_board')
boards=table('thanksgiving_feast_board');pays=table('payment_config')
lang=json.loads((BASE/'lang/game_languages_local_zh_cn.json').read_text(encoding='utf-8'))
assert gifts['1']['activity_id']=='2908001'
assert json.loads(gifts['1']['condition'])==[23,1,147]
assert json.loads(gifts['1']['group'])==[290800101,290800102,290800103]
selected=[]
for oid,bid,qty,price,buy_limit in [('290800101',6,1,'4.99','2'),
                                   ('290800102',7,1,'19.99','2'),
                                   ('290800103',8,2,'99.99','5')]:
    row=offers[oid];pay=pays[row['payment_id']];board=boards[str(bid)]
    assert json.loads(row['board'])==[bid,qty]
    assert pay['price']==price and row['purchase_num']==buy_limit
    assert '24小时' in lang[board['gift_des']] and '盟友' in lang[board['gift_des']]
    selected.append({'offer':row,'payment':{k:pay[k] for k in ['__key','price','cents','google_payment']},
                     'board':board,'offer_name':lang[row['gift_name']],'board_name':lang[board['name']]})
remain=block('ThanksgivingFeastGiftItem.lst',['purchase_num','GetGiftBuyCount'])
assert 'SUBVV' in remain
buy=block('ThanksgivingFeastGiftItem.lst',['GetStageEndTime','ThanksgivingFeastGiftBuy','PayRead'])
assert all(k in buy for k in ['"RemainTimes"','"Doing"','"payment_id"','"req_gift_buy_free_gift"'])
display=block('ThanksgivingFeastGiftItem.lst',['TxtTimes','GetPrice','gift_reward_c'])
assert 'TGETB' in display and '"board"' in display
init=block('ThanksgivingCtrl.lst',['gift_group_idx','buy_count','stage_ts'])
notify=block('ThanksgivingCtrl.lst',['buy_count','CloseWaitTip','NOTIFY_THANKSGIVING_FEAST_GIFT_BUY'])
pay_call=block('ThanksgivingCtrl.lst',['GCtrl','PayCtrl','Buy'])
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'scope':'refinement of existing Thanksgiving feast case, no new supplement counted',
       'configured_group':gifts['1'],'offers':selected,
       'client_blocks':{'remaining':remain,'buy':buy,'display':display,'server_init':init,'server_count_update':notify,'payment_delegation':pay_call},
       'source_code':[{'file':str(BASE/'code'/n),'sha256':hashlib.sha256((BASE/'code'/n).read_bytes()).hexdigest()} for n in ['ThanksgivingFeastGiftItem.lst','ThanksgivingCtrl.lst']],
       'limits':['selected group only; raw condition23 bounds not decoded and current gift_group_idx not captured',
         'payment price values4.99/19.99/99.99 lack currency/SDK quote; GetPrice controls UI, not static Price alone',
         'purchase_num2/2/5 minus server buy_count; reset scope and actual stock unverified',
         'board tuple second slot displayed as quantity1/1/2; actual spawned tables/meal receipts not observed',
         'gift_reward_c personal materials and shared-table drop_conf_id kept separate; no full ally count or total economic value',
         'table skin_config still lacks6000160; no city classification inferred from resource castle filename']}
(OUT/'feast_gift_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'PASS','configured_group':1,'price_values':['4.99','19.99','99.99'],'table_quantities':[1,1,2],'new_case_added':False},ensure_ascii=False))
