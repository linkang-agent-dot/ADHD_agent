"""Match registry image keys to exported image files and exact model previews."""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
from PIL import Image
from collect_eight_game_assets import CACHE,ROOT,get


def canonical(x):return str(x).replace('\\','/').rsplit('/',1)[-1].rsplit('.',1)[0].lower()


def plan():
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    by_game=defaultdict(list)
    for r in data['records']:
        if r.get('project'):by_game[r['project']].append(r)
    plans={};summary=[]
    for game,records in by_game.items():
        needed={canonical(k) for r in records for k in r['image_keys']}
        available=defaultdict(list)
        directory=CACHE/game/'art_index'
        for file in directory.glob('*.csv'):
            with file.open(encoding='utf-8-sig',newline='') as f:
                for row in csv.DictReader(f):
                    if canonical(row.get('name','')) not in needed or row.get('type') not in ['Sprite','Texture2D']:continue
                    path=row.get('file','')
                    if Path(path).suffix.lower() not in ['.png','.jpg','.jpeg','.webp']:continue
                    available[canonical(row['name'])].append({'relative_file':path,'label':'原资源预览图','source_name':row['name'],'source_index':str(file)})
        atlas=directory/'ngui_atlas.json'
        if atlas.is_file():
            for a in json.loads(atlas.read_text(encoding='utf-8')):
                for row in a.get('out',[]):
                    if canonical(row['name']) in needed:
                        available[canonical(row['name'])].append({'relative_file':'assets/'+row['file'],'label':'原图集图片','source_name':row['name'],'source_index':str(atlas)})
        images=directory/'images.json'
        if images.is_file():
            for row in json.loads(images.read_text(encoding='utf-8')):
                if canonical(row['name']) in needed and row.get('file'):
                    available[canonical(row['name'])].append({'relative_file':'assets/'+row['file'],'label':'原资源预览图','source_name':row['name'],'source_index':str(images)})
        for r in records:
            match=next((available[canonical(k)][0] for k in r['image_keys'] if available.get(canonical(k))),None)
            if match:
                plans[r['key']]={'game':game,**match}
            elif r.get('preview_image'):
                plans[r['key']]={'game':game,'existing':r['preview_image']}
            elif r['model_assets']:
                asset=r['model_assets'][0]
                # Model preview is often GLB; the thumbnail is the raster image.
                url=asset.get('thumb')
                if not url and Path(str(asset.get('preview',''))).suffix.lower() in ['.png','.jpg','.webp','.jpeg']:
                    url=asset['preview']
                if url:plans[r['key']]={'game':game,'url':url,'label':'模型成品预览','source_name':asset['name'],'source_index':str(CACHE/game/'models_all.json')}
        summary.append({'game':game,'records':len(records),'images_located':sum(r['key'] in plans for r in records),
                        'source_png':sum('relative_file' in plans.get(r['key'],{}) for r in records)})
    (CACHE/'image_plan.json').write_text(json.dumps(plans,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'plan':len(plans),'games':summary},ensure_ascii=False))


def fetch():
    plan=json.loads((CACHE/'image_plan.json').read_text(encoding='utf-8'))
    target=CACHE/'skin_images_resolved.json'
    resolved=json.loads(target.read_text(encoding='utf-8')) if target.is_file() else {}
    errors=[];directories={}
    for n,(key,p) in enumerate(plan.items(),1):
        if key in resolved:continue
        if p.get('existing'):
            resolved[key]=p['existing'];continue
        game=p['game']
        try:
            url=p.get('url')
            if not url:
                relative=Path(p['relative_file'])
                parent=relative.parent.as_posix()
                dk=(game,parent)
                if dk not in directories:
                    filename='picture_dirs/'+hashlib.sha256(parent.encode()).hexdigest()[:16]+'.json'
                    directories[dk]=get(game,'entries',filename,path=parent)['items']
                found=next((r for r in directories[dk] if r['name']==relative.name and not r['dir']),None)
                if not found:
                    errors.append({'record':key,'reason':'源索引文件未在实际目录响应列出','file':p['relative_file']});continue
                url=found['url']
            full=url if url.startswith('http') else 'https://gamelab.tap4fun.com'+url
            ext=Path(url.split('?')[0]).suffix.lower()
            filename='pictures/'+hashlib.sha256(url.encode()).hexdigest()[:20]+(ext if ext in ['.png','.jpg','.jpeg','.webp'] else '.png')
            path=get(game,'download',filename,parse=False,url=url)
            with Image.open(path) as im:
                width,height=im.size;im.verify()
            resolved[key]={'path':str(path),'label':p['label'],'source_url':full,'image_url':full,'width':width,'height':height,
                           'binding':'资源key/成品名精确匹配；原包与成品生成版号分别记录','source_index':p['source_index']}
        except Exception as exc:
            errors.append({'record':key,'error':str(exc)[:900]})
            if '401' in str(exc):raise
        if n%50==0:
            target.write_text(json.dumps(resolved,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps({'progress':n,'total':len(plan),'images_resolved':len(resolved),'errors':len(errors)}),flush=True)
    target.write_text(json.dumps(resolved,ensure_ascii=False,indent=2),encoding='utf-8')
    (CACHE/'image_resolution_errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'images_resolved':len(resolved),'errors':len(errors),'by_game':dict(Counter(k.split('-skin-')[0] for k in resolved))}),flush=True)


def ui_fallback():
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    path=CACHE/'image_plan.json';planned=json.loads(path.read_text(encoding='utf-8'))
    additions=0
    for r in data['records']:
        if r.get('project') not in ['lastz','last_asylum'] or r['key'] in planned:continue
        for token in r['image_keys']:
            name=canonical(token)
            if len(name)<4:continue
            file='ui_image_queries/'+hashlib.sha256(name.encode()).hexdigest()[:16]+'.json'
            found=get(r['project'],'assets',file,asset_type='ui',query=name)
            match=next((a for a in found['items'] if canonical(a['name'])==name),None)
            if match and (match.get('main_url') or match.get('thumb')):
                planned[r['key']]={'game':r['project'],'url':match.get('main_url') or match['thumb'],'label':'界面原资源图','source_name':match['name'],'source_index':str(CACHE/r['project']/file)}
                additions+=1;break
    path.write_text(json.dumps(planned,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'ui_pictures_added':additions,'planned':len(planned)}),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['plan','fetch','ui']);args=ap.parse_args()
    {'plan':plan,'fetch':fetch,'ui':ui_fallback}[args.mode]()
