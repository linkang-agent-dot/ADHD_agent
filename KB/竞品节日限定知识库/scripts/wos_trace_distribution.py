"""Trace exact known WOS skin item IDs through downloaded same-directory tables."""
import csv
import json
import re
import sys
from pathlib import Path
from wos_art_probe import BASE, rows


def main():
    lang = {r['key']:r['text'] for r in rows('lang_zh_cn.csv')}
    skins = json.loads((BASE.parent/'wos_seasonal_skin_chains.json').read_text(encoding='utf-8'))
    items = rows('item_config.csv')
    related = []
    for s in skins:
        variants = [r for r in items if s['name'] in lang.get(r['name'], r['name'])]
        related.append({'skin_id':s['id'], 'name':s['name'], 'items':[
            {'id':r['id'],'name':lang.get(r['name']),'description':lang.get(r['desc']), 'row':r} for r in variants]})
    ids = {v['id'] for s in related for v in s['items']}
    pattern = re.compile(r'(?<!\d)('+'|'.join(sorted(ids))+r')(?!\d)')
    hits = []
    for path in sorted(BASE.glob('*.csv')):
        if path.name in ['lang_zh_cn.csv','item_config.csv','skin_config.csv','skin_resources.csv']:
            continue
        with path.open(encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                matches = {k: sorted(set(pattern.findall(str(v)))) for k,v in r.items() if pattern.search(str(v))}
                if matches:
                    hits.append({'file':path.name,'id':r.get('id'),'fields':matches,'row':r,
                                 'texts':{k:lang[v] for k,v in r.items() if v in lang}})
    out = {'version_scope':'raw_1.34.19 only; no cross-version code inference', 'related_items':related,
           'hits':hits, 'searched_csv_count':len(list(BASE.glob('*.csv')))}
    target = BASE.parent/'wos_skin_distribution_evidence.json'
    target.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'related':[{'name':r['name'],'items':[(v['id'],v['name']) for v in r['items']]} for r in related],
                      'hit_count':len(hits),'hits':[{'file':h['file'],'id':h['id'],'fields':h['fields'],'texts':h['texts']} for h in hits[:30]]},ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
