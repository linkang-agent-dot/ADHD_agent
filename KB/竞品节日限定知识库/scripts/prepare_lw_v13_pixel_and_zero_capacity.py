"""Fix host gates using measured failures; no original particle/model data is edited."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;KB=ROOT/'scripts/lw_city_original_preview';TL=ROOT/'scripts/lw_timeline_front_01a1f32a'
PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119')
archive=ROOT/'美术资产/交付暂存/A主城_20261119/原宿主V12_0033';assert not archive.exists();archive.mkdir()
for p in [*KB.glob('*.cs'),*(KB/'original_runtime').glob('*.cs'),TL/'LwTimelinePlayer.cs',TL/'LwModeRouter.cs']:
    assert not (archive/p.name).exists();shutil.copyfile(p,archive/p.name)
for name in ['android-process-result.json','build-result.json']:shutil.copyfile(PROJECT/'outputs'/name,archive/name)
apk=PROJECT/'outputs/LwCityOriginal.apk';(archive/'apk_identity.json').write_text(json.dumps({'path':str(apk),'sha256':hashlib.sha256(apk.read_bytes()).hexdigest()}),encoding='utf-8')
for kbpath,projectpath in [(KB/'LwCityPlayer.cs',PROJECT/'Assets/OriginalPreview/LwCityPlayer.cs'),(TL/'LwTimelinePlayer.cs',PROJECT/'Assets/OriginalPreview/LwTimelinePlayer.cs')]:
    text=kbpath.read_text(encoding='utf-8');old='public SourceNullMainMaterial[] originalNullMainMaterials;';assert text.count(old)==1
    text=text.replace(old,old+'public SourceNullMainMaterial[] originalZeroCapacityMaterials;')
    old='  void CheckSourceMaterials()';assert text.count(old)==1
    helper='  bool SourceHasZeroCapacity(ParticleSystemRenderer renderer){if(cfg.originalZeroCapacityMaterials==null)return false;foreach(var spec in cfg.originalZeroCapacityMaterials){var matches=At(spec.path).GetComponents<ParticleSystemRenderer>();if(matches.Length!=1)throw new Exception("Source zero-capacity renderer ambiguous");if(matches[0]!=renderer)continue;var ps=renderer.GetComponent<ParticleSystem>();return ps!=null&&ps.main.maxParticles==0&&ps.particleCount==0&&!ps.trails.enabled;}return false;}\n'
    text=text.replace(old,helper+old)
    old='pr.sharedMaterial!=null||!SourceMainMaterialWasNull(pr)';assert text.count(old)==1
    text=text.replace(old,'pr.sharedMaterial!=null||(!SourceMainMaterialWasNull(pr)&&!SourceHasZeroCapacity(pr))')
    if kbpath==TL/'LwTimelinePlayer.cs':
        old='if(cfg.fitVisiblePixels){yield return FitByNativeVisiblePixels();';assert text.count(old)==1
        text=text.replace(old,'if(cfg.fitVisiblePixels){FitCamera();yield return FitByNativeVisiblePixels();')
    for target in [kbpath,projectpath]:target.write_text(text,encoding='utf-8',newline='')
print(json.dumps({'preserved_host':str(archive),'pixel_fit':'starts from model bounds; complete native Timeline visible pixels determine fixed camera','material_gate':'only exact source maxParticles0/no-trails/main-null nodes, while current native capacity/count remain0'},ensure_ascii=False))
