from base import *

probe=d/'probe'
probe.mkdir(exist_ok=True)
(probe/'probe.csproj').write_bytes((d.parent/'T0050/probe/probe.csproj').read_bytes())
def read(f):return (a/f).read_bytes().decode('utf8')
def save(f,v):(a/f).write_bytes(v.encode('utf8'))
def call(name,args,cwd):
 with (d/(name+'.log')).open('wb') as log:
  ret=sp.call(args,cwd=cwd,stdout=log,stderr=sp.STDOUT)
 (d/(name+'.exit')).write_text(str(ret))
 print(name,ret,flush=True)
 return ret

os.environ['TABLE_EXPORT_SERIAL']='1'
call('serial',[sys.executable,'-X','utf8','ExportTable.py'],a/'gdconfig/Tools/table_exporter')

from base import *
import time
for i in range(180):
 if all((d/(x+'.exit')).exists() for x in ['client','serial','green']):break
 time.sleep(4)
for name in ['publish','mr']:
 with (d/(name+'.txt')).open('wb') as out:
  sp.check_call([sys.executable,'-X','utf8','-u',d/(name+'.py')],stdout=out,stderr=sp.STDOUT)
