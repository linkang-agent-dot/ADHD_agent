"""Read the precise music FX mesh/null material source that the native guard rejected."""
import hashlib,json,sys,warnings
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
audit=next(x for x in read(A/'LW原根审计.json')['records'] if x['id']=='40005');src=next(x for x in read(A/'roots_source_receipts.json') if x['accepted']);p=Path(src['path']);env=UnityPy.load(p.read_bytes());objects=next(o for o in env.objects if o.type.name=='AssetBundle').assets_file.objects
gos={i:o.read_typetree() for i,o in objects.items() if o.type.name=='GameObject'};trs={i:o.read_typetree() for i,o in objects.items() if o.type.name=='Transform'}
root=next(i for i,t in trs.items() if str(t['m_GameObject']['m_PathID'])==audit['root_path_id']);todo=[(root,[])];rows=[]
while todo:
    tid,path=todo.pop();t=trs[tid];go=gos[t['m_GameObject']['m_PathID']];types=[]
    for ptr in go['m_Component']:
        o=objects[ptr.get('component',ptr)['m_PathID']]
        if o.type.name in ['MeshRenderer','MeshFilter','ParticleSystemRenderer']:
            v=o.read_typetree();entry=dict(type=o.type.name,path_id=str(o.path_id),fields=v)
            if o.type.name=='MeshFilter' and v['m_Mesh']['m_PathID'] and not v['m_Mesh']['m_FileID']:
                mesh=objects[v['m_Mesh']['m_PathID']].read_typetree();entry['mesh_summary']={k:mesh.get(k) for k in ['m_Name','m_SubMeshes','m_VertexData']};entry['mesh_summary']['m_VertexData']={'m_VertexCount':mesh.get('m_VertexData',{}).get('m_VertexCount')}
            types.append(entry)
    if types:
        ps=[objects[x.get('component',x)['m_PathID']].read_typetree() for x in go['m_Component'] if objects[x.get('component',x)['m_PathID']].type.name=='ParticleSystem']
        rows.append(dict(path=path,name=go['m_Name'],active=go['m_IsActive'],render_components=types,component_types=[objects[x.get('component',x)['m_PathID']].type.name for x in go['m_Component']],particle_fields=[{k:t.get(k) for k in ['TrailModule','TrailsModule','InitialModule','EmissionModule','lengthInSec']} for t in ps]))
    todo.extend((c['m_PathID'],path+[i]) for i,c in enumerate(t['m_Children']))
proof=dict(id='40005',source=str(p),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),renderers=rows)
(A/'40005_原材质与Mesh审计.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([r for r in rows if r['name']=='Eff_zhucheng_yinyuejie_dsj'],ensure_ascii=False))
