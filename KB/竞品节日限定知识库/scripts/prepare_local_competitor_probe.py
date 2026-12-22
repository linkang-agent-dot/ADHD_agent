"""Prepare the leader-authorized D: isolated batchmode project; never launch Unity here."""
import json,shutil,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PROJECT=Path(r'D:\CompetitorRender\LA_20261117')
TIMELINE=Path(r'C:\x3-project\client\Library\PackageCache\com.unity.timeline@1.7.7')
def main():
    assert str(PROJECT.resolve()).lower().startswith('d:\\competitorrender\\')
    assert TIMELINE.is_dir()
    (PROJECT/'Assets/Editor').mkdir(parents=True,exist_ok=True)
    (PROJECT/'ProjectSettings').mkdir(exist_ok=True)
    (PROJECT/'Packages').mkdir(exist_ok=True)
    (PROJECT/'outputs').mkdir(exist_ok=True)
    (PROJECT/'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 2022.3.61f1c1\n',encoding='utf-8')
    modules=['assetbundle','director','jsonserialize','particlesystem','physics','audio','animation','imgui','ui','imageconversion']
    dependencies={'com.unity.modules.'+m:'1.0.0' for m in modules}
    dependencies['com.unity.timeline']='file:com.unity.timeline'
    (PROJECT/'Packages/manifest.json').write_text(json.dumps({'dependencies':dependencies},indent=2),encoding='utf-8')
    timeline_copy=PROJECT/'Packages/com.unity.timeline'
    if not timeline_copy.is_dir():shutil.copytree(TIMELINE,timeline_copy)
    code=ROOT/'scripts/awm_preview/GameAppearanceProbe.cs'
    target=PROJECT/'Assets/Editor/GameAppearanceProbe.cs';shutil.copyfile(code,target)
    source_manifest=Path(r'D:\gamelab_cache\la_display_awm_20261117\manifest.json')
    data=json.loads(source_manifest.read_text(encoding='utf-8'))
    for b in data['bundles']:
        p=source_manifest.parent/b['relativePath'];assert hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256']
    ready={'purpose':'Original prefab compatibility probe before faithful world-camera rendering','project':str(PROJECT),'manifest':str(source_manifest),'bundle_count':len(data['bundles']),'prefab_count':len(data['prefabs']),'requires_free_memory_gib':3,'nographics_required':True,'editor_gui_allowed':False,'shared_x3_writes_allowed':False,'launched':False,'retain':['Assets','Packages','ProjectSettings','outputs'],'authorized_cleanup_after_exit':['Library'],'timeline_package_sha256':hashlib.sha256((timeline_copy/'package.json').read_bytes()).hexdigest()}
    (PROJECT/'prepared.json').write_text(json.dumps(ready,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(ready,ensure_ascii=False))
if __name__=='__main__':main()
