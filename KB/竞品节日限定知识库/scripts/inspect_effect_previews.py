"""Inspect effect identities and published preview formats before rendering actual assets."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
data=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
for r in data['records']:
    if r['kind']=='主城特效' or '苍鸾降世' in r['name'] or '蒼鸞' in r['name'] or 'vip18_model' in str(r['resource_keys']):
        print(json.dumps({'key':r['key'],'game':r['game'],'name':r['name'],'kind':r['kind'],
                          'models':r['resource_keys'],'icons':r.get('image_keys'),
                          'assets':[{k:a.get(k) for k in ['name','main_url','preview','thumb','tags']} for a in r.get('model_assets',[])],
                          'current_picture':r.get('preview_image',{}).get('label') if r.get('preview_image') else None},ensure_ascii=False))
