"""Prefer a matched real city/march model thumbnail over an unopened-item giftbox icon."""
import hashlib,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from PIL import Image
from collect_eight_game_assets import CACHE,ROOT,get

def stem(v):return str(v).replace('\\','/').rsplit('/',1)[-1].rsplit('.',1)[0].lower()

def main():
    data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    plans=[]
    for r in data['records']:
        if r['kind'] not in ['主城外观','行军外观'] or not r.get('model_assets'):continue
        refs=r.get('resource_keys',{})
        preferred=[stem(refs[k]) for k in ['model_world_advanced','model_advanced','model_world_new','model_new','model_world','ModelWorld','model','Model'] if refs.get(k)]
        assets=sorted(r['model_assets'],key=lambda a:preferred.index(stem(a['name'])) if stem(a['name']) in preferred else 100)
        asset=next((a for a in assets if a.get('thumb') and 'vip18_model' not in a['name']),None)
        if asset:plans.append((r,asset))
    print(json.dumps({'matched_real_model_previews':len(plans)},ensure_ascii=False),flush=True)
    def fetch(plan):
        r,a=plan;url=a['thumb'];digest=hashlib.sha256(url.encode()).hexdigest()[:20]
        path=get(r['project'],'download','actual_skin_previews/'+digest+Path(url).suffix,parse=False,url=url)
        with Image.open(path) as im:size=im.size;im.verify()
        return r['key'],{'path':str(path),'label':'模型成品预览','source_url':'https://gamelab.tap4fun.com'+url,
            'width':size[0],'height':size[1],'binding':'配置明确对应的实际城装/行军模型，优先于未解锁礼盒和道具图标',
            'source_model':a['name'],'binding_role':'actual_model_thumbnail'}
    file=CACHE/'skin_images_resolved.json';resolved=json.loads(file.read_text(encoding='utf-8'))
    with ThreadPoolExecutor(max_workers=8) as pool:
        for future in as_completed([pool.submit(fetch,p) for p in plans]):
            key,picture=future.result();resolved[key]=picture
    file.write_text(json.dumps(resolved,ensure_ascii=False,indent=2),encoding='utf-8')
    for r,a in plans:
        if '圣诞礼颂' in r['name'] or '聖誕禮頌' in r['name']:
            print(json.dumps({'giftbox_regression':r['name'],'key':r['key'],'selected_model':a['name'],'preview':resolved[r['key']]['path']},ensure_ascii=False))
    print('Actual city/march model preview priority applied.')
if __name__=='__main__':main()
