"""Stage reviewed Android viewer and genuine Timeline Runtime inside the authorized D: project."""
import argparse,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PROJECT=Path(r'D:\CompetitorRender\LA_20261117')
TIMELINE=Path(r'C:\x3-project\client\Library\PackageCache\com.unity.timeline@1.7.7\Runtime')
def main():
    parser=argparse.ArgumentParser(__doc__);parser.add_argument('--runtime-version',choices=['v1','v2','v3','v4','v5'],default='v1');args=parser.parse_args()
    assert str(PROJECT.resolve()).lower().startswith('d:\\competitorrender\\')
    sources=ROOT/'scripts/android_original_preview'
    runtime=PROJECT/'Assets/OriginalPreview';editor=PROJECT/'Assets/Editor'
    runtime.mkdir(parents=True,exist_ok=True);editor.mkdir(parents=True,exist_ok=True)
    runtime_source=sources/'OriginalBundlePlayer.cs' if args.runtime_version=='v1' else sources/args.runtime_version/'OriginalBundlePlayer.cs'
    shutil.copyfile(runtime_source,runtime/'OriginalBundlePlayer.cs')
    shutil.copyfile(sources/'AndroidOriginalBuild.cs',editor/'AndroidOriginalBuild.cs')
    timeline_dest=PROJECT/'Assets/ThirdParty/TimelineRuntime'
    if not timeline_dest.is_dir():shutil.copytree(TIMELINE,timeline_dest)
    assert len(list((PROJECT/'Assets').rglob('Unity.Timeline.asmdef')))==1
    prepared={'project':str(PROJECT),'runtime_version':args.runtime_version,'entry':'AndroidOriginalBuild.Build','backend':'Mono2x','architecture':'ARMv7','graphics':'OpenGLES3','color_space':'Gamma (verified original 1.0.108 APK)','capture_default':'probe_only','source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [runtime/'OriginalBundlePlayer.cs',editor/'AndroidOriginalBuild.cs',timeline_dest/'Unity.Timeline.asmdef']},'build_verified':False,'device_verified':False}
    out=PROJECT/'outputs/android-prepared.json';out.write_text(json.dumps(prepared,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(prepared,ensure_ascii=False))
if __name__=='__main__':main()
