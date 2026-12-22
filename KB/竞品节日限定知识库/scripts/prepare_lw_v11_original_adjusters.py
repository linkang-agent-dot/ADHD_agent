"""Restore exact original position-reset helpers; preserve v10 source snapshot."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;KB=ROOT/'scripts/lw_city_original_preview'
PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119');BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
archive=ROOT/'美术资产/交付暂存/A主城_20261119/原宿主V10_2349';assert not archive.exists();archive.mkdir()
for p in [*KB.glob('*.cs'),*(KB/'original_runtime').glob('*.cs')]:shutil.copyfile(p,archive/p.name)
rows=[]
for source,name in [('BitBenderGames.MonoBehaviourWrapped.decompiled.cs','MonoBehaviourWrapped.cs'),('TrailRenderAdjuster.decompiled.cs','TrailRenderAdjuster.cs'),('ParticleRenderAdjuster.decompiled.cs','ParticleRenderAdjuster.cs'),('WorldBuildingAniEffectAni.decompiled.cs','WorldBuildingAniEffectAni.cs')]:
    p=BASE/'decompiled_city_effect_v10'/source
    for d in [KB/'original_runtime'/name,PROJECT/'Assets/OriginalRuntime'/name]:
        assert not d.exists();shutil.copyfile(p,d)
    rows.append({'type_source':str(p),'runtime_name':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'semantic_changes':False})
player=KB/'LwCityPlayer.cs';text=player.read_text(encoding='utf-8')
replacements={
 'expectedAnimators,expectedWorldEffects;':'expectedAnimators,expectedWorldEffects,expectedRestoredScripts;',
 'requiredAnimatorsAdded,worldEffects;':'requiredAnimatorsAdded,worldEffects,restoredScripts;',
 'ev.worldEffects=actor.GetComponentsInChildren<WorldBuildingAniEffect>(true).Length;':'ev.worldEffects=actor.GetComponentsInChildren<WorldBuildingAniEffect>(true).Length;ev.restoredScripts=ev.simpleAnimations+ev.worldEffects+actor.GetComponentsInChildren<WorldBuildingAniEffectAni>(true).Length+actor.GetComponentsInChildren<TrailRenderAdjuster>(true).Length+actor.GetComponentsInChildren<ParticleRenderAdjuster>(true).Length;',
 '&&ev.worldEffects==cfg.expectedWorldEffects;':'&&ev.worldEffects==cfg.expectedWorldEffects&&(cfg.expectedRestoredScripts==0||ev.restoredScripts==cfg.expectedRestoredScripts);',
 'x=="SimpleAnimation"||x=="WorldBuildingAniEffect"':'x=="SimpleAnimation"||x=="WorldBuildingAniEffect"||x=="WorldBuildingAniEffectAni"||x=="TrailRenderAdjuster"||x=="ParticleRenderAdjuster"'
}
for old,new in replacements.items():assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new)
for p in [player,PROJECT/'Assets/OriginalPreview/LwCityPlayer.cs']:p.write_text(text,encoding='utf-8',newline='')
proof={'files':rows,'render_verified':False,'scope':'Exact original decompiled helper classes; no manual Reset/Clear replacement, no altered source thresholds or trail/particle values'}
(BASE/'adjuster_source_restore.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sources':len(rows),'archive':str(archive)},ensure_ascii=False))
