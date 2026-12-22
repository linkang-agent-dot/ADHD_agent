from helper import *
o=t.parent/'T0050'
branch='fix/C040-T0028-master'
cf='fix/C040-T0050-config'
ref='refs/heads/'+branch
cr='refs/heads/'+cf
prev='eb1c75d89c9fe019298d5b14345ee9a4854c8b8d'
files=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.PayGachaTier.cs','client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.PayGacha.cs']
cfg=['gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/i18n/Text__Text.tsv']
assert g('branch','--show-current')==branch and not g('diff','--cached','--name-only')
assert all(read(o/(k+'.exit'))=='0' for k in ['client','server','export','green'])
for f,lib in zip(files,['server/GameServer.Hotfix/bin/Debug/net8.0/GameServer.Hotfix.dll','bin/Debug/net8.0/GameMainLogic.dll']):
 assert (w/lib).stat().st_mtime>(w/f).stat().st_mtime
 print(lib,(w/lib).stat().st_mtime,(w/f).stat().st_mtime)
assert g('rev-parse','HEAD')==prev and g('ls-remote','origin',ref).split()[0]==prev
assert not g('ls-remote','origin',cr)
for i,f in enumerate(cfg):
 before=g('show','HEAD:'+f).splitlines()
 after=read(w/f).strip().splitlines()
 pos=1068 if i==0 else 66742
 old,new=before[pos].split(chr(9)),after[pos].split(chr(9))
 changed=[j for j,(u,v) in enumerate(zip(old,new)) if u!=v]
 print(f,len(old),len(new),changed)
 assert len(old)==len(new) and changed==([3,17,43] if i==0 else list(range(3,19)))
 assert g('diff','--numstat','--',f).split()[:2]==['1','1']
assert not g('diff','--name-only','origin/master','HEAD','--','gdconfig/tsv/ActvPayGacha__ActvPayGachaReward.tsv')
g('diff','--check','--',*files)
g('add','--',*files)
assert set(g('diff','--cached','--name-only').splitlines())==set(files)
tip=g('commit-tree',g('write-tree'),'-p',prev,'-m','X3NEW-C040 典藏返场入库失败仍占格并显示已得，主奖与补发整批扣发、重试幂等')
g('update-ref',ref,tip,prev)
print(g('log','-1','--oneline'),flush=True)
os.environ['GIT_INDEX_FILE']=str(o/'cfg.index')
g('read-tree',tip)
g('add','--',*cfg)
assert set(g('diff','--cached','--name-only').splitlines())==set(cfg)
ctip=g('commit-tree',g('write-tree'),'-p',tip,'-m','X3NEW-C040 106903 补 MailID=101109、ServerMergeShield=1，ActvDesc 及对应16语去掉「限定」')
g('update-ref',cr,ctip,'0'*40)
print(g('log','-1','--oneline',cr))
del os.environ['GIT_INDEX_FILE']
assert set(g('diff','--name-only',prev,cr).splitlines())==set(files+cfg)
(o/'diff.txt').write_text(g('diff','--stat',prev,cr)+'\n'+g('diff','--name-only',prev,cr),encoding='utf8')
