"""Stage exact source/native diagnostic requests only. No device, APK install, or media claims."""
import json,hashlib,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(O/'十根与依赖下载计划_原生组件10.json');closure=read(O/'原CAB依赖闭合.json');profile={r['id']:r for r in read(O/'十根原生渲染输入预检.json')['records']};logical={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};roots={r['id']:r for r in plan['selected_roots']};records=[]
assert closure['unresolved_count']==0
folder=E/'待运行诊断输入';folder.mkdir(exist_ok=True)
for r in closure['records']:
 sid=r['id'];p=profile[sid];bundles=[]
 for bid in r['logical_bundle_ids']:
  src=logical[bid];bundles.append({'name':src['catalog']['name'],'file':str(bid)+'.unity3d','sha256':src['sha256']})
 cfg={'skinId':sid,'runId':'ss-'+sid+'-diagnostic-v2','rootBundle':roots[sid]['bundle']['name'],'rootPath':r['resource_key'],'bundles':bundles,'fps':12,'width':768,'height':768,'expectedParticles':len(p['systems']),'expectedAnimators':len(p['animators']),'expectedSprites':p['component_counts'].get('SpriteRenderer',0),'seconds':15,'padding':1.25,'capture':False}
 dest=folder/(sid+'.json');dest.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
 records.append({'id':sid,'diagnostic_request':str(dest),'request_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'bundle_count':len(bundles),'root_source_profile':str(O/'十根原生渲染输入预检.json'),'capture':False,'GIF_count':0,'ready':False})
source_map=[{'file':str(bid)+'.unity3d','path':r['path'],'sha256':r['sha256']} for bid,r in logical.items()]
(folder/'源文件定位.json').write_text(json.dumps({'records':source_map,'note':'Sources stay in their verified E locations. No extra copies, archive transfer, device lease or installation performed.'},ensure_ascii=False,indent=2),encoding='utf-8')
(folder/'manifest.json').write_text(json.dumps({'selected_ids':plan['selected_ids'],'records':records,'source_complete':True,'request_mode':'diagnostic only, not full capture; inspect source Animator clocks/materials/native frame before deciding the original capture interval','camera':'neutral front orthographic preview, not original SS world camera','game_APK_downloaded':False,'APK_installed':False,'qualified_count':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'diagnostic_requests':len(records),'path':str(folder),'source_file_map_count':len(source_map),'APK_installed':False,'qualified_count':0},ensure_ascii=False))
