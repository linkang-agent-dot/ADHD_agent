"""Distinguish absent optional Night sprites from actual original main-body Sprite references."""
import json,sys,warnings
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=set(read(A/'分工对齐_0952.json')['own_front157_plus_retained37_excluding_approved_ids']);rows=read(B/'其余219_原根结构总账.json')['records'];results=[]
for item in rows:
 if item['id'] not in scope or 'NightElement' not in item['script_classes'] or not set(item['script_classes'])<=set(['NightElement','RendererSortingLayerModifier']):continue
 row=read(Path(item['evidence']));env=UnityPy.load(row['source_file']);total=nonzero=0
 for o in env.objects:
  if o.type.name=='SpriteRenderer':
   total+=1;nonzero+=bool(o.read_typetree()['m_Sprite']['m_PathID'])
 source_nights=[r['source_fields'] for r in row['scripts'] if r['class']=='NightElement'];result={'id':item['id'],'classes':item['script_classes'],'original_total_SpriteRenderer':total,'original_nonzero_sprite_PPtrs':nonzero,'original_empty_sprite_PPtrs':total-nonzero,'NightElement_count':len(source_nights),'Night_inAnim_nonzero':sum(bool(s['inAnim']['m_PathID']) for s in source_nights),'Night_inSprite_nonzero':sum(bool(s['inSprite']['m_PathID']) for s in source_nights),'Night_inLight_nonzero':sum(bool(s['inLight']['m_PathID']) for s in source_nights),'Night_ambient_or_bloom':sum(bool(s['inAmbientIntensity'] or s['inBloom']) for s in source_nights),'source_file':row['source_file'],'source_sha256':row['source_sha256']};results.append(result);print(json.dumps(result,ensure_ascii=False),flush=True)
 if len(results)>=10:break
(B/'本窗Night主体Sprite抽查10.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
