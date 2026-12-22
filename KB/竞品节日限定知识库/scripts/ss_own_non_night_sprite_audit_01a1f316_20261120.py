"""Read exact remaining source roots without NightElement before attempting any script host port."""
import json,sys,warnings
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=set(read(A/'分工对齐_0952.json')['own_front157_plus_retained37_excluding_approved_ids']);summary=read(B/'其余219_原根结构总账.json')['records'];results=[]
for row in summary:
 if row['id'] not in scope or 'NightElement' in row['script_classes'] or row['native_only_dynamic_candidate']:continue
 src=read(Path(row['evidence']));env=UnityPy.load(src['source_file']);sprites=[]
 for o in env.objects:
  if o.type.name=='SpriteRenderer':
   t=o.read_typetree();sprites.append({'path_id':str(o.path_id),'enabled':t['m_Enabled'],'sprite':t['m_Sprite'],'color':t['m_Color']})
 results.append({'id':row['id'],'classes':row['script_classes'],'source_file':src['source_file'],'source_sha256':src['source_sha256'],'sprites':sprites,'source_scripts':src['scripts'],'dynamic':any(src['component_counts'].get(k) for k in ['ParticleSystem','Animator','Animation'])})
p=B/'本窗非Night余6原源.json';p.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{'id':r['id'],'classes':r['classes'],'sprites':len(r['sprites']),'empty_sprite_refs':sum(not s['sprite']['m_PathID'] for s in r['sprites']),'dynamic':r['dynamic']} for r in results],ensure_ascii=False))
