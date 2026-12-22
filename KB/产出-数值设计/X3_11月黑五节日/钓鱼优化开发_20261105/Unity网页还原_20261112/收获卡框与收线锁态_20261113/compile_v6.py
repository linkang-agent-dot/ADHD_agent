from pathlib import Path
import json,subprocess,hashlib
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113');old=case/'build-v5';new=case/'build-v6';new.mkdir(exist_ok=True)
s=(old/'client.rsp').read_text(encoding='utf-8');s=s.replace(str(old),str(new))
rel='client/Assets/Scripts/UI/Actv/UIActvMainPanel.FishingMaster.cs'
source='"E:\\x3p-wt-fishing-web-restore-20261112\\'+rel.replace('/','\\')+'"'
assert source in s
s=s.replace(source,'"'+str(wt/rel)+'"')
rsp=new/'client.rsp';rsp.write_text(s,encoding='utf-8',newline='')
oldcmd=json.loads((old/'command.json').read_text(encoding='utf-8'))
argv=oldcmd['argv'][:2]+['@'+str(rsp)]
r=subprocess.run(argv,cwd='C:/x3-project/client',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(new/'client_compile.log').write_bytes(r.stdout)
result={'argv':argv,'exit':r.returncode,'targets_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in map(Path,json.loads((case/'inspection.json').read_text(encoding='utf-8'))['targets']) if p.is_file()}}
(new/'command.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'exit':r.returncode,'log':str(new/'client_compile.log'),'tail':r.stdout.decode('utf-8',errors='replace')[-1500:]},ensure_ascii=False));raise SystemExit(r.returncode)
