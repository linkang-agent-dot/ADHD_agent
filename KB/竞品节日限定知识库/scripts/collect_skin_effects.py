"""Fetch exact exported VFX playback previews; never animate an icon as a substitute."""
import json,math,hashlib
from pathlib import Path
from PIL import Image
from collect_eight_game_assets import get,CACHE,ROOT

def stem(v):return str(v).replace('\\','/').rsplit('/',1)[-1].removesuffix('.prefab').lower()

def main():
    records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
    resolved={}
    for game in ['last_war','last_asylum','Top-Force']:
        first=get(game,'assets','vfx/catalog_p1.json',asset_type='vfx',page=1)
        items=list(first['items'])
        for page in range(2,math.ceil(first['total']/first.get('page_size',60))+1):
            items.extend(get(game,'assets',f'vfx/catalog_p{page}.json',asset_type='vfx',page=page)['items'])
        print(json.dumps({'game':game,'vfx_total':len(items)},ensure_ascii=False),flush=True)
        for r in records:
            if r.get('project')!=game or r['kind']!='主城特效':continue
            wanted={stem(v) for v in r['resource_keys'].values()}
            matched=[a for a in items if stem(a['name']) in wanted]
            if not matched:continue
            a=matched[0];digest=hashlib.sha256(a['id'].encode()).hexdigest()[:16]
            detail=get(game,'files',f'vfx/{digest}_files.json',asset_type='vfx',asset_id=a['id'])
            gif=next((f for f in detail['files'] if f['path']=='preview.gif'),None)
            if not gif:continue
            path=get(game,'download',f'vfx/{digest}.gif',parse=False,url=gif['url'])
            with Image.open(path) as im:
                frames=im.n_frames;size=im.size
                hashes=set()
                for n in range(0,frames,max(1,frames//12)):
                    im.seek(n);hashes.add(hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest())
            problems=detail.get('asset',{}).get('problems',[])
            resolved[r['key']]={'path':str(path),'label':'资源实际播放 GIF'+(' · 导出有报错' if problems else ''),
                'source_url':'https://gamelab.tap4fun.com'+gif['url'],'width':size[0],'height':size[1],
                'binding':'配置资源名与 VFX 成品名称精确一致；gamelab 原始播放预览',
                'frames':frames,'distinct_sampled_frames':len(hashes),'problems':problems,
                'description':detail.get('asset',{}).get('description',''),
                'download_url':'https://gamelab.tap4fun.com'+next(f['url'] for f in detail['files'] if f['path']==detail['main'])}
            print(json.dumps({'name':r['name'],'frames':frames,'distinct':len(hashes),'problems':problems},ensure_ascii=False),flush=True)
    (CACHE/'effects_resolved.json').write_text(json.dumps(resolved,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
