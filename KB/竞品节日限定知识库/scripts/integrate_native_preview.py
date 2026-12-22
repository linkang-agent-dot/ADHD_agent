"""Register the first reviewed Android original-bundle cycle without losing provenance."""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
parser=argparse.ArgumentParser();parser.add_argument('--skin',choices=['1002','1005','1013','1017'],default='1002');parser.add_argument('--run',type=Path)
args=parser.parse_args()
RUN=args.run or Path(r'D:\gamelab_cache\la_device_presentation_20261117\viewer_results\20261117-144940-633701\out\20261117-144940-633701\runs\20261118-025143-529')
if args.skin!='1002':assert args.run,'Provide the actual native run for this skin'
specs={'1002':('黑鸦堡垒','08shuishanghuati','动物 / 萌趣'),'1005':('诡奇小屋','16guiyixiaowu','万圣 / 暗黑'),
       '1013':('幻想之城','17huanxiangzhicheng','神话 / 奇幻'),'1017':('惊魂号','18haidaochuan','海洋 / 海盗')}
name,dependency,theme=specs[args.skin]
request=next((ROOT/'美术资产/Android原资源播放器/v3').glob(args.skin+'_*_cycle.json'))
config=json.loads(request.read_text(encoding='utf-8'));root=config['expectedRoot']
job=next(p.name for p in RUN.parents if re.fullmatch(r'\d{8}-\d{6}-[a-f0-9]{6}',p.name))
probe=json.loads((RUN.parent.parent/'final-probe.json').read_text(encoding='utf-8'))
assert not probe['errors'] and str(probe['root_path_id'])==root['rootPathId']
proof=json.loads((RUN/'derived/gif-proof.json').read_text(encoding='utf-8'))
manifest=json.loads((CACHE/'last_asylum/city_presentation/restore_pack/manifest.json').read_text(encoding='utf-8'))
bundle=root['bundle'].split('/')[-1]
source=next(f['source_url'] for f in manifest['files'] if f['bundle'].endswith(bundle))
keys=[(bundle,'原始世界预制体'),('assets_artresources_rpg_castle_'+dependency+'.assetbundles','原始模型与动画依赖'),('assets_artresources_rpg_castle_'+dependency+'_refres.assetbundles','原始特效与材质依赖')]
links=[{'label':label,'url':next(f['source_url'] for f in manifest['files'] if f['bundle'].endswith(key))} for key,label in keys]
description=f'原模型、动作与{root["particles"]}组配套粒子组合，完整周期{proof["native_duration_seconds"]:.2f}秒 / {proof["frames"]}帧。世界镜头距离{probe["camera_distance"]:g}、俯角{probe["camera_angle"]:g}°。未加载地形、世界UI和后处理；属于原资源动态还原，尚非游戏最终整屏展示。'
overlay={'preview_image':{'path':proof['gif'],'label':'原资源动态还原 · 世界视角 GIF','source_url':source,'width':proof['width'],'height':proof['height'],'frames':proof['frames'],'description':description,
    'binding':f'MapSkinInfo{args.skin} → {root["assetKey"]}_world；普通world根{root["rootPathId"]}；原Timeline{root["timelineName"]}；Android GLES3/Gamma；AWM{job}'},
    'source_level':'原资源动态还原 GIF','native_resource_links':links,'asset_status':description,
    'native_resource_key':Path(root['assetPath']).stem,
    'native_bundle_files':[{k:f[k] for k in ['bundle','bytes','sha256','source_url']} for f in manifest['files']],
    'themes':[theme],'theme_basis':'按名称及已核原预制体题材归类；不据此推断实际节日投放。',
    'native_presentation':{'capture_job':job,'complete_original_cycle':True,'game_presentation_accepted':False,'evidence':str(RUN.parent.parent/'final-probe.json')}}
path=CACHE/'native_appearance_overlays.json'
overlays=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
overlays['last_asylum-skin-'+args.skin]=overlay
path.write_text(json.dumps(overlays,ensure_ascii=False,indent=2),encoding='utf-8')
template=ROOT/'scripts/appearance_gallery.html.template'
text=template.read_text(encoding='utf-8')
needle='${r.image?.problems?.length?'
replacement='${r.image?.description?`<p class="warning">${esc(r.image.description)}</p>`:\'\'}${r.image?.problems?.length?'
if replacement not in text:
    assert text.count(needle)==1
    text=text.replace(needle,replacement)
needle='<button id="copy-resource">复制资源名</button>'
replacement='${r.native_bundle_files?.length?`<a id="download-native-manifest" download="${esc(r.name)}_原资源清单.json">下载完整播放依赖清单（${r.native_bundle_files.length}包）</a>`:\'\'}'+needle
if replacement not in text:
    assert text.count(needle)==1;text=text.replace(needle,replacement)
needle="$('zoom')?.addEventListener"
replacement="if($('download-native-manifest'))$('download-native-manifest').href=URL.createObjectURL(new Blob([JSON.stringify({name:r.name,game:r.game,source:r.image.binding,files:r.native_bundle_files},null,2)],{type:'application/json'}));\n"+needle
if replacement not in text:
    assert text.count(needle)==1;text=text.replace(needle,replacement)
template.write_text(text,encoding='utf-8')
print(json.dumps({'overlay':str(path),'record':'last_asylum-skin-'+args.skin,'gif':proof['gif']},ensure_ascii=False))
