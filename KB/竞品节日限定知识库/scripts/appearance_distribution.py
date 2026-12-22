"""Attach exact item-ID references from actual reward/shop fields, without guessing prices."""
import csv,re
from collections import defaultdict

def attach(records,base):
    by_game=defaultdict(list)
    for r in records:
        if r.get('project'):by_game[r['project']].append(r)
    reward_names={'reward','rewards','rewardstr','rewardsend','rewarditem','reward_item','free_item','pay_item','itemid','item_id','reward_1','reward_2','reward_3','reward_4','reward_5','reward_6','reward_7'}
    for game,rs in by_game.items():
        by_id=defaultdict(list)
        for r in rs:
            r['acquisition_evidence']=[]
            for ident in r.get('item_ids',[]):
                if str(ident).isdigit() and int(ident)>=100000:by_id[str(ident)].append(r)
        if not by_id:continue
        folders=[base/game/'probe_20261116/tables']
        if game=='wos':folders.append(base/'art_inventory_20261117/wos_134_tables')
        for folder in folders:
            if not folder.is_dir():continue
            for path in folder.glob('*.csv'):
                if not re.search('reward|gift|shop|mall|exchange|calendar|level|rank|stage|pass',path.stem,re.I):continue
                with path.open(encoding='utf-8-sig',newline='') as f:
                    for row in csv.DictReader(f):
                        primary=next((k for k in ['id','ID','InternalId','_key'] if row.get(k)),None)
                        row_id=row.get(primary,'')
                        for field,value in row.items():
                            if not value or field.lower() not in reward_names:continue
                            matches=set(re.findall(r'(?<!\d)\d{6,}(?!\d)',value))&by_id.keys()
                            if not matches:continue
                            title=('兑换配置' if 'exchange' in path.stem.lower() else '礼包配置' if 'gift' in path.stem.lower() else '商店配置' if re.search('shop|mall',path.stem,re.I) else '奖励配置')
                            evidence={'channel':title,'source_row':path.stem+'.'+str(primary)+'='+str(row_id),'field':field,'value':value[:360],
                                'price_fields':{k:v for k,v in row.items() if re.fullmatch('price|Price|cost|Cost|price_usd|probability|weight',k) and v not in ['', '0']},
                                'scope':'当前包静态配置中的物品引用；未据此认定当前在售、实际付费或服务器实发。'}
                            for ident in matches:
                                for r in by_id[ident]:
                                    if len(r['acquisition_evidence'])<6:r['acquisition_evidence'].append(evidence)
