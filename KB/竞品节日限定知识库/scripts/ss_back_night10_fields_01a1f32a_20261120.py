"""Audit exact retained Night Visibility fields before any host reuse."""
import json,sys,collections,hashlib
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));ids={'29200835','29200688','29200086','29200025','29200182','29200178','29200087','29200026','29200044','29200045'};records=[]
for r in read(D/'后半原prefab动态审计.json')['records']:
 if r['id'] not in ids:continue
 env=UnityPy.load(r['source_path']);objs={o.path_id:o for o in env.objects};components=[]
 for m in r['original_attached_scripts']:
  tree=objs[int(m['path_id'])].read_typetree();checks={}
  if m['class']=='NightElement':
   checks={'type0':tree.get('type')==0,'null_inAnim':not tree.get('inAnim',{}).get('m_PathID'),'null_inSprite':not tree.get('inSprite',{}).get('m_PathID'),'null_inLight':not tree.get('inLight',{}).get('m_PathID'),'no_ambient_bloom':not tree.get('inAmbientIntensity') and not tree.get('inBloom')}
  components.append({'script':m,'original_tree':tree,'visibility_subset_static_checks':checks,'subset_fields_pass':all(checks.values()) if checks else None})
 records.append({'id':r['id'],'name':r['name'],'source':r['source_path'],'source_sha256':r['source_sha256'],'components':components,'Night_static_subset_fields_pass':all(c['subset_fields_pass'] for c in components if c['script']['class']=='NightElement'),'source_assets_changed':False})
out=E/'Night保留10';out.mkdir(exist_ok=True);p=out/'原Night与排序字段审计.json';assert not p.exists();p.write_text(json.dumps({'records':records,'qualified_count':0,'runtime_asset_requests_still_fail_closed':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(p),'records':[{'id':r['id'],'components':len(r['components']),'Night_static_subset_fields_pass':r['Night_static_subset_fields_pass'],'classes':dict(collections.Counter(c['script']['class'] for c in r['components']))} for r in records]},ensure_ascii=False))
