"""Resolve exact original UI media in parallel; do not substitute blank or generic giftbox art."""
import csv,hashlib,json,re,threading
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from PIL import Image
from collect_eight_game_assets import CACHE,ROOT,get

def canonical(v):
    v=str(v).replace('\\','/').rsplit('/',1)[-1].rsplit('.',1)[0].lower()
    return re.sub(r'(?:_[a-f0-9]{16}|__-?\d+)$','',v)

def main():
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    target=CACHE/'skin_images_resolved.json';resolved=json.loads(target.read_text(encoding='utf-8'))
    plans={};catalogs={};image_use=Counter((r.get('project'),canonical(k)) for r in data['records'] for k in r.get('image_keys',[]))
    for game in {r['project'] for r in data['records'] if r.get('project')}:
        file=CACHE/game/'ui_catalog/index.json';index=json.loads(file.read_text(encoding='utf-8'))
        lookup=defaultdict(list)
        for a in index['items']:lookup[canonical(a['name'])].append(a)
        catalogs[game]=lookup
    # Reuse exact Sprite/Texture mappings already collected from the raw image indexes.
    raw=json.loads((CACHE/'image_plan.json').read_text(encoding='utf-8'))
    for r in data['records']:
        if not r.get('project') or r.get('preview_image') or r['kind']=='主城特效':continue
        game=r['project'];chosen=None
        for key in r.get('image_keys',[]):
            values=catalogs[game].get(canonical(key),[])
            if not values:continue
            if r.get('special_type')=='定制外显' and image_use[(game,canonical(key))]>2:continue
            chosen=max(values,key=lambda a:a.get('bytes',0));break
        if chosen:plans[r['key']]={'game':game,'asset':chosen,'kind':r['kind'],'custom':r.get('special_type')=='定制外显'}
        elif r['key'] in raw and 'relative_file' in raw[r['key']]:plans[r['key']]={**raw[r['key']],'kind':r['kind']}
    # New entity rows can use the same raw indexes, without assuming file URLs.
    needed=defaultdict(dict)
    for r in data['records']:
        if not r.get('project') or r.get('preview_image') or r['key'] in plans or r['kind']=='主城特效' or r.get('special_type')=='定制外显':continue
        for key in r.get('image_keys',[]):needed[r['project']].setdefault(canonical(key),[]).append(r)
    for game,lookup in needed.items():
        atlas= CACHE/game/'art_index/ngui_atlas.json'
        if atlas.is_file():
            for a in json.loads(atlas.read_text(encoding='utf-8')):
                for image in a.get('out',[]):
                    for r in lookup.get(canonical(image['name']),[]):
                        plans.setdefault(r['key'],{'game':game,'relative_file':'assets/'+image['file'],'source_name':image['name'],'kind':r['kind']})
        images=CACHE/game/'art_index/images.json'
        if images.is_file():
            for image in json.loads(images.read_text(encoding='utf-8')):
                for r in lookup.get(canonical(image['name']),[]):
                    if image.get('file'):plans.setdefault(r['key'],{'game':game,'relative_file':'assets/'+image['file'],'source_name':image['name'],'kind':r['kind']})
        for file in (CACHE/game/'art_index').glob('*.csv'):
            with file.open(encoding='utf-8-sig',newline='') as f:
                for a in csv.DictReader(f):
                    key=canonical(a.get('name',''))
                    if key not in lookup or a.get('type') not in ['Sprite','Texture2D']:continue
                    if Path(a.get('file','')).suffix.lower() not in ['.png','.webp','.jpg','.jpeg']:continue
                    for r in lookup[key]:plans.setdefault(r['key'],{'game':game,'relative_file':a['file'],'source_name':a['name'],'kind':r['kind']})
    print(json.dumps({'new_candidates':len(plans),'by_game':Counter(p['game'] for p in plans.values())},ensure_ascii=False),flush=True)
    (CACHE/'appearance_image_candidates.json').write_text(json.dumps(plans,ensure_ascii=False),encoding='utf-8')
    jobs=defaultdict(list)
    for key,p in plans.items():jobs[(p['game'],p.get('asset',{}).get('id') or p.get('relative_file'))].append((key,p))
    directory_cache={};directory_lock=threading.Lock()
    def fetch(batch):
        key,p=batch[0];game=p['game'];asset=p.get('asset')
        if asset:
            digest=hashlib.sha256(asset['id'].encode()).hexdigest()[:20]
            detail=get(game,'files','appearance_files/'+digest+'.json',asset_type='ui',asset_id=asset['id'])
            main=detail.get('main','');file=next((f for f in detail['files'] if f['path']==main),None)
            if not file:return [],'no main image'
            url=file['url'];source=asset['name']
        else:
            path=Path(p['relative_file']);parent=path.parent.as_posix();digest=hashlib.sha256(parent.encode()).hexdigest()[:20]
            with directory_lock:
                if (game,parent) not in directory_cache:directory_cache[(game,parent)]=get(game,'entries','appearance_dirs/'+digest+'.json',path=parent)
                listing=directory_cache[(game,parent)]
            file=next((f for f in listing['items'] if f['name']==path.name and not f['dir']),None)
            if not file:return [],'source image absent in observed directory'
            url=file['url'];source=p['source_name']
        ext=Path(url.split('?')[0]).suffix.lower()
        if ext not in ['.png','.jpg','.jpeg','.webp','.gif']:return [],'not image'
        digest=hashlib.sha256(url.encode()).hexdigest()[:20]
        path=get(game,'download','appearance_pictures/'+digest+ext,parse=False,url=url)
        with Image.open(path) as im:
            size=im.size;frames=getattr(im,'n_frames',1)
            if min(size)<12:return [],'too small to show appearance'
            im.verify()
        full=url if url.startswith('http') else 'https://gamelab.tap4fun.com'+url
        picture={'path':str(path),'label':'原始外显图片','source_url':full,'width':size[0],'height':size[1],
                 'binding':'配置图像键与原始UI/Sprite名称对应；非同类图片替代','source_name':source,'frames':frames}
        # Unique custom candidates still need visual review before they enter the gallery.
        if p.get('custom'):picture['review_required']=True
        return [(key,picture) for key,p in batch],None
    errors=[];done=0;new=0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures={pool.submit(fetch,batch):batch for batch in jobs.values()}
        for future in as_completed(futures):
            batch=futures[future]
            try:
                updates,error=future.result()
                if error:errors.append({'keys':[key for key,p in batch],'reason':error})
                for key,picture in updates:
                    resolved[key]=picture;new+=1
            except Exception as exc:errors.append({'keys':[key for key,p in batch],'error':str(exc)[:300]})
            done+=1
            if done%40==0:
                target.write_text(json.dumps(resolved,ensure_ascii=False,indent=2),encoding='utf-8')
                print(json.dumps({'downloads':done,'total_downloads':len(jobs),'new_images':new,'errors':len(errors)}),flush=True)
    target.write_text(json.dumps(resolved,ensure_ascii=False,indent=2),encoding='utf-8')
    (CACHE/'appearance_image_errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'new_images':new,'downloaded':done,'errors':len(errors)},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
