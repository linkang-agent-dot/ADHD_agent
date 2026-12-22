from resources import *
for t,ref in zip(targets,['7d3f5ce3256','32d813029f2']):
 w=wt(t)
 assert git('rev-parse',ref)==s.check_output(['git','-C',w,'rev-parse','HEAD'])
 assert not s.check_output(['git','-C',w,'status','--porcelain'])
 v=git('show',ref+':'+gacha).decode()
 for a,b in [('            SnapshotOwnPopupItems();\n',''),('ExcludeOwnPopupItems(mPendingEndowItems)','mPendingEndowItems'),('        private readonly HashSet<int> mOwnPopupItemIds = new();\n','')]:
  assert v.count(a)==1
  v=v.replace(a,b)
 v=v[:v.index('        // 发抽奖请求前记下')]+v[v.index('        // 「英雄美酒'):]
 assert 'OwnPopupItem' not in v and 'TryPopRewardTips(items)' in v
 (w/gacha).write_bytes(v.encode())
 run(w,'diff','--check')
 run(w,'diff','--shortstat')
assert (wt('dev')/gacha).read_bytes()==(wt('master')/gacha).read_bytes()
