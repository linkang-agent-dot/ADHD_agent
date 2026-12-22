# “服务器查询”契约发现：等待具体入口

在已核范围内尚未定位可直接查询远航赛实体的通道；**这不表示平台绝对没有此功能**。缺少用户所指菜单/URL，读取授权已明确，不需重新申请。

已核范围：

- 本机32模块路由，重点toolbox、infoSearch、playerManage、menu及自定义接入。
- X3生产接口管理207条，3页100+100+7，207个interfaceId唯一；自定义功能23条；GM模板253条。
- 官方当前prod HTML、主bundle `index.bbbb5aa0.js`、runtime、vendor及GM update/config/common相关懒加载脚本。HTML确认API_HOST为webgw-cn。
- 主bundle抽到216条静态path/title；当前范围有服务器管理/玩家查询/日志/GM，没有定位到“服务器查询”或通用表达式调用契约。没有仅凭旧32模块索引判不存在。
- 旧`GET /ark/game/menus`实返404，当前前端也仍引用此路径；没有猜替代接口。

本轮网络行为只有官方静态代码读取及配置元数据GET：**玩家业务状态查询0次、新GM0次、审批0次、6994/6995轮询0次、客服消息0次**。未使用浏览器、CDP或Playwright，未改业务数据。

另一agent已核对只读字段/DBSlave链，本轮未把源码getter当成已打通的外部通道。下一步拿到用户具体入口后，核准确endpoint、参数与handler，再由root统一执行两名玩家的最小投影；不再猜路径或全站扫描。

覆盖与原件见`coverage.json`、`frontend_manifest.json`、207接口三页、自定义定义与GM模板文件；机器结论为`conclusion.json`。
