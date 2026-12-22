"""Check the built own tool and restored preferences; no installation or media-qualification claim."""
import json,hashlib,zipfile,re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';out=P/'outputs';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert read(out/'build-result.json')=={'result':'Succeeded','errors':0,'APK_installed':False}
process=read(out/'android-process-result.json');assert process['exitCode']==0 and process['gui'] is False
before=read(out/'ndk-preferences-before.json');after=read(out/'ndk-preferences-after.json');assert before==after
apk=out/'SsOriginalCapture.apk';binary=apk.read_bytes()
with zipfile.ZipFile(apk) as z:
 manifest=z.read('AndroidManifest.xml');identifier='com.tap4fun.ssoriginal';assert identifier.encode() in manifest or identifier.encode('utf-16-le') in manifest
proof=read(E/'来源证据/原包摄像机与PlayerSettings.json');tag=next(r['tree'] for r in proof['camera_and_settings'] if r['type']=='TagManager');expected=[r['uniqueID'] for r in tag['m_SortingLayers']]
text=(P/'ProjectSettings/TagManager.asset').read_text(encoding='utf-8-sig');actual=[int(s)&0xffffffff for s in re.findall(r'(?m)^\s+uniqueID:\s*(-?\d+)',text)];assert actual==expected
sources=[P/'Assets/Preview/SsNativePlayer.cs',P/'Assets/Preview/SsNativePipelineAsset.cs',P/'Assets/Editor/SsNativeBuild.cs',P/'ProjectSettings/TagManager.asset',P/'Packages/manifest.json']
result={'status':'OWN_TOOL_BUILD_CHECK_PASS_NOT_INSTALLED_NOT_RENDERED','project':str(P),'own_package':identifier,'APK':str(apk),'APK_bytes':len(binary),'APK_sha256':hashlib.sha256(binary).hexdigest(),'build_result':'Succeeded','compile_build_errors':0,'NDK_preferences_restored':True,'source_sorting_layer_ids_preserved':actual,'Gamma_and_GLES3':'Set by builder; actual runtime still unverified','camera':'neutral front orthographic preview, original SS world camera not asserted','sources':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],'game_APK_downloaded':False,'APK_installed':False,'device_used':False,'GIF_count':0,'qualified_count':0}
dest=out/'构建核验.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ('sources','source_sorting_layer_ids_preserved')},ensure_ascii=False))
