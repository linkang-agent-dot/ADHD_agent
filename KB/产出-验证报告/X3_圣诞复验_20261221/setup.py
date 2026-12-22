from cl import *
ps=[p for p in Path('pick.txt').read_text().splitlines() if not any(x in p for x in ['/ProtoGen/','/CSShared','/EvoLab/','ActivityMeta.PayGachaTierSelect.cs'])]
Path('scope.txt').write_text('\n'.join(ps))
Path('sparse.txt').write_text('/.gitattributes\n/.gitignore\n/.githooks/\n/.agents/skills/displaykey/\n/scripts/\n/client/Assets/Editor/Config/DisplayKey/\n/client/Assets/Res/Config/DisplayKey/\n'+'\n'.join('/'+p for p in ps)+'\n')
for t,ref in targets.items():
 w='C:/x3p-wt-xmas-safe-'+t+'-1221'
 b='feature/xmas-client-safe-'+t+'-1221'
 git('worktree','add','--no-checkout','-b',b,w,'origin/'+t)
 def g(*a,**kw):s.run(['git','-C',w,*a],check=True,**kw)
 g('config','--worktree','core.sparseCheckout','true')
 g('sparse-checkout','set','--no-cone','--stdin',input=Path('sparse.txt').read_bytes())
 g('checkout',b)
