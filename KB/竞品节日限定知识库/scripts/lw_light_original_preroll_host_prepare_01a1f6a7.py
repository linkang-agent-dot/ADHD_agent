"""Private D-only capture-adapter clone: preserve exact original preflight frame clock, without seeking or changing game components."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');src=E/'UnityProjectFullCold_1713';dst=D/'UnityProjectOriginalPreroll'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert not dst.exists() and shutil.disk_usage('D:/').free>7*2**30
for sub in ['Assets','Packages','ProjectSettings']:shutil.copytree(src/sub,dst/sub)
original=[{'relative':str(p.relative_to(dst)),'sha256':sha(p)} for p in (dst/'Assets').rglob('*') if p.is_file() and ('OriginalRuntime' in p.parts or 'OriginalNova' in p.parts)]
p=dst/'Assets/OriginalPreview/LwTimelinePlayer.cs';text=p.read_text(encoding='utf-8-sig')
anchor='public bool fixedComparisonCamera;';assert text.count(anchor)==1;text=text.replace(anchor,anchor+'public int comparisonPreflightFrames;')
anchor='   if(cfg.capture){bool prepared=false;';assert text.count(anchor)==1
clock='''   if(cfg.capture&&cfg.fixedComparisonCamera&&cfg.comparisonPreflightFrames>0){
    if(cfg.comparisonPreflightFrames<ev.preflightFrames||cfg.comparisonPreflightFrames>cfg.fps*120*5){Fail("Invalid original preflight frame count");yield break;}
    ev.phase="preserve_original_native_preroll_clock";Save();
    while(ev.preflightFrames<cfg.comparisonPreflightFrames){yield return new WaitForEndOfFrame();ev.preflightFrames++;}
   }
'''
text=text.replace(anchor,clock+anchor);p.write_text(text,encoding='utf-8')
assert all(sha(dst/r['relative'])==r['sha256'] for r in original)
out=dst/'outputs';out.mkdir();(out/'android-prepared.json').write_text('{}',encoding='utf-8')
launch=(E/'build_lw_light_full_r2_1740.ps1').read_text(encoding='utf-8-sig')
launch=launch.replace(str(src),str(dst)).replace("Join-Path $previewProject 'outputs_r2'","Join-Path $previewProject 'outputs'")
launch=launch.replace("StartsWith('E:\\CompetitorRender\\LWLight_01a1f6a7_20261120\\'","StartsWith('D:\\CompetitorRender\\LWLight_01a1f6a7_20261120\\'")
launch=launch.replace('Get-PSDrive -Name E','Get-PSDrive -Name D').replace("$guard['minimumDiskGiB']=2","$guard['minimumDiskGiB']=5").replace('$guard.freeDiskGiB -lt 2','$guard.freeDiskGiB -lt 5')
launcher=D/'build_original_preroll.ps1';launcher.write_text(launch,encoding='utf-8-sig')
proof={'at':datetime.now().astimezone().isoformat(),'reason':'16024 original388 preflight steps/firstSimple32.3333359 vs fixed-camera R2 194 steps/16.1666679. Recover original clock through native frame waiting; do not relax comparison or seek/play components.',
       'project':str(dst),'launcher':str(launcher),'pipeline_sha256':sha(dst/'Assets/OriginalPreview/LwNativePipelineAsset.cs'),'original_component_files_unchanged':original,
       'added_autoplay':False,'shader_material_texture_changes':False,'new_APK_pending':True,'source_E_written':False}
(out/'source_preparation.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(dst),'launcher':str(launcher),'original_files_unchanged':len(original),'pipeline_SHA':proof['pipeline_sha256']},ensure_ascii=False))
