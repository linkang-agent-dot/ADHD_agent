from fbase import *
m=api('/merge_requests/7916')
assert m['state']=='opened' and m['sha'].startswith('e3cf0093c')
msg="""### Unity 补充验证
在共享 Unity 编辑器 Play Mode 读取 CChainPack 914，调用原生 UITieredPack.RefreshStaircasePackCache 和 RefreshPackageView。使用隔离的礼包数据和本次跳档方法，结束恢复原玩家引用。读取实际三档组件的已购买标记、亮态和锁态。

|状态|第1档|第2档|第3档|
|---|---|---|---|
|未持有 / 限时|可买|锁定|锁定|
|永久持有 / 已购首档|已购买|可买|锁定|
|已完成前两档|已购买|已购买|可买|
|全部购买|已购买|已购买|已购买|

界面会显示“已购买”，跳档未产生订单，也不会发首档奖励。未用真实账号支付，未连分支服务端。"""
if '### Unity 补充验证' not in m['description']:
 m=api('/merge_requests/7916',method='PUT',data={'description':m['description']+'\n\n'+msg})
print(m['state'],m['target_branch'],m['sha'],m.get('merge_when_pipeline_succeeds'))
