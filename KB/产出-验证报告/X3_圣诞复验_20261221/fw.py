exec(open('compile_safe.py',encoding='utf-8-sig').read().split('for t in targets:')[0])
w=Path('C:/x3p-wt-xmas-safe-dev-1221')
out=Path.cwd()/'offline-dev'
s.run(['git','-C',w,'sparse-checkout','add','/client/Assets/TFWCore/Script/'],check=True)
lines=next(main.glob('Library/Bee/artifacts/*/Framework.rsp')).read_text(encoding='utf-8-sig').splitlines()
opts=[]
for l in lines:
 if l.startswith(('-out:', '-refout:','-pdb:','-doc:','-errorlog:')):continue
 if l.startswith('"'):
  source=w/'client'/l.strip('"')
  if not source.exists():
   source.parent.mkdir(parents=True,exist_ok=True)
   source.write_bytes(git('show',targets['dev']+':client/'+l.strip('"')))
  l='"'+source.as_posix()+'"'
 opts.append(l)
opts+=['-out:"'+out.as_posix()+'/Framework.dll"']
(out/'fw.rsp').write_text('\n'.join(opts),encoding='utf-8-sig')
with (out/'fw.txt').open('wb') as log:
 rc=s.call([sdk/'NetCoreRuntime/dotnet.exe',sdk/'DotNetSdkRoslyn/csc.dll','/noconfig','@'+str(out/'fw.rsp')],cwd=main,stdout=log,stderr=s.STDOUT)
print('framework',rc,flush=True)
if not rc:
 code=open('compile_safe.py',encoding='utf-8-sig').read().replace(" s.run(['git'", " if t=='master':s.run(['git'").replace(' opts+=',""" opts=['-r:"'+(Path.cwd()/'offline-dev/Framework.dll').as_posix()+'"' if l.endswith('/Framework.ref.dll"') else l for l in opts]
 opts+=""")
 exec(code)
