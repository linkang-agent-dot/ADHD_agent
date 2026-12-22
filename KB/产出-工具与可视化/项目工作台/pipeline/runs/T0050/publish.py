from helper import *
o=t.parent/'T0050'
branch='fix/C040-T0028-master'
cf='fix/C040-T0050-config'
ref='refs/heads/'+branch
cr='refs/heads/'+cf
prev='eb1c75d89c9fe019298d5b14345ee9a4854c8b8d'
files=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.PayGachaTier.cs','client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.PayGacha.cs']
cfg=['gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/i18n/Text__Text.tsv']
assert g('rev-parse','HEAD').startswith('61378cf6c16') and g('rev-parse',cr).startswith('67ef9a05cf1')
assert g('rev-parse',cr+'~')==g('rev-parse',ref)
assert set(g('diff','--name-only',prev,cr).splitlines())==set(files+cfg)
assert read(w/'.git/hooks/pre-push').strip().endswith('git lfs pre-push "$@"')
assert g('ls-remote','origin',ref).split()[0]==prev and not g('ls-remote','origin',cr)
hook=f"{ref} {g('rev-parse',ref)} {ref} {prev}\n{cr} {g('rev-parse',cr)} {cr} {'0'*40}\n"
sp.run(['git','lfs','pre-push','origin',g('remote','get-url','origin')],cwd=w,input=hook.encode(),check=True)
g('-c','core.hooksPath=NUL','push','--atomic','origin',ref+':'+ref,cr+':'+cr)
for r in [ref,cr]:
 sha=g('rev-parse',r)
 assert g('ls-remote','origin',r).split()[0]==sha
 print('[PUSH-VERIFY]',r,sha)
