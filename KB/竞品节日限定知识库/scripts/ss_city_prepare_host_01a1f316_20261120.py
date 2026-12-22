"""Prepare an asset-free SS native preview host on E. Does not install or run an APK."""
import json,sys,shutil
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject'
assert shutil.disk_usage('D:/').free>=5*2**30
for folder in ('Packages','ProjectSettings','outputs','Temp'):(P/folder).mkdir(parents=True,exist_ok=True)
mods=['assetbundle','director','jsonserialize','particlesystem','physics','audio','animation','imgui','imageconversion','unitywebrequest','unitywebrequestassetbundle','unitywebrequesttexture']
(P/'Packages/manifest.json').write_text(json.dumps({'dependencies':{'com.unity.modules.'+m:'1.0.0' for m in mods}},indent=2),encoding='utf-8')
(P/'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 2022.3.61f1c1\n',encoding='utf-8')
proof=json.loads((E/'来源证据/原包摄像机与PlayerSettings.json').read_text(encoding='utf-8'))
tag=next(r['tree'] for r in proof['camera_and_settings'] if r['type']=='TagManager')
layers=['%YAML 1.1','%TAG !u! tag:unity3d.com,2011:','--- !u!78 &1','TagManager:','  serializedVersion: 2','  tags: []','  layers:']
layers.extend('  - '+str(x or '') for x in tag['layers']);layers+=['  m_SortingLayers:']
for row in tag['m_SortingLayers']:layers += ['  - name: '+row['name'],'    uniqueID: '+str(row['uniqueID']),'    locked: 0']
(P/'ProjectSettings/TagManager.asset').write_text('\n'.join(layers)+'\n',encoding='utf-8')
(P/'Assets/link.xml').write_text('<linker><assembly fullname="Assembly-CSharp" preserve="all"/><assembly fullname="UnityEngine.ParticleSystemModule" preserve="all"/><assembly fullname="UnityEngine.AnimationModule" preserve="all"/><assembly fullname="UnityEngine.SpriteMaskModule" preserve="all"/></linker>',encoding='utf-8')
template=(R/'run_local_android_original.ps1').read_text(encoding='utf-8-sig')
template=template.replace('D:\\CompetitorRender\\LA_20261117',str(P)).replace("'D:\\CompetitorRender\\'","'E:\\CompetitorRender\\SSCity_01a1f316_20261120\\'").replace('AndroidOriginalBuild.Build','SsNativeBuild.Build').replace('CompetitorOriginalPreview.apk','SsOriginalCapture.apk')
template='\n'.join(line for line in template.splitlines() if not line.startswith('$env:ORIGINAL_PREVIEW_SOURCE_MANIFEST'))+'\n'
(E/'build_ss_host.ps1').write_text(template,encoding='utf-8-sig')
(P/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'SS_source_native_v1','project':str(P),'asset_free':True,'game_downloaded':False,'APK_installed':False,'capture_started':False,'source_pipeline':'URP asset identity verified; neutral original-pass host; not whole original world pipeline','original_color_space':0,'original_sorting_layers':tag['m_SortingLayers'],'camera':'neutral front orthographic preview; original world camera unknown'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'prepared':str(P),'launcher':str(E/'build_ss_host.ps1'),'APK_installed':False,'capture_started':False},ensure_ascii=False))
