from cl import *
a,b=[set(Path(t+'.txt').read_text().splitlines()) for t in ['787c4e6510e','79c705479b8']]
for rev in ['c0017457862','84aa6753722','93ba0a87f4a','15d51f293b2','2d71bceda2a','9bafb99eab9','8e05dc9db27']:
 patch=git('diff',rev+'^',rev,'--','client/Assets/Scripts/UI','client/Assets/Scripts/Entity','client/Assets/Scripts/RedPoint','client/Assets/Scripts/VideoPlay')
 if not patch:continue
 for revmode in [[],['-R']]:
  r=s.run(['git','-C','C:/x3p-wt-xmas-safe-dev-1221','apply','--check',*revmode,'-'],input=patch,capture_output=True)
  if not r.returncode:print(rev,'already' if revmode else 'clean');break
 else:print(rev,'diverged')
for rev in ['f0a2e1c8229','b2922441128','bce08655720','6340122b193','117f74af405','40298521831','7b0e87e75a3']:
 ps=set(git('diff','--name-only',rev+'^',rev,'--','client').decode().splitlines())&a
 print(rev,collections.Counter(p.split('.')[-1] for p in ps if not p.endswith(('.bytes','.meta'))),[p.split('/')[-1] for p in ps if p.endswith('.cs')])
print('master only',len(b-a),len((b-a)-delta) if False else '')
