"""Prepare the actual four LA UI/world display assets with their original dependency closure."""
import hashlib,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collect_eight_game_assets import CACHE,get
GAME='last_asylum'
P=CACHE/GAME/'city_presentation'
def main():
    displays=json.loads((P/'original_display_components.json').read_text(encoding='utf-8'))
    meta=json.loads((P/'original_index/bundles_meta.json').read_text(encoding='utf-8'))
    roots={b['bundle'] for r in displays for b in r['bundles']}
    seen=set();queue=list(roots)
    while queue:
        b=queue.pop()
        if b in seen:continue
        seen.add(b);queue.extend(x for x in meta[b].get('deps_bundle',[]) if x in meta)
    total=sum(meta[b].get('size',0) for b in seen)
    print(json.dumps({'roots':len(roots),'bundles':len(seen),'bytes':total},ensure_ascii=False),flush=True)
    assert total<2_000_000_000, 'Review large dependency closure before fetching'
    directories={}
    for parent in sorted({Path(b).parent.as_posix() for b in seen}):
        digest=hashlib.sha256(parent.encode()).hexdigest()[:12]
        listing=get(GAME,'entries','city_presentation/pack_directories/'+digest+'.json',path='raw/bundles/'+parent)
        directories[parent]={x['name']:x for x in listing['items'] if not x['dir']}
    def download(b):
        entry=directories[Path(b).parent.as_posix()][Path(b).name]
        path=get(GAME,'download','city_presentation/restore_pack/bundles/'+b,parse=False,url=entry['url'])
        return {'bundle':b,'path':str(path),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source_url':'https://gamelab.tap4fun.com'+entry['url']}
    with ThreadPoolExecutor(max_workers=6) as pool:files=list(pool.map(download,sorted(seen)))
    result={'purpose':'Restore actual LA appearance UI and world-map presentation, not standalone geometry thumbnails','source_unity_version':'2022.3.62f1','roots':sorted(roots),'files':files,'assets':[]}
    names={'build_pifu_guiyixiaowu':'诡奇小屋','build_pifu_shuishanghuati':'黑鸦堡垒','build_pifu_huanxiangzhicheng':'幻想之城','build_pifu_haidaochuan':'惊魂号'}
    for row in displays:
        result['assets'].append({'name':names[row['assetPath']],'assetPath':row['assetPath'],'sources':row['sources'],'display_types':{'ui':next(b['types'] for b in row['bundles'] if '/ui_' in '/'+b['bundle']),'world':next(b['types'] for b in row['bundles'] if '/scenes_' in '/'+b['bundle'])},'status':'Original assets and dependency closure retrieved; full runtime combination not yet verified'})
    out=P/'restore_pack/manifest.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'manifest':str(out),'downloaded':len(files),'actual_bytes':sum(f['bytes'] for f in files)},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
