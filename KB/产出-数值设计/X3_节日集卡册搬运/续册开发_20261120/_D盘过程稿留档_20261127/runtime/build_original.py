import json,os,subprocess,sys,hashlib
from pathlib import Path
root=Path(__file__).parent;main=Path(r'C:\x3-project')
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
plan=json.loads((root/'overlay-applied.json').read_text(encoding='utf-8'))
for rel in plan:
    b=baseline[rel];p=main/rel
    assert p.exists()==b['exists'],rel
    if p.exists():assert hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256'],rel
results={}
for name in ['GameServer','MapServer']:
    log=root/(name+'-original-build.log')
    with log.open('w',encoding='utf-8') as f:
        p=subprocess.run(['dotnet','build',str(main/f'server/{name}.Hotfix/{name}.Hotfix.csproj'),'--no-restore','-v:minimal'],cwd=main/'server',env=dict(os.environ,PYTHONUTF8='1'),stdout=f,stderr=subprocess.STDOUT)
    results[name]={'exit_code':p.returncode,'log':str(log)}
    (root/'original-build-receipt.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(name,p.returncode,flush=True)
    assert p.returncode==0
