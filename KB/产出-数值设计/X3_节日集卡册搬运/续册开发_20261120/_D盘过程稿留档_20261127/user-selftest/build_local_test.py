import json,os,subprocess,sys
from pathlib import Path
root=Path(__file__).parent;main=Path(r'C:\x3-project')
result={}
for name in ['GameServer','MapServer']:
    log=root/(name+'-test-build.log')
    with log.open('w',encoding='utf-8') as f:
        p=subprocess.run(['dotnet','build',str(main/f'server/{name}.Hotfix/{name}.Hotfix.csproj'),'--no-restore','-v:minimal'],cwd=main/'server',stdout=f,stderr=subprocess.STDOUT,encoding='utf-8')
    result[name]={'exit_code':p.returncode,'log':str(log)}
    (root/'test-build-receipt.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(name,p.returncode,flush=True)
    if p.returncode:sys.exit(p.returncode)
