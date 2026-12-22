from work import *
import hashlib,io
from PIL import Image
ref='6374ca81'
assert wg('rev-parse','HEAD').startswith(b'1aefb40b') and not wg('status','--porcelain')
token=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
res=requests.get('https://git.tap4fun.com/api/v4/projects/2859/repository/files/'+quote(I,safe='')+'/raw',params=dict(ref=ref,lfs='true'),headers={'PRIVATE-TOKEN':token},timeout=45)
data=res.content
print(res.status_code,len(data),flush=True)
ptr=wg('show',ref+':'+I)
assert hashlib.sha256(data).hexdigest().encode() in ptr and len(data)==1120535
im=Image.open(io.BytesIO(data));print(im.size,im.mode);im.verify()
(Path(__file__).parent/'Preview40.png').write_bytes(data)
env=os.environ.copy()
wg('sparse-checkout','add',*['/'+f for f in paths])
patch=wg('diff','--binary',ref+'^',ref,'--',*paths)
for opt in (['--check'],[]):
 sp.run(['git','apply','--index','--whitespace=nowarn',*opt],input=patch,cwd=wt,env=env,check=True)
for f in paths:
 assert wg('show',':'+f)==wg('show',ref+':'+f)
print(wg('diff','--cached','--stat').decode())
wg('commit','-m','X3NEW-补齐家具套装预览40的Display、Path与原图资源')
print(wg('log','-1','--oneline').decode())

