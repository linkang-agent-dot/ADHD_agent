from helper import *
o=t.parent/'T0050'
for mode,script in [('red','red'),('green','extract')]:
 sp.check_call(['python',o/('probe/'+script+'.py')],cwd=w)
 with open(o/(mode+'2.log'),'wb') as f:code=sp.call(['dotnet','run','--no-restore'],cwd=o/'probe',stdout=f,stderr=sp.STDOUT)
 print(mode,code)
 assert code==(4 if mode=='red' else 0)
