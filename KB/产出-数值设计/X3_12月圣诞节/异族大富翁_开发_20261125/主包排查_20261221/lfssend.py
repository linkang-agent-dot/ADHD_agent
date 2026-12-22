from ml import *
import hashlib
oid=Path('oid').read_text().strip()
data=(repo/'client/Assets/Res/Config/ProtoGen/ActvMonsterMonopolyMonster.bytes').read_bytes()
assert hashlib.sha256(data).hexdigest()==oid
obj=dict(oid=oid,size=len(data))
lfs='https://'+u.hostname+u.path.removesuffix('.git')+'.git/info/lfs/objects/batch'
hdr={'Accept':'application/vnd.git-lfs+json','Content-Type':'application/vnd.git-lfs+json'}
def check(op):
 r=requests.post(lfs,auth=('oauth2',s.headers['PRIVATE-TOKEN']),headers=hdr,json={'operation':op,'transfers':['basic'],'objects':[obj]},timeout=15)
 print(op,r.status_code)
 if not r.ok:sys.exit(2)
 x=r.json()['objects'][0];assert x['oid']==oid and 'error' not in x
 return x.get('actions',{})
def action(act,method,**args):
 z=up.urlsplit(act['href']);assert z.scheme=='https' and z.hostname==u.hostname
 r=requests.request(method,act['href'],headers={k:v for k,v in act.get('header',{}).items() if k.lower()!='transfer-encoding'},timeout=20,**args)
 print(method,r.status_code)
 if not r.ok:
  import re
  print(list(act.get('header',{})),r.headers.get('content-type'),re.sub(r'https?://\S+|[a-zA-Z0-9_+.=-]{18,}', '***', r.text[:220]))
  sys.exit(2)
 return r
actions=check('upload')
if 'upload' in actions:action(actions['upload'],'PUT',data=data)
if 'verify' in actions:action(actions['verify'],'POST',json=obj)
assert action(check('download')['download'],'GET').content==data
print('LFS verified')

