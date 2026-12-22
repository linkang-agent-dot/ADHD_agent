import subprocess,json
from pathlib import Path
root=Path(__file__).parent;r2=root/'第二轮_20261119';repo=Path(r'E:\P2\client')
if not repo.is_dir():raise SystemExit('P2 path not present')
sha=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip();gs=['985358949ca17e3419f7af9bebbd7bd5','7291f8f9485e9a845ae3c1c46a963e65','4dd239c67e4ea904cb55d583983d5576'];pat=r2/'source_guid_patterns.txt';pat.write_text('\n'.join('guid: '+g for g in gs),encoding='ascii');p=subprocess.run(['git','-C',str(repo),'grep','-n','-F','-f',str(pat),sha,'--',':(glob)client/Assets/**/*.meta'],capture_output=True);out={'repo':str(repo),'sha':sha,'command':'git grep exact GUID in tracked .meta only','returncode':p.returncode,'matches':p.stdout.decode('utf-8','replace')};(r2/'original_p2_guids.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
