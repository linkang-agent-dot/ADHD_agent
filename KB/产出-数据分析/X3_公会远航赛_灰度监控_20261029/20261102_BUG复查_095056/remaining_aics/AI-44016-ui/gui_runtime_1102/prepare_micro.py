from pathlib import Path
import json, subprocess, hashlib, re, shutil

OUT = Path(__file__).parent
SRC = Path(r'C:\x3-project\client')
PROJECT = Path(r'E:\x3-gui-runtime-20261102')
REF = 'd4c6627a997912ed1ab66ab7e35b981ec123ae5b'
assert not PROJECT.exists(), 'Do not overwrite an existing runtime project'
deps = json.loads((OUT/'dependency_readonly.json').read_text(encoding='utf-8'))
paths = set()
for row in deps:
    assert row['response']['ok']
    paths.update(row['response']['result'])
top = json.loads((OUT/'top_dependency_readonly.json').read_text(encoding='utf-8'))
assert top['ok']
paths.update(top['result'])
manifest=[]
for path in sorted(paths):
    if not path.startswith('Assets/'):
        continue
    for relative in [path, path+'.meta']:
        source = SRC/relative
        if not source.is_file():
            continue
        git = subprocess.run(['git','-C',str(SRC.parent),'show',REF+':client/'+relative],capture_output=True)
        assert git.returncode == 0, relative
        data=git.stdout
        if data.startswith(b'version https://git-lfs.github.com/spec/v1'):
            oid=re.search(rb'oid sha256:([0-9a-f]+)',data).group(1).decode()
            data=source.read_bytes()
            assert hashlib.sha256(data).hexdigest()==oid, relative
            basis='fixed-ref LFS oid verified against local payload'
        else:
            basis='fixed-ref git blob'
        target=PROJECT/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
        manifest.append({'path':relative,'sha256':hashlib.sha256(data).hexdigest(),'basis':basis})

for directory in ['ProjectSettings','Packages','Assets/Editor','Assets/NativeProbe']:
    (PROJECT/directory).mkdir(parents=True,exist_ok=True)
(PROJECT/'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 2022.3.61f1c1\n',encoding='utf-8')
(PROJECT/'Packages/manifest.json').write_text('{"dependencies":{"com.unity.ugui":"1.0.0"}}',encoding='utf-8')
# Built-in, existing local package; avoid an external package download or entire client Library.
ugui=Path(r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\Resources\PackageManager\BuiltInPackages\com.unity.ugui')
assert ugui.is_dir()
shutil.copytree(ugui,PROJECT/'Packages/com.unity.ugui')

rsp=SRC/'Library/Bee/artifacts/1900b0aE.dag/GameMainLogic.rsp'
references=[]
for line in rsp.read_text(encoding='utf-8-sig').splitlines():
    if not line.startswith('-r:'):
        continue
    p=Path(line[3:].strip('"'))
    if not p.is_absolute():p=SRC/p
    if p.name.endswith('.ref.dll'):
        p=SRC/'Library/ScriptAssemblies'/p.name.replace('.ref.dll','.dll')
    if p.is_file():references.append(str(p))
references.extend(str(p) for p in (SRC/'Library/ScriptAssemblies').glob('*.dll'))
(OUT/'assembly_candidates.json').write_text(json.dumps(sorted(set(references)),indent=2),encoding='utf-8')
(OUT/'asset_manifest.json').write_text(json.dumps({'fixed_ref':REF,'project':str(PROJECT),'files':manifest,'bytes':sum((PROJECT/x['path']).stat().st_size for x in manifest)},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'project':str(PROJECT),'assets_and_metas':len(manifest),'bytes':sum((PROJECT/x['path']).stat().st_size for x in manifest),'assembly_candidates':len(set(references))}))
