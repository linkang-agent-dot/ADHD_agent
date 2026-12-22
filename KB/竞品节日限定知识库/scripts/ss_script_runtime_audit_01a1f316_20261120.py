"""Inspect original script-bearing roots and distinguish serialized sprite references from runtime names."""
import sys,json,warnings
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));rows=read(B/'其余219_原根结构总账.json')['records'];results=[];combinations=Counter();totals=Counter()
for item in rows:
 if item['native_only_dynamic_candidate']:continue
 source=read(Path(item['evidence']));classes=set(item['script_classes']);combinations['+'.join(sorted(classes))]+=1
 if not source['scripts']:results.append({'id':item['id'],'static_no_dynamic_evidence':True});continue
 env=UnityPy.load(source['source_file']);objs={o.path_id:o for o in env.objects};sprites=[]
 for sc in source['scripts']:
  if sc['class']!='NightElement':continue
  sf=sc['source_fields'];ref=sf.get('SpriteRenderer');record={'name':sf.get('SpriteName'),'renderer_ref':ref,'enabled':sf['m_Enabled'],'type':sf.get('type')}
  if ref and ref['m_PathID'] and not ref['m_FileID']:
   sr=objs[ref['m_PathID']].read_typetree();sp=sr['m_Sprite'];record['original_sprite_ref']=sp;totals['sprite_nonzero' if sp['m_PathID'] else 'sprite_zero']+=1
  else:totals['renderer_absent_or_external']+=1
  sprites.append(record)
 results.append({'id':item['id'],'script_classes':item['script_classes'],'NightElement':sprites,'source_file':source['source_file'],'source_sha256':source['source_sha256']})
out=B/'原脚本运行依赖审计.json';out.write_text(json.dumps({'count':len(results),'script_combinations':dict(combinations),'NightElement_reference_counts':dict(totals),'records':results,'qualified':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'count':len(results),'combinations':dict(combinations),'sprite_refs':dict(totals),'evidence':str(out)},ensure_ascii=False))
