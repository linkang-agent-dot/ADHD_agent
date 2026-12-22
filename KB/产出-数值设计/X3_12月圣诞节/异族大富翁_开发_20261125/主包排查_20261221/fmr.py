from fbase import *
head=local('log','-1','--format=%H').strip()
assert head.startswith('e3cf0093c') and git('ls-remote','origin','refs/heads/'+branch).decode().split()[0]==head
ms=api('/merge_requests?state=opened&source_branch='+up.quote(branch,safe=''))
desc="""本次只提 MR，等下一次统一热更。仅涉及 GameServer.Hotfix 礼包逻辑和测试。

- 仅对链 914、首包 19454、永久持有 103001 的玩家，按现有客户端协议将第一档链内进度置为完成。客户端沿用已购/已领取样式。保持第二、三档原有前置校验。
- 不下发 19454 任何奖励，不改真实购买总数、支付流水、累计充值或已有各档计数。不追补已购玩家。新建、登录、重连和热重载均可处理，在线补齐时同步礼包。
- 5 个隔离逻辑用例通过。Unity Play Mode 使用客户端真实链配置和 UITieredPack.RefreshStaircasePackCache，输入隔离的模拟进度，验证未拥有、限时体验、永久持有、已购第一档、已购第二档和全购共六种状态。未连接改动后的 GameServer，未下单。
- 统一发布前请跑服务端测试并核验在线更新/重新登录、第一档不可重复下单、第二档正常购买后才能购买第三档、其他礼包不变。已补齐的档位进度会持久化，撤回代码不会自动清除此项进度，不可批量清零真实已购记录。"""
m=ms[0] if ms else api('/merge_requests',method='POST',data=dict(source_branch=branch,target_branch='master',title='X3NEW-圣诞返场：弗莱彻糖杖小红帽永久持有者跳过典藏首档',description=desc,remove_source_branch=True))
m=api('/merge_requests/'+str(m['iid']))
print(m['iid'],m['state'],m['target_branch'],m['sha'],m['detailed_merge_status'],m['merge_when_pipeline_succeeds'])
assert m['sha']==head and m['target_branch']=='master'
