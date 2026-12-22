"""Stage the reviewed DW source in a new isolated D: project, without launching Unity."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PROJECT=Path(r'D:\CompetitorRender\DW_20261117')
SOURCE=ROOT/'scripts/dw_android_original_preview'

def main():
    assert str(PROJECT.resolve()).lower().startswith('d:\\competitorrender\\')
    for folder in ['Assets/OriginalPreview','Assets/Editor','Packages','ProjectSettings','outputs']:(PROJECT/folder).mkdir(parents=True,exist_ok=True)
    originals=[(SOURCE/'DwOriginalBundlePlayer.cs',PROJECT/'Assets/OriginalPreview/DwOriginalBundlePlayer.cs'),
               (SOURCE/'DwVerifiedSources.cs',PROJECT/'Assets/OriginalPreview/DwVerifiedSources.cs'),
               (SOURCE/'Editor/DwAndroidOriginalBuild.cs',PROJECT/'Assets/Editor/DwAndroidOriginalBuild.cs')]
    for src,dest in originals:shutil.copyfile(src,dest)
    modules=['assetbundle','director','jsonserialize','particlesystem','physics','audio','animation','imgui','ui','imageconversion','unitywebrequest','unitywebrequestassetbundle','unitywebrequesttexture']
    (PROJECT/'Packages/manifest.json').write_text(json.dumps({'dependencies':{'com.unity.modules.'+m:'1.0.0' for m in modules}},indent=2),encoding='utf-8')
    (PROJECT/'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 2022.3.61f1c1\n',encoding='utf-8')
    config=ROOT/'美术资产/DarkWar_原资源播放链/播放器/default_probe.json'
    data=json.loads(config.read_text(encoding='utf-8'));assert len(data['bundles'])==18
    for b in data['bundles']:assert hashlib.sha256(Path(b['sourcePath']).read_bytes()).hexdigest()==b['sha256']
    prepared={'project':str(PROJECT),'source_config':str(config),'entry':'DwAndroidOriginalBuild.Build','runtime_version':'dw_v1','version':'0.6.0','code':6,
              'backend':'Mono ARMv7 / GLES3 / Linear','original_player':'2021.3.58f1 / 1.250.670','compatibility_verified':False,
              'source_sha256':{str(dest):hashlib.sha256(dest.read_bytes()).hexdigest() for _,dest in originals}}
    (PROJECT/'outputs/android-prepared.json').write_text(json.dumps(prepared,ensure_ascii=False,indent=2),encoding='utf-8')
    launcher=(ROOT/'scripts/run_local_android_original.ps1').read_text(encoding='utf-8')
    launcher=launcher.replace(r'D:\CompetitorRender\LA_20261117',str(PROJECT))
    launcher=launcher.replace("$env:ORIGINAL_PREVIEW_SOURCE_MANIFEST = 'D:\\gamelab_cache\\la_display_awm_20261117\\manifest.json'", "$env:DW_PREVIEW_CONFIG = '"+str(config)+"'")
    launcher=launcher.replace('$env:ORIGINAL_PREVIEW_APK =','$env:DW_PREVIEW_APK =').replace('CompetitorOriginalPreview.apk','DwOriginalPreview.apk').replace('AndroidOriginalBuild.Build','DwAndroidOriginalBuild.Build')
    launcher='\n'.join(line for line in launcher.splitlines() if not line.startswith('$env:ORIGINAL_PREVIEW_APP_'))+'\n'
    assert 'LA_20261117' not in launcher and 'DW_PREVIEW_CONFIG' in launcher and 'DwAndroidOriginalBuild.Build' in launcher
    (ROOT/'scripts/run_local_dw_android_original.ps1').write_text(launcher,encoding='utf-8-sig')
    print(json.dumps(prepared,ensure_ascii=False))

if __name__=='__main__':main()
