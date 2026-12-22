"""Locate exact resource and rule references; do not equate manifest presence with downloads."""
import json
import re
import sys
from pathlib import Path
from wos_art_probe import BASE, rows


def main():
    lang = {r['key']:r['text'] for r in rows('lang_zh_cn.csv')}
    relevant = {k:v for k,v in lang.items() if re.search('festival_bp|christmas|easter',k,re.I) and
                re.search('排行|排名|永久|通行证|奖励|解锁|付费',v)}
    print('RULES',json.dumps(dict(list(relevant.items())[:40]),ensure_ascii=False))
    modules = json.loads(Path(r'D:\gamelab_cache\wos\probe_20261116\code_module_map.json').read_text(encoding='utf-8'))
    selected = {k:v for k,v in modules.items() if any(s in json.dumps(v) for s in ['ranking_reward','FestivalPassCheckRead','InfiniteBox','infinite_box_gift'])}
    print('OLD_VERSION_MODULE_LOCATORS',json.dumps(selected,ensure_ascii=False)[:9500])
    skins = json.loads((BASE.parent/'wos_seasonal_skin_chains.json').read_text(encoding='utf-8'))
    index = json.loads((BASE.parent/'wos_134_index/assets_1.34.19.json').read_text(encoding='utf-8'))
    refs = []
    for s in skins:
        keys = [s['resource'][k] for k in ['module_id','module_id_l','module_id_m','furnace_module_id','law_module_id'] if s['resource'][k]]
        patterns = [re.compile(r'(?<![a-z0-9])'+re.escape(x.lower())+r'(?![a-z0-9])') for x in keys]
        matches = {k:v for k,v in index.items() if any(p.search(k.lower()) for p in patterns)}
        refs.append({'skin_id':s['id'],'name':s['name'],'resource_keys':keys,'manifest_entries':matches,
                     'status':'版本目录索引已定位，src/device不代表gamelab独立文件可下载；实际原件未取'})
    (BASE.parent/'wos_skin_bundle_refs.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf-8')
    print('BUNDLE_REFS',json.dumps([{'name':r['name'],'bundles':len(r['manifest_entries']),'sum_bytes':sum(v['size'] for v in r['manifest_entries'].values())} for r in refs],ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
