"""Price one random resource gift; keep unpriced currency explicit, never zero it."""
from pathlib import Path
from decimal import Decimal as D
import csv,io,json,subprocess,hashlib
R=Path(__file__).resolve().parent
x=json.loads((R/'修订v2_奖励细则与收集百分比.json').read_text(encoding='utf8'))
raw=subprocess.check_output(['git','-C','C:/x3-project','show',x['source_ref']+':gdconfig/tsv/Shop__ShopItemCfg.tsv'])
rows=list(csv.reader(io.StringIO(raw.decode('utf8')),delimiter='\t'))
i=next(i for i,r in enumerate(rows) if r and r[0]=='ID')
shop={r[0]:dict(zip(rows[i],r)) for r in rows[i+1:] if r and r[0].isdigit()}
# Prefer visible ordinary diamond shop; where absent, explicitly use a visible VIP shelf.
ids={'55100':'1000040','55101':'30023','1008':'1000014','1142':'1000047','11004':'30018','7001':'1000001','160302':'30029','160303':'30030'}
prices={}
for item,sid in ids.items():
    s=shop[sid]
    assert s['ItemID']==item and s['ConsumeItem']=='1002' and all(s[k]=='1' for k in ('IsOn','Open','Show'))
    prices[item]={'diamonds':str(D(s['Price'])/D(s['BuyNum'])),'basis':f"ShopItemCfg {sid}；"+('普通钻石店' if s['ShopType']=='1011' else f"VIP{s['VipLevel']}货架，有限购"),'source_row':s}
historical={
 '19003':(500,Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_联盟总动员\数值\task_unit_value_calc.py'),'10-19单位价值：常规礼包1本/$，500钻/本；7月旧口径1000未沿用'),
 '165905':(300,Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_英雄养成手册\手册推广_船只海妖_数值v1_20260714.md'),'7-14手册价值锚表：道具表300钻/袋')}
for item,(value,path,note) in historical.items():
    assert path.is_file()
    prices[item]={'diamonds':str(value),'basis':note,'source_file':str(path),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
prices['1143']={'diamonds':None,'basis':'缺独立钻石价；秘币直购包夹带钻石，不能把整包金额直接归给秘币'}
values={}
for box,pool in x['pools'].items():
    entries=[];known=D(0);unknown=[]
    for e in pool['entries']:
        p=D(e['weight'])/D(pool['weight_sum']);price=prices[e['item_id']]['diamonds']
        part=None if price is None else D(price)*D(e['quantity'])*p
        if part is None:unknown.append({'item_id':e['item_id'],'expected_quantity':str(p*D(e['quantity']))})
        else:known+=part
        entries.append({**e,'unit_diamonds':price,'expected_diamonds':None if part is None else str(part)})
    values[box]={'priced_expected_diamonds':str(known),'priced_usd_equivalent':str(known/D(500)),'complete':not unknown,'unpriced_expected_items':unknown,'entries':entries}
out={'source_ref':x['source_ref'],'shop_sha256':hashlib.sha256(raw).hexdigest(),'method':'Σ(单项数量×概率×单价)；优先普通钻石店，缺项用注明VIP门槛的货架与历史数值锚；非统一原价、非现金返还','usd_diamonds':500,'prices':prices,'values':values,'gsheet_live_status':'invalid_grant，现用冻结配置与注明日期的历史锚，未宣称读取在线价值表'}
(R/'单盒价值_估值取证.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(values,ensure_ascii=False))
