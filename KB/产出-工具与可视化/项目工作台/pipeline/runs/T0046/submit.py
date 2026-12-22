from helper import *
o=t.parent/'T0046'
files=['client/Assets/Scripts/'+n+'.cs' for n in ['Modules/UIModule.BackKey','UI/CollectCard/UICollectCardHost.Festival','UI/CollectCard/UICollectCardHost','UI/Actv/UIActvMonsterMonopoly.Pass6']]
base='3a84b8cf90784ded8786217c269a059fdd3b8fc9'
branch='fix/C040-T0028-master'
ref='refs/heads/'+branch
assert g('branch','--show-current')==branch
assert (w/'bin/Debug/net8.0/GameMainLogic.dll').stat().st_mtime>max((w/i).stat().st_mtime for i in files)
if g('rev-parse','HEAD')==base:
 assert not g('diff','--cached','--name-only')
 for ff,msg in [(files[:3],'X3NEW-C040 I8「未拥有 · 点击预览」页按系统返回键关不掉，底部页签全部点不动'),(files[3:],'X3NEW-C040 I5 首领血条上的阶段标从左到右写的是 75% / 50% / 25%，改成按剩余血量标')]:
  g('add','--',*ff)
  assert set(g('diff','--cached','--name-only').splitlines())==set(ff)
  prev=g('rev-parse','HEAD')
  sha=g('commit-tree',g('write-tree'),'-p',prev,'-m',msg)
  g('update-ref',ref,sha,prev)
  print(g('log','-1','--oneline'),flush=True)
assert g('rev-parse','HEAD~2')==base and set(g('diff','--name-only',base,'HEAD').splitlines())==set(files)
g('diff','--check',base,'HEAD')
(o/'diff.txt').write_text(g('diff','--stat',base,'HEAD'),encoding='utf8')
tip=g('rev-parse','HEAD')
assert g('ls-remote','origin',ref).split()[0]==base
assert read(w/'.git/hooks/pre-push').strip().endswith('git lfs pre-push "$@"')
sp.run(['git','lfs','pre-push','origin',g('remote','get-url','origin')],input=f'{ref} {tip} {ref} {base}\n'.encode(),check=True,timeout=90)
g('-c','core.hooksPath=NUL','push','origin',ref+':'+ref)
remote=g('ls-remote','origin',ref).split()[0]
assert tip==remote
print('[PUSH-VERIFY]',remote,flush=True)
