from cl import *
import re
main=Path(R)/'client'
rsp=next(main.glob('Library/Bee/artifacts/*/GameMainLogic.rsp')).read_text(encoding='utf-8-sig').splitlines()
sdk=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data')
for t in targets:
 w=Path('C:/x3p-wt-xmas-safe-'+t+'-1221')
 s.run(['git','-C',w,'sparse-checkout','add','/client/Assets/Scripts/'],check=True)
 out=Path.cwd()/('offline-'+t)
 out.mkdir(exist_ok=True)
 files=set(s.check_output(['git','-C',w,'ls-files','client/Assets/Scripts']).decode().splitlines())
 cs=sorted([p[7:] for p in files if p.endswith('.cs') and not any(k in p for k in ['~/','/Editor/','/CSShared/Map/Common/Libs/','/Utils/Triangle/'])])
 orig={l.strip('"') for l in rsp if l.endswith('.cs"')}
 print(t,len(cs),len(orig),list(set(cs)-orig)[:3],list(orig-set(cs))[:3],flush=True)
 opts=[l for l in rsp if not l.startswith(('-out:', '-refout:', '"','-pdb:','-doc:','-errorlog:'))]
 opts+=['-out:"'+out.as_posix()+'/GameMainLogic.dll"']+['"'+(w/'client'/p).as_posix()+'"' for p in cs]
 (out/'compile.rsp').write_text('\n'.join(opts),encoding='utf-8-sig')
 with (out/'result.txt').open('wb') as log:
  rc=s.call([sdk/'NetCoreRuntime/dotnet.exe',sdk/'DotNetSdkRoslyn/csc.dll','/noconfig','@'+str(out/'compile.rsp')],cwd=main,stdout=log,stderr=s.STDOUT)
 print(t,rc,flush=True)

