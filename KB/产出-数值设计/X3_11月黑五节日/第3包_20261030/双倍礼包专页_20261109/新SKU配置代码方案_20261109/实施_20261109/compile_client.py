from pathlib import Path
import io,json,subprocess,tarfile,xml.etree.ElementTree as E,hashlib

wt=Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
main=Path(r'C:\x3-project\client')
out=Path(__file__).parent/'build'
out.mkdir(exist_ok=True)
baseline=out/'head_source'
if not baseline.exists():
    data=subprocess.check_output(['git','archive','HEAD','client/Assets/Scripts'],cwd=wt)
    baseline.mkdir()
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:archive.extractall(baseline,filter='data')
ns={'m':'http://schemas.microsoft.com/developer/msbuild/2003'}
project=E.parse(main/'GameMainLogic.csproj')
sources={}
for base in [baseline/'client',wt/'client']:
    for file in (base/'Assets/Scripts').rglob('*.cs'):
        rel=file.relative_to(base)
        if any(part.endswith('~') for part in rel.parts) or 'Editor' in rel.parts:continue
        if 'CSShared/Map/Common/Libs/' in rel.as_posix() or 'Utils/Triangle/' in rel.as_posix():continue
        sources[str(rel)]=file
refs=[]
for node in project.findall('.//m:Reference/m:HintPath',ns):
    path=Path(node.text)
    if not path.is_absolute():path=main/path
    if not path.exists():raise FileNotFoundError(path)
    refs.append(path)
for node in project.findall('.//m:ProjectReference',ns):
    path=main/'Library/ScriptAssemblies'/(node.find('m:Name',ns).text+'.dll')
    if not path.exists():raise FileNotFoundError(path)
    refs.append(path)
args=['-noconfig','-nostdlib+','-target:library','-langversion:9.0','-unsafe','-define:'+project.find('.//m:DefineConstants',ns).text,'-out:'+str(out/'GameMainLogic.dll')]
args+=['-analyzer:"'+n.get('Include')+'"' for n in project.findall('.//m:Analyzer',ns) if Path(n.get('Include')).exists()]
args+=['-r:"'+str(p)+'"' for p in refs]+['"'+str(p)+'"' for p in sources.values()]
rsp=out/'client.rsp';rsp.write_text('\n'.join(args),encoding='utf-8')
unity=Path(r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data')
before={r:hashlib.sha256(p.read_bytes()).hexdigest() for r,p in sources.items()}
with (out/'client_compile.log').open('w',encoding='utf-8') as log:
    result=subprocess.run([str(unity/'NetCoreRuntime/dotnet.exe'),str(unity/'DotNetSdkRoslyn/csc.dll'),'@'+str(rsp)],stdout=log,stderr=subprocess.STDOUT)
after={r:hashlib.sha256(p.read_bytes()).hexdigest() for r,p in sources.items()}
receipt=dict(exit_code=result.returncode if before==after else 2,compiler_exit_code=result.returncode,source_unchanged_during_compile=before==after,sources=len(sources),references=len(refs),log=str(out/'client_compile.log'),source_sha256={r:hashlib.sha256(p.read_bytes()).hexdigest() for r,p in sources.items()})
(out/'client_compile_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in receipt.items() if k!='source_sha256'}))
