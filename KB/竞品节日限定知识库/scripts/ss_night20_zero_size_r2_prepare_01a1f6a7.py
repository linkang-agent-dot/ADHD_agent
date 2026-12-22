"""Exact-source null billboard validation by actual per-particle zero dimensions; never change resources."""
import hashlib,json,shutil,sys
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');P=E/'UnityProjectVisibilityR1';Q=E/'UnityProjectVisibilityR2';assert not Q.exists();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=7*2**30
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();raw=read(E/'来源证据/29200687_原空主材质对象.json');assert len(raw['records'])==2
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
env=UnityPy.load(raw['source']);objects={o.path_id:o for o in env.objects};trs={o.path_id:o.read_typetree() for o in env.objects if o.type.name=='Transform'};bygo={t['m_GameObject']['m_PathID']:t for t in trs.values()};slots=[]
for r in raw['records']:
 t=r['renderer'];ps=r['particle_system'];assert not t['m_Materials'][0]['m_PathID'] and t['m_Materials'][1]['m_PathID'] and t['m_RenderMode']==0 and ps['InitialModule']['size3D'] is False and ps['InitialModule']['startSize']['minMaxState']==0 and ps['InitialModule']['startSize']['scalar']==0 and ps['TrailModule']['enabled']
 gid=r['game_object']['m_Component'][0]['component']['m_PathID'];go=r['game_object'];path=[];goid=t['m_GameObject']['m_PathID']
 while True:
  go=objects[goid].read_typetree();tr=bygo[goid];path.append(go['m_Name']);parent=tr['m_Father']
  if not parent['m_PathID']:break
  assert not parent['m_FileID'];goid=trs[parent['m_PathID']]['m_GameObject']['m_PathID']
 path=list(reversed(path));path[0]+='(Clone)';slots.append('/'.join(path)+'|0')
for name in ['Assets','Packages','ProjectSettings']:shutil.copytree(P/name,Q/name)
for name in ['caches','wrapper']:
 if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
p=Q/'Assets/Preview/SsNativePlayer.cs';code=p.read_text(encoding='utf-8')
def change(old,new):
 global code
 assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
change(' [Serializable] public class Request {',' [Serializable] public class ZeroSizeSlotEvidence {public string path;public int slot,checks,totalLiveParticlesChecked;public float maxCurrentSize;}\n [Serializable] public class Request {public string[] originalZeroSizeBillboardSlots;')
change('public List<string> loadErrors=new List<string>();','public List<ZeroSizeSlotEvidence> originalZeroSizeSlotChecks=new List<ZeroSizeSlotEvidence>();public List<string> loadErrors=new List<string>();')
change('foreach(var m in r.sharedMaterials){if(m==null||m.shader==null','var sourceMats=r.sharedMaterials;for(int slot=0;slot<sourceMats.Length;slot++){var m=sourceMats[slot];if(m==null&&OriginalZeroSizeSlot(r,slot))continue;if(m==null||m.shader==null')
anchor='  void CheckEdges(){'
method='''  bool OriginalZeroSizeSlot(Renderer renderer,int slot){
   var psr=renderer as ParticleSystemRenderer;string path=PathOf(renderer.transform);
   if(psr==null||slot!=0||cfg.originalZeroSizeBillboardSlots==null||!cfg.originalZeroSizeBillboardSlots.Contains(path+"|"+slot))return false;
   var ps=psr.GetComponent<ParticleSystem>();var main=ps.main;
   if(psr.renderMode!=ParticleSystemRenderMode.Billboard||main.startSize3D||main.startSize.mode!=ParticleSystemCurveMode.Constant||main.startSize.constant!=0f||!ps.trails.enabled)throw new Exception("Original zero-size/trail source contract drift: "+path);
   var particles=new ParticleSystem.Particle[main.maxParticles];int count=ps.GetParticles(particles);float max=0;
   for(int i=0;i<count;i++){float size=particles[i].GetCurrentSize3D(ps).magnitude;max=Mathf.Max(max,size);if(size!=0f)throw new Exception("Live null-material source billboard has nonzero size: "+path);}
   var seen=ev.originalZeroSizeSlotChecks.FirstOrDefault(e=>e.path==path&&e.slot==slot);if(seen==null){seen=new ZeroSizeSlotEvidence{path=path,slot=slot};ev.originalZeroSizeSlotChecks.Add(seen);}seen.checks++;seen.totalLiveParticlesChecked+=count;seen.maxCurrentSize=Mathf.Max(seen.maxCurrentSize,max);return true;
  }
'''
change(anchor,method+anchor);p.write_text(code,encoding='utf-8')
p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;s=s.replace(str(P),str(Q)).replace('com.tap4fun.ssvisibility01a1f6a7','com.tap4fun.ssvisibilityr201a1f6a7');p.write_text(s,encoding='utf-8')
launcher=(E/'build_ss_visibility_r1.ps1').read_text(encoding='utf-8-sig');assert str(P) in launcher;(E/'build_ss_visibility_r2.ps1').write_text(launcher.replace(str(P),str(Q)),encoding='utf-8-sig')
proof=read(P/'outputs/semantic-source.json');proof.update(at=datetime.now().astimezone().isoformat(),project=str(Q),parent_project=str(P),extra_scope='Exact source-null slot0 Billboard, startSize constant0 and no3D; native GetParticles/GetCurrentSize3D checks every live particle on every accepted frame, must be exactly0. Source nonnull trail material still checked; source assets/PS/materials/Shader unchanged.',zero_size_source=str(E/'来源证据/29200687_原空主材质对象.json'),zero_size_source_sha256=sha(E/'来源证据/29200687_原空主材质对象.json'),originalZeroSizeBillboardSlots=slots,source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')})
(Q/'outputs/semantic-source.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'visibility_R2_zero_geometry_checks','project':str(Q),'asset_free':True,'package':'com.tap4fun.ssvisibilityr201a1f6a7'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'slots':slots,'source_unchanged':True},ensure_ascii=False))
