"""Small static handoff check; never opens Unity or a device."""
import hashlib
import json
from pathlib import Path

KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
HERE=Path(__file__).resolve().parent
SCRIPTS=KB/'scripts/dw_android_original_preview'
sources=[SCRIPTS/'DwOriginalBundlePlayer.cs',SCRIPTS/'DwVerifiedSources.cs',SCRIPTS/'Editor/DwAndroidOriginalBuild.cs']
runtime=sources[0].read_text(encoding='utf-8-sig')
builder=sources[2].read_text(encoding='utf-8-sig')
assert 'ColorSpace.Linear' in runtime and 'PlayerSettings.colorSpace = ColorSpace.Linear' in builder
assert 'LoadAssetWithSubAssets<AnimationClip>' in runtime and 'AnimationClipPlayable.Create(graph, walk)' in runtime
assert 'unknown' not in builder.lower() or 'Unknown source root' in builder
capture=runtime[runtime.index('bool Capture('):runtime.index('public static int FrameCount(')]
assert capture.index('if (!ValidateMaterials())') < capture.index('cameraView.Render()') < capture.index('File.WriteAllBytes(')
assert 'finally' in builder and 'ndkPreferenceRestored' in builder
assert '"0.6.0"' in builder and 'bundleVersionCode = 6' in builder
requests=[]
for file in (HERE/'default_probe.json',HERE/'40001_原walk与特效.json',HERE/'40002_原walk与特效.json'):
    config=json.loads(file.read_text(encoding='utf-8'),parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
    assert len(config['bundles'])==18 and isinstance(config['rootPathId'],str)
    assert config['sourceColorSpace']=='Linear'
    requests.append(dict(file=file.name,rootKey=config['rootKey'],bundles=18,captureRequested=config['captureRequested'],fps=config['fps'],capture_seconds=config['captureSeconds'],expected_frames=round(config['fps']*config['captureSeconds'])))
config=json.loads((HERE/'default_probe.json').read_text(encoding='utf-8'))
total=0
for bundle in config['bundles']:
    path=Path(bundle['sourcePath']); data=path.read_bytes(); total+=len(data)
    assert hashlib.sha256(data).hexdigest()==bundle['sha256'],path
    assert data.startswith(b'UnityFS') or data.startswith(b'UnityRawUnityFS'),path
roots=json.loads((HERE/'精确两根与已知缺失.json').read_text(encoding='utf-8'))['roots']
assert len(roots)==2 and [r['particles'] for r in roots]==[14,5]
assert all(len(r['missingScripts'])==7 and all(isinstance(s['sourcePathId'],str) for s in r['missingScripts']) for r in roots)
result=dict(result='PASS',status='SOURCE_READY_NOT_UNITY_COMPILED_OR_DEVICE_RUN',checks='2 exact roots / 18 original package hashes / full JSON reload / original clip container / current-slot check before Render / Linear / NDK finally restoration',original_bundle_bytes=total,requests=requests,
            sources=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sources],pending=['Actual Android Unity2021 resource compatibility in selected player','Actual 18-package target graph load; 267 closure not loaded','Known custom script contract not restored; exact absent source slots reported','Original camera/current LOD/scale/visibility/shader globals unverified','Native visual motion/FX completeness and material appearance require frames'])
(HERE/'静态核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
