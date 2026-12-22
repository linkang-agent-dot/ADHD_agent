import json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';scope={r['id']:r for r in json.loads((A/'范围与避撞.json').read_text(encoding='utf-8'))['records']}
results=[]
for sid in ['16150','16156']:
 r=scope[sid];env=UnityPy.load(Path(r['source']['path']).read_bytes());objs={o.path_id:o for o in env.objects};gos={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='GameObject'};trs={pid:o.read_typetree() for pid,o in objs.items() if o.type.name=='Transform'};parent={t['m_GameObject']['m_PathID']:t for t in trs.values()}
 def path(gid):
  parts=[]
  while gid:
   parts.append(gos[gid]['m_Name']);t=parent[gid];p=t['m_Father'];gid=trs[p['m_PathID']]['m_GameObject']['m_PathID'] if p['m_PathID'] else None
  return '/'.join(reversed(parts))
 for o in objs.values():
  if o.type.name!='ParticleSystemRenderer':continue
  t=o.read_typetree();gid=t['m_GameObject']['m_PathID'];ps=[]
  for cp in gos[gid]['m_Component']:
   ref=cp.get('component',cp);co=objs[ref['m_PathID']]
   if co.type.name=='ParticleSystem':ps.append(co.read_typetree())
  if not ps or not ps[0].get('TrailModule',{}).get('enabled'):continue
  row={'id':sid,'path':path(gid),'source_renderer_id':str(o.path_id),'renderer_enabled':t['m_Enabled'],'renderer_fields':list(t),'source_materials':t['m_Materials'],'source_render_mode':t.get('m_RenderMode'),'source_trail_module':ps[0].get('TrailModule'),'source_initial_module':ps[0].get('InitialModule'),'source_emission':ps[0].get('EmissionModule')}
  results.append(row)
(A/'原Trail空材质审计.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'id':r['id'],'path':r['path'],'materials':r['source_materials'],'render_mode':r['source_render_mode'],'trail_enabled':r['source_trail_module']['enabled'],'trail_ratio':r['source_trail_module']['ratio']} for r in results],ensure_ascii=False)[:3500])
