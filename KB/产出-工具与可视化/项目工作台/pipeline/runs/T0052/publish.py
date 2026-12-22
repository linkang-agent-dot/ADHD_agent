from base import *
import time
refs=['refs/heads/'+x for x in [br,cfbr]]
old=[g('rev-parse',r) for r in refs]
assert old[0].startswith('61378cf6') and old[1].startswith('67ef9a05')
assert not g('diff','--cached','--name-only')
assert g('branch','--show-current')==br
assert all((d/(x+'.exit')).read_text()=='0' for x in ['green','client','serial'])
log=(d/'serial.log').read_text(encoding='utf8')
assert all(t in log for t in ['protoc 编译成功','generate localization bytes success','MD5 values generated']) and not re.search(r'\bERROR\b',log)
dll=a/'bin/Debug/net8.0/GameMainLogic.dll'
print('dll/source',dll.stat().st_mtime,[(a/f).stat().st_mtime for f in [f1,f3]])
assert dll.stat().st_mtime>max((a/f).stat().st_mtime for f in [f1,f3])
def remote():return dict((r,h) for h,r in (l.split() for l in g('ls-remote','origin',*refs).splitlines()))
assert remote()==dict(zip(refs,old))
g('fetch','origin','master','dev_festival')
for branch in ['origin/master','origin/dev_festival']:
 for f,prefix in zip(files,['','10072161\t','','lc_minigame_get_collection_card\t']):
  def match(ref):return [l for l in g('show',ref+':'+f).splitlines() if l.startswith(prefix)]
  assert match(branch)==match('15aa421b'),(branch,f)
tips=old[:]
for i,f,msg in [(0,f1,'鉴藏册回收页必打 E/Unity，保留前三槽并跳过超出部分'),(1,f2,'限时抢购第 3 轮 10072161 顶栏错绑福箱钥匙，换航海罗盘 1057'),(0,f3,'鉴藏册开盒弹窗标题仍残留「获得海域藏品」，圣夜永冬单卡和多卡改用专属标题'),(1,ft,'鉴藏册开盒弹窗标题仍残留「获得海域藏品」，补「获得藏品」16 语')]:
 os.environ['GIT_INDEX_FILE']=str(d/'t52.index')
 prev=tips[i]
 g('read-tree',prev)
 src=sp.check_output(['git','show',prev+':'+f],cwd=a)
 data=(a/f).read_bytes().replace(b'\r\n',b'\n')
 if b'\r\n' in src:data=data.replace(b'\n',b'\r\n')
 if f==ft:assert data.startswith(src) and len(data.splitlines())==len(src.splitlines())+1
 if f==f2:assert data==re.sub(rb'(?m)^(10072161\t[^\n]*?)9820047',rb'\g<1>1057',src)
 blob=sp.check_output(['git','hash-object','-w','--stdin'],cwd=a,input=data).decode().strip()
 g('update-index','--cacheinfo','100644,'+blob+','+f)
 assert g('diff','--cached','--name-only',prev)==f
 print(g('diff','--cached','--numstat',prev))
 assert int(g('diff','--cached','--numstat',prev).split()[0])<20
 tips[i]=g('commit-tree',g('write-tree'),'-p',prev,'-m','X3NEW-C040 '+msg)
 print(g('log','-1','--oneline',tips[i]))
del os.environ['GIT_INDEX_FILE']
for i in range(2):print(g('diff','--stat',old[i],tips[i]))
(d/'tips.txt').write_text('\n'.join(tips))
assert (a/'.git/hooks/pre-push').read_text().strip().endswith('git lfs pre-push "$@"')
hook=''.join(f'{r} {tip} {r} {prev}\n' for r,tip,prev in zip(refs,tips,old))
sp.run(['git','lfs','pre-push','origin',g('remote','get-url','origin')],cwd=a,input=hook.encode(),check=True)
assert remote()==dict(zip(refs,old))
for r,tip,prev in zip(refs,tips,old):g('update-ref',r,tip,prev)
g('read-tree',tips[0])
g('-c','core.hooksPath=NUL','push','--atomic','origin',*[r+':'+r for r in refs])
assert remote()==dict(zip(refs,tips))
for r,tip in zip(refs,tips):print('[PUSH-VERIFY]',r,tip)
