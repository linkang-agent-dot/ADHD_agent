"""Record bounded source-index findings without turning missing matches into global absence."""
import json
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
containers_path=Path(r'D:\gamelab_cache\ui_review_20261117\pns_containers.json')
containers=json.loads(containers_path.read_text(encoding='utf-8'))
images_path=CACHE/'puzzles_and_survival/art_index/images.json'
images=json.loads(images_path.read_text(encoding='utf-8'))
skins=[]
for r in records:
    if r.get('project')!='puzzles_and_survival' or r['kind']!='行军外观':continue
    keys=[v for v in r.get('resource_keys',{}).values() if v]
    exact_container=[k for k in containers if Path(k).stem in keys]
    exact_images=[x['name'] for x in images if x.get('name') in keys]
    skins.append({'key':r['key'],'name':r['name'],'version':r['version'],'resource_keys':r['resource_keys'],'exact_container_stems':exact_container,'exact_image_names':exact_images,'scope':'只查当前已保存containers与images精确键名；不据零命中断言热更包或全游戏无资源。'})
lw=json.loads((CACHE/'last_war/vfx/catalog_p1.json').read_text(encoding='utf-8'))
default=[x for x in images if x.get('container','').endswith('/worldmap/sprites/army.png') and x.get('type')=='Sprite']
out=ROOT/'美术资产/无Unity还原_取源与缺口_20261119.json'
result={'at':datetime.now().astimezone().isoformat(),'new_resource_gifs':0,'wos':{'source':str(CACHE/'wos/vfx/catalog_20261119_1030_p1.json'),'finding':'本次VFX目录HTTP200，assembled=false、total=0；仅该端点当前未物化，不代表其它资源不存在。'},'last_war':{'cached_vfx_total':lw['total'],'exact_config_matches':0,'animation_catalog_total':90,'scope':'缓存VFX全部页精确名称匹配本图库resource_keys；补读动画90条目录，未定位本次外观原播放GIF，不以英雄动画替代城装。'},'puzzles_and_survival':{'containers_source':str(containers_path),'image_index_source':str(images_path),'default_army_sprites':len(default),'default_walk_sprites':sum('_walk_' in x['name'] for x in default),'sample_default_walks':[x['name'] for x in default if '_walk_' in x['name']][:8],'two_d_catalog_count':107,'animation_catalog_count':9,'march_skins':skins,'gap':'已找到默认部队walk序列帧，具体皮肤源绑定与原时序/宿主组合仍待核；未用默认部队冒充其它皮肤，未自行给帧率做GIF。'},'la':{'dynamic_audit':str(ROOT/'美术资产/LA_主城动态组件证据_20261119.json'),'roots':12,'positive_dynamic_roots':11,'unknown_roots':1,'gap':'现成v5仅允许原四根；其它需重编，当前禁止Unity。静图/原客户端MP4均不替代资源完整周期。'},'boundaries':'无Unity启动、无项目仓、无新APK/大包、未删缓存；仅小目录响应及LA单包<4MB原prefab取证。'}
sequence=ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json'
if sequence.is_file():
    proof=json.loads(sequence.read_text(encoding='utf-8'))
    verified=proof.get('status')=='published_online_verified'
    result['new_resource_gifs']=int(verified)
    result['puzzles_and_survival']['default_sequence']={'status':proof['status'],'frames':proof['frames'],'cycle_seconds':proof['cycle_seconds'],'evidence':str(sequence),'web_verification':proof.get('web_verification')}
    result['puzzles_and_survival']['gap']='初始行军一种默认双步兵编队已按原8帧/0.1秒、原轴心/间距/阴影完成资源序列还原；其它65款行军皮肤及拖尾仍缺对应原帧和组合，不跨皮肤套用默认部队。原客户端实拍仍缺。'
    result['puzzles_and_survival']['city_sequence_audit']=str(ROOT/'美术资产/P&S_主城序列帧候选核查_20261119.json')
    result['boundaries']+='本轮P&S另取22KB原Prefab及两个各约1.85MB原图集包，逐包4MiB硬上限；未启动Unity。'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'pns_default_sprites':len(default),'pns_march_skin_count':len(skins),'pns_walks':result['puzzles_and_survival']['default_walk_sprites']},ensure_ascii=False))
