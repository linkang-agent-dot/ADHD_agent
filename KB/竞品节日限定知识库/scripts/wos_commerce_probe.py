"""Inspect exact commerce joins; keep undecoded condition/permission fields explicit."""
import json
import sys
from pathlib import Path
from wos_art_probe import BASE, rows


def main():
    lang = {r['key']:r['text'] for r in rows('lang_zh_cn.csv')}
    gift = rows('gift_config.csv')
    pay = {r['id']:r for r in rows('payment_config.csv')}
    items = {r['id']:r for r in rows('item_config.csv')}
    output = {}
    for name in ['infinite_box_gift.csv', 'multiple_choice_pack.csv']:
        rs = rows(name)
        sample = rs[:10]
        output[name] = {'count':len(rs),'sample':sample}
    refs = {r['recharge_idx'] for r in rows('infinite_box_gift.csv') if r['recharge_idx'] != '0'}
    connected = [r for r in gift if r['id'] in refs or r['gift_group'] in refs or r['gift_group']=='490009']
    output['gift_matches'] = [{'row':r,'name':lang.get(r['gift_name']), 'pay':pay.get(r['payment_id'])} for r in connected[:20]]
    output['choice_items'] = [{'id':r['content_id'],'item':items.get(r['content_id'])} for r in rows('multiple_choice_pack.csv')[:3]]
    output['language_rules'] = {k:v for k,v in lang.items() if any(s in k for s in ['infinite_box','multiple_choice','push_customize']) and any(s in v for s in ['购买','免费','解锁','重置','奖励','每日'])}
    (BASE.parent/'wos_commerce_probe_evidence.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False)[:18000])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
