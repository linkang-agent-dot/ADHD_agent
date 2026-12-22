from resources import *
sdk=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data')
for t in targets:
 out=Path.cwd()/('offline-'+t)
 with (out/'result5.txt').open('wb') as log:
  rc=s.call([sdk/'NetCoreRuntime/dotnet.exe',sdk/'DotNetSdkRoslyn/csc.dll','/noconfig','@'+str(out/'compile.rsp')],cwd=Path(R)/'client',stdout=log,stderr=s.STDOUT)
 print(t,rc,flush=True)



