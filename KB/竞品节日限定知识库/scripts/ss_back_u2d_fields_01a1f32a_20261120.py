"""Read actual serialized U2D/sorting fields for the ten retained roots; no runtime substitute."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();ids={'29200810','29200811','29200977','29200978','29200979','29201062','29201126','29201127','29201134','29201160'};records=[]
for row in read(D/'后半原prefab动态审计.json')['records']:
 if row['id'] not in ids:continue
 env=UnityPy.load(row['source_path']);objects=list(env.objects)
 for script in row['original_attached_scripts']:
  if script['class'] not in {'U2DSpriteMesh','U2DTextMesh','RendererSortingLayerModifier','RendererSortingOrderModifier'}:continue
  found=[o for o in objects if o.path_id==int(script['path_id'])];assert len(found)==1;obj=found[0];t=obj.read_typetree();go=obj.assets_file.objects[t['m_GameObject']['m_PathID']].read_typetree();components=[]
  for c in go['m_Component']:
   ref=c.get('component',c);target=obj.assets_file.objects.get(ref['m_PathID']) if ref['m_FileID']==0 else None
   if target and target.type.name in {'MeshFilter','MeshRenderer'}:components.append({'type':target.type.name,'path_id':str(target.path_id),'tree':target.read_typetree()})
  records.append({'id':row['id'],'script':script,'source':row['source_path'],'source_sha256':sha(Path(row['source_path'])),'game_object_name':go['m_Name'],'game_object_activeSelf':go['m_IsActive'],'tree':t,'same_object_original_mesh_components':components})
out=E/'U2D10/原U2D字段与网格.json';out.parent.mkdir(exist_ok=True);assert not out.exists();out.write_text(json.dumps({'records':records,'source_modified':False,'runtime_restored':False,'new_qualification_count':0},ensure_ascii=False,indent=2),encoding='utf-8')
for r in records:
 if r['script']['class'].startswith('U2D'):print(json.dumps({'id':r['id'],'class':r['script']['class'],'go':r['game_object_name'],'active':r['game_object_activeSelf'],'fields':{k:v for k,v in r['tree'].items() if k in ['m_Enabled','m_Sprite','m_Text','m_Font','m_FillType','m_FillAmount','m_FillRate','m_Degenerate','m_Width','m_Height','m_Color','m_Material','m_Pivot','m_Depth','m_Alpha']}},ensure_ascii=False))
