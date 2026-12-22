"""Allow only source-proven, zero-capacity, material-less particle containers; retain all native source data."""
import hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');Q=E/'UnityProjectR1';O=Path('D:/CompetitorRender/DCityFX_01a1f788_20261120/runtime_R3_build')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=read(A/'host_preparation_R2.json');assert all(sha(Q/p)==s for p,s in old['source_files'].items())
assert read(Path(read(A/'runtime_R2_frozen.json')['path']))['source_build_result']['errors']==0
row=next(r for r in read(A/'40005_原材质与Mesh审计.json')['renderers'] if r['path']==[0]);ps=row['particle_fields'][0];renderer=row['render_components'][0]
assert renderer['type']=='ParticleSystemRenderer' and renderer['fields']['m_Materials']==[{'m_FileID':0,'m_PathID':0}]
assert ps['InitialModule']['maxNumParticles']==0 and ps['TrailModule']['enabled'] is False
assert not O.exists();O.mkdir(parents=True);shutil.copyfile(Q/'outputs/R2/android-prepared.json',O/'android-prepared.json')
p=Q/'Assets/OriginalPreview/LwCityPlayer.cs';code=p.read_text(encoding='utf-8-sig')
oldtext='[Serializable] public class SourceOrphanRenderer';assert code.count(oldtext)==1
code=code.replace(oldtext,'[Serializable] public class SourceZeroCapacityParticle { public int[] path;public string sourceRendererPathId; }\n '+oldtext)
oldtext='public SourceBundle[] bundles;';assert code.count(oldtext)==1;code=code.replace(oldtext,oldtext+'public SourceZeroCapacityParticle[] originalZeroCapacityParticles;')
oldtext='  void CheckSourceMaterials(){';assert code.count(oldtext)==1
code=code.replace(oldtext,'''  bool SourceParticleWasZeroCapacity(ParticleSystemRenderer renderer,ParticleSystem ps){
   if(cfg.originalZeroCapacityParticles==null)return false;
   foreach(var spec in cfg.originalZeroCapacityParticles){var matches=At(spec.path).GetComponents<ParticleSystemRenderer>();if(matches.Length!=1)throw new Exception("Original zero-capacity source reference ambiguous");if(matches[0]!=renderer)continue;if(ps.main.maxParticles!=0||ps.particleCount!=0||ps.trails.enabled||renderer.sharedMaterial!=null||renderer.trailMaterial!=null)throw new Exception("Original zero-capacity material-less container differs from source");return true;}
   return false;
  }
'''+oldtext)
oldtext='if(pr.renderMode!=ParticleSystemRenderMode.None';assert code.count(oldtext)==1;code=code.replace(oldtext,'if(SourceParticleWasZeroCapacity(pr,ps))continue;'+oldtext)
p.write_text(code,encoding='utf-8',newline='\n')
p=Q/'Assets/Editor/LwCityBuild.cs';code=p.read_text(encoding='utf-8-sig');code=code.replace('0.28.3','0.28.4').replace('Path.Combine(project,"outputs/R2/LwCityOriginal.apk")','Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APK")').replace('Path.Combine(project,"outputs/R2/build-result.json")','Path.Combine(Path.GetDirectoryName(Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APK")),"build-result.json")');assert 'outputs/R2' not in code;p.write_text(code,encoding='utf-8',newline='\n')
code=(E/'build_R2.ps1').read_text(encoding='utf-8-sig');code=code.replace("$previewOut = Join-Path $previewProject 'outputs\\R2'","$previewOut = '"+str(O)+"'");assert "Join-Path $previewProject 'outputs\\R2'" not in code
code=code.replace("$env:TEMP = Join-Path $previewProject 'Temp'","$env:TEMP = Join-Path $previewOut 'Temp'")
(E/'build_R3.ps1').write_text(code,encoding='utf-8-sig')
proof=dict(native_runtime_revision='R3',output=str(O),R2_frozen=read(A/'runtime_R2_frozen.json'),source_audit=str(A/'40005_原材质与Mesh审计.json'),source_zero_capacity_particle=dict(path=row['path'],sourceRendererPathId=renderer['path_id']),source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.dll','.asmdef']},change='Generic source-proven zero-capacity particle container exception; no asset, material, emission, maximum, enabled state or timeline mutation.')
(A/'host_preparation_R3.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(launcher=str(E/'build_R3.ps1'),output=str(O)),ensure_ascii=False))
