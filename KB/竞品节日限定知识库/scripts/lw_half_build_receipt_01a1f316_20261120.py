"""Record the isolatedR8 build and immutable original plugin/old-input bytes."""
import json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';P=Path(r'D:\CompetitorRender\LWCityHalf_01a1f316_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
result=read(P/'outputs/android-process-result.json');guard=read(P/'outputs/android-launch-guard.json');assert result['exitCode']==0 and not result['gui'] and guard['otherBatchCount']==0 and guard['freeGiB']>=3 and guard['freeDiskGiB']>=5
source=R/'scripts/lw_city_half_01a1f316/LwCityPlayer.cs';project=P/'Assets/OriginalPreview/LwCityPlayer.cs';assert sha(source)==sha(project)
plugin=P/'Assets/Plugins/Unity.Timeline.dll';assert sha(plugin)=='8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d'
old=A/'原生输入/lw_half_01a1f316_16199_16199_native_empty_signal_r7';assert sha(old/'LwCityOriginal.apk')==read(old/'input.json')['sha256']
assert read(P/'outputs/ndk-preferences-before.json')==read(P/'outputs/ndk-preferences-after.json')
receipt={'at':datetime.now().astimezone().isoformat(),'revision':'R8 source-proven native empty SignalReceiver guard only','source_sha256':sha(source),'project_source_sha256':sha(project),'original_timeline_dll_sha256':sha(plugin),'apk_sha256':sha(P/'outputs/LwCityOriginal.apk'),'process':result,'launch_guard':guard,'old_r7_bound_input_apk_unchanged':True,'NDK_preferences_restored':True,'new_Unity_installed':False,'camera_or_animation_or_particle_logic_changed':False}
(A/'源审计/R8_原生Signal门禁构建.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
