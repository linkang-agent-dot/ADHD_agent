from overlay import *
sys.path.insert(0,str(base/'gdconfig/temp_dev/python_pb'))
import ActvCannon_pb2 as pb
f=gs/'ActvCannon.bytes'
mf=gs/'AllTableDataMd5.txt'
if sys.argv[1]=='on':
 assert not (bak/'cannon-prev').exists()
 (bak/'cannon-prev').write_bytes(f.read_bytes())
 (bak/'md5-prev').write_bytes(mf.read_bytes())
 c=pb.CActvCannon.FromString(f.read_bytes())
 assert c.Configs[51301].BaseDamage==100
 c.Configs[51301].BaseDamage=100000
 b=c.SerializeToString()
 a=mf.read_bytes().splitlines(keepends=True)
 i=next(i for i,l in enumerate(a) if l.startswith(b'ActvCannon.bytes :'))
 a[i]=a[i].replace(a[i].split(b' : ')[1].strip(),hashlib.md5(b).hexdigest().encode())
 (bak/'cannon-temp').write_bytes(b)
 (bak/'md5-temp').write_bytes(b''.join(a))
 f.write_bytes(b);mf.write_bytes(b''.join(a))
else:
 for file,key in [(f,'cannon'),(mf,'md5')]:
  assert file.read_bytes()==(bak/(key+'-temp')).read_bytes()
  file.write_bytes((bak/(key+'-prev')).read_bytes())
print('QA',pb.CActvCannon.FromString(f.read_bytes()).Configs[51301].BaseDamage)
