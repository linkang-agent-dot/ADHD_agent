# iGame已登记只读categories接口实际404

- 日期：2026-11-02
- 现象：官方路由表的GET /game_info/categories生产调用返回404，basic和custom正常
- 根因：通用平台路由登记不保证X3生产网关实现
- 处理：保留404事实，不猜类别路径；curTask只读状态仍标未核
- 状态：已修正

- 再犯 2026-11-20：按现行igame-routes.json发现的GET /game_info/categories查询，生产webgw-cn返回404。

- 再犯 2026-11-23：路由表记载GET /ark/game_info/categories但prod返回404
