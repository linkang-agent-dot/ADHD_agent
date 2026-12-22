from pathlib import Path
import xml.etree.ElementTree as E,subprocess,json
main=Path(r'C:\x3-project\client'); wt=Path(r'C:\x3p-wt-bf-week3-mech-20261030\client'); out=Path(r'D:\x3-slotmachine-validation-20261030');out.mkdir(parents=True,exist_ok=True)
n={'m':'http://schemas.microsoft.com/developer/msbuild/2003'};project=E.parse(main/'GameMainLogic.csproj')
sources={}
baseline=out/'baseline/client'
# Compile one coherent checkout. Do not mix main working-tree changes into this branch.
for file in (baseline/'Assets/Scripts').rglob('*.cs'):
 rel=file.relative_to(baseline)
 if any(part.endswith('~') for part in rel.parts) or 'Editor' in rel.parts:continue
 if 'CSShared/Map/Common/Libs/' in rel.as_posix() or 'Utils/Triangle/' in rel.as_posix():continue
 local=wt/rel
 sources[str(rel)]=local if local.exists() else file
for folder in ['Assets/Scripts/UI/SlotMachine','Assets/Scripts/CSShared','Assets/Scripts/CSSharedHotfix','Assets/Scripts/Entity','Assets/Scripts/Protos','Assets/Scripts/UI/Gen']:
 for file in (wt/folder).rglob('*.cs'):
  if any(part.endswith('~') for part in file.parts):continue
  if any(x in file.name for x in ['SlotMachine','Coupon']):sources[str(file.relative_to(wt))]=file
refs=[]
for node in project.findall('.//m:Reference/m:HintPath',n):
 file=Path(node.text)
 if not file.is_absolute():file=main/file
 if file.exists():refs.append(file)
for node in project.findall('.//m:ProjectReference',n):
 name=node.find('m:Name',n).text;file=main/'Library/ScriptAssemblies'/(name+'.dll')
 if file.exists():refs.append(file)
 else:raise RuntimeError('Missing reference '+str(file))
defines=project.find('.//m:DefineConstants',n).text
args=['-noconfig','-nostdlib+','-target:library','-langversion:9.0','-unsafe','-define:'+defines,'-out:'+str(out/'GameMainLogic.dll')]
args += ['-analyzer:"'+x.get('Include')+'"' for x in project.findall('.//m:Analyzer',n) if Path(x.get('Include')).exists()]
args+=['-r:"'+str(x)+'"' for x in refs]+['"'+str(x)+'"' for x in sources.values()]
rsp=out/'client.rsp';rsp.write_text('\n'.join(args),encoding='utf-8')
unity=Path(r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data')
with (out/'client_compile.log').open('w',encoding='utf-8') as log:
 result=subprocess.run([str(unity/'NetCoreRuntime/dotnet.exe'),str(unity/'DotNetSdkRoslyn/csc.dll'),'@'+str(rsp)],stdout=log,stderr=subprocess.STDOUT)
summary={'exit_code':result.returncode,'sources':len(sources),'references':len(refs),'log':str(out/'client_compile.log'),'out':str(out/'GameMainLogic.dll')}
(out/'client_compile_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))



