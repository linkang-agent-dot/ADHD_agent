from ml import *
import hashlib
out=Path('C:/ADHD_agent/tmp/HRMM-master-1221-1028/gdconfig/temp_dev')
sys.path.insert(0,str(out/'python_pb'))
import ActvMonsterMonopolyMonster_pb2 as pb
f='client/Assets/Res/Config/ProtoGen/ActvMonsterMonopolyMonster.bytes'
fp=repo/f
by=(out/'ProtoGen'/fp.name).read_bytes()
proto=pb.CActvMonsterMonopolyMonster()
proto.ParseFromString(by)
assert set(proto.Configs)=={1,*range(5111001,5111021)} and all(not row.DK for row in proto.Configs.values())
scope=json.load(open('scope.json'))
tsv=next(p for p in scope['modify'] if p.endswith('tsv'))
origdata=git('show',ref+':'+tsv).decode('utf-8-sig').splitlines()
newdata=(repo/tsv).read_text(encoding='utf-8-sig').splitlines()
assert len(origdata)==len(newdata)
for i,(origline,line) in enumerate(zip(origdata,newdata)):
 if i<7:assert origline==line;continue
 cols=origline.split('\t');id=int(cols[0]);assert id in proto.Configs
 proto.Configs[id].DK=cols[12];cols[12]='';assert '\t'.join(cols)==line
raw=s.get(base+'/repository/files/'+up.quote(f,safe='')+'/raw',params={'ref':ref,'lfs':'true'},timeout=25)
raw.raise_for_status()
print('source bytes',len(raw.content))
assert hashlib.sha256(raw.content).hexdigest().encode() in git('show',ref+':'+f)
oldpb=pb.CActvMonsterMonopolyMonster.FromString(raw.content)
print('other fields identical',proto==oldpb)
assert proto==oldpb
mdp=fp.with_name('AllTableDataMd5.txt')
newmd=hashlib.md5(by).hexdigest()
old=git('show',ref+':'+mdp.relative_to(repo).as_posix())
m=re.search(rb'ActvMonsterMonopolyMonster\.bytes : ([0-9a-f]{32})',old)
assert m and newmd.encode() in (out/'ProtoGen'/mdp.name).read_bytes()
mdp.write_bytes(old[:m.start(1)]+newmd.encode()+old[m.end(1):])
fp.write_bytes(by)
local('add','--',f,mdp.relative_to(repo).as_posix())
sha=hashlib.sha256(by).hexdigest()
assert sha.encode() in git('show',':'+f)
Path('oid').write_text(sha)
for p in scope['modify']:
 if p.endswith('Path_Role.asset'):
  s=(repo/p).read_text(encoding='utf8')
  keys=re.findall(r'^    - (DK_\S+)\s*$',s,re.M)
  vals=re.findall(r'^    - key: (DK_\S+)\s*$',s,re.M)
  print('role pairs',len(keys),len(vals));assert keys==vals and len(keys)>0
assert set(local('diff','--cached','--name-only').splitlines())==set(scope['delete']+scope['modify']+[f,mdp.relative_to(repo).as_posix()])
print(local('diff','--cached','--shortstat'))

