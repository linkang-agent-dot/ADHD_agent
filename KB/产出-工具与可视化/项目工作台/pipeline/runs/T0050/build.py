from helper import *
o=t.parent/'T0050'
import concurrent.futures as cf
def build(row):
 key,dir,args=row
 with open(o/(key+'.log'),'wb') as f:
  z=sp.call(['dotnet']+args.split(),cwd=dir,stdout=f,stderr=sp.STDOUT)
 (o/(key+'.exit')).write_text(str(z))
 print(key,z,flush=True)
sp.check_call(['python',o/'probe/extract.py'])
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(build,[('green',o/'probe','run --no-restore'),('server',w/'server','build GameServer.Hotfix/GameServer.Hotfix.csproj -m:1 --no-restore'),('client',w,'build GameMainLogic.csproj --no-restore -m:1')]))
