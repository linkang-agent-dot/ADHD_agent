"""Stage source-only input for an isolated REMOTE AWM Unity compatibility probe."""
import hashlib,json,shutil
from pathlib import Path
from collect_eight_game_assets import CACHE,ROOT
P=CACHE/'last_asylum/city_presentation'
OUT=Path(r'D:\gamelab_cache\la_display_awm_20261117')
def main():
    source=json.loads((P/'restore_pack/manifest.json').read_text(encoding='utf-8'))
    result={'purpose':source['purpose'],'source_unity_version':source['source_unity_version'],'bundles':[],'prefabs':[],'cameraConfirmed':False}
    OUT.mkdir(exist_ok=True)
    for file in source['files']:
        src=Path(file['path']);raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()==file['sha256']
        skipped=8 if raw.startswith(b'UnityRawUnityFS\0') else 0
        payload=raw[skipped:];assert payload.startswith((b'UnityFS\0',b'UnityRaw\0',b'UnityWeb\0')),src
        relative=Path('bundles')/file['bundle'];target=OUT/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
        result['bundles'].append({'bundle':file['bundle'],'relativePath':relative.as_posix(),'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest(),'source_sha256':file['sha256'],'stripped_wrapper_bytes':skipped})
    for asset in source['assets']:
        for path,ref in asset['sources'].items():
            if not path.endswith(('_ui.prefab','_world.prefab')):continue
            result['prefabs'].append({'name':asset['name'],'context':'appearance_UI' if path.endswith('_ui.prefab') else 'world_map','assetPath':path,'bundle':ref['bundle'],'pathId':ref['pathId'],'assetKey':asset['assetPath']})
    (OUT/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    scripts=ROOT/'scripts/awm_preview';(OUT/'EditorSource').mkdir(exist_ok=True)
    shutil.copyfile(scripts/'GameAppearanceProbe.cs',OUT/'EditorSource/GameAppearanceProbe.cs');shutil.copyfile(scripts/'run.ps1',OUT/'run.ps1')
    command="awm run --no-git --dir D:\\gamelab_cache\\la_display_awm_20261117 --workspace gamelab-la-display-20261117 --worker pc-2010092 --require unity=2022.3.62f2c1 --detach --timeout 30m --exclude '_UnityProject/**' --exclude 'out/**' --output 'out/**' -- powershell -NoProfile -ExecutionPolicy Bypass -File run.ps1"
    (OUT/'SUBMIT_COMMAND.txt').write_text(command+'\n',encoding='utf-8')
    check={'workspace':str(OUT),'bundles':len(result['bundles']),'prefabs':len(result['prefabs']),'bytes':sum(b['bytes'] for b in result['bundles']),'credentials_included':False,'remote_job_submitted':False,'reason':'AWM employee 1957 is viewer; placement explain returned HTTP403 jobs.submit. Administrator must grant developer.'}
    (OUT/'preflight.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(check,ensure_ascii=False))
if __name__=='__main__':main()
