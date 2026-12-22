"""Port exact nullable-main trail proof from the already verified Timeline host."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
p=ROOT/'scripts/lw_city_original_preview/LwCityPlayer.cs';text=p.read_text(encoding='utf-8')
old=' [Serializable] public class SourceBundle'
assert text.count(old)==1
text=text.replace(old,' [Serializable] public class SourceNullMainMaterial {public int[] path;public string sourceRendererPathId,sourceTrailMaterialPathId;}\n'+old)
old='public OriginalControllerSpec[] originalControllers;'
assert text.count(old)==1;text=text.replace(old,old+'public SourceNullMainMaterial[] originalNullMainMaterials;')
old='  void CheckSourceMaterials()'
assert text.count(old)==1
helper='  bool SourceMainMaterialWasNull(ParticleSystemRenderer renderer){if(cfg.originalNullMainMaterials==null)return false;foreach(var spec in cfg.originalNullMainMaterials){var matches=At(spec.path).GetComponents<ParticleSystemRenderer>();if(matches.Length!=1)throw new Exception("Original nullable-main reference ambiguous");if(matches[0]!=renderer)continue;CheckRequiredMaterial(renderer,renderer.trailMaterial);return true;}return false;}\n'
text=text.replace(old,helper+old)
old='CheckRequiredMaterial(r,pr.sharedMaterial);if(ps.trails.enabled)'
assert text.count(old)==1
text=text.replace(old,'{if(pr.sharedMaterial!=null||!SourceMainMaterialWasNull(pr))CheckRequiredMaterial(r,pr.sharedMaterial);}if(ps.trails.enabled)')
for target in [p,Path(r'D:\CompetitorRender\LWCity_20261119\Assets\OriginalPreview\LwCityPlayer.cs')]:target.write_text(text,encoding='utf-8',newline='')
print('Ported original null-main trail whitelist; all other material gates retained')
