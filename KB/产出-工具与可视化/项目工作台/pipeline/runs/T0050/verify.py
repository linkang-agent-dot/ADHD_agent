from helper import *
o=t.parent/'T0050'
branch='fix/C040-T0028-master'
cf='fix/C040-T0050-config'
ref='refs/heads/'+branch
cr='refs/heads/'+cf
prev='eb1c75d89c9fe019298d5b14345ee9a4854c8b8d'
files=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.PayGachaTier.cs','client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.PayGacha.cs']
cfg=['gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/i18n/Text__Text.tsv']
assert g('rev-parse','HEAD').startswith('61378cf6c16')
for f in cfg:
 target=w/f
 raw=target.read_bytes()
 assert raw.replace(b'\r\n',b'\n')==sp.check_output(['git','show',cr+':'+f],cwd=w).replace(b'\r\n',b'\n')
 old=sp.check_output(['git','show','HEAD:'+f],cwd=w)
 if b'\r\n' in raw:old=old.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
 assert raw==target.read_bytes()
 target.write_bytes(old)
assert not g('diff','--name-only','HEAD','--',*files,*cfg)
for r in [ref,cr]:
 assert g('rev-parse',r)==g('ls-remote','origin',r).split()[0]
 print('[PUSH-VERIFY]',r,g('rev-parse',r))
print('reward',g('rev-parse','origin/master:gdconfig/tsv/ActvPayGacha__ActvPayGachaReward.tsv'),g('rev-parse',cr+':gdconfig/tsv/ActvPayGacha__ActvPayGachaReward.tsv'))
from helper import *
sys.path.insert(0,str(p.parents[1]/'方法论/tools'))
import winreg
key='GITLAB_TAP4FUN_TOKEN'
if not os.getenv(key):os.environ[key]=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),key)[0]
import gitlab_mr as gl,datetime as dt,concurrent.futures as cf
base=gl.API+'/projects/2859/merge_requests'
get=lambda s:gl._req('GET',base+s)
mr=get('/7930')
print(mr['state'],mr['sha'],mr['source_branch'],mr['web_url'],(mr.get('head_pipeline') or {}).get('web_url'),flush=True)


root=base.split('/merge_requests')[0]
now=dt.datetime.now(dt.timezone.utc)
for n in [7930,7947,7929]:
 j=get('/'+str(n));print(n,j['state'],j['draft'],j['target_branch'],j['sha'],(j.get('head_pipeline') or {}).get('web_url'),(j.get('head_pipeline') or {}).get('status'))
