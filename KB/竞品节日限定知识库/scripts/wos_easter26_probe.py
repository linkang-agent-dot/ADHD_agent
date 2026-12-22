"""Locate same-directory Easter pass references for paid daily-task reward multiplier."""
import csv
import json
import sys
from wos_art_probe import BASE, rows


def main():
    lang = {r['key']:r['text'] for r in rows('lang_zh_cn.csv')}
    keys = {k for k,v in lang.items() if any(s in v for s in ['色彩灵感','绝妙灵感'])}
    hit = []
    for p in BASE.glob('*.csv'):
        if p.name=='lang_zh_cn.csv':
            continue
        with p.open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                values = list(r.values())
                if any('easter26' in str(v).lower() or any(k in str(v) for k in keys) for v in values):
                    hit.append({'file':p.name,'row':r,'texts':{k:lang[v] for k,v in r.items() if v in lang}})
    config = next(r for r in rows('fes_bp_dailytask_config.csv') if r['id']=='2422011')
    groups = [r for r in rows('fes_bp_dailytask_group.csv') if r['group']==config['group']]
    activity = next(r for r in rows('activity_prefab.csv') if r['id']==config['id'])
    assert json.loads(activity['duration'])[0] == 604800
    assert len(groups)==6 and {r['reward_group'] for r in groups}==set(map(str,range(21,27)))
    assert config['payment_id']=='0' and config['type']=='1'
    output = {'language':{k:lang[k] for k in keys}, 'references':hit, 'activity':activity,
              'daily_config':config,'variant_groups':groups,
              'price_status':'type1且payment_id0，需要对应购买分支；不认定免费，不套用其它活动4.99',
              'version_scope':'raw_1.34.19 directory only; APK and same-version execution code not independently bound'}
    (BASE.parent/'wos_easter26_multiplier_evidence.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False)[:16000])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
