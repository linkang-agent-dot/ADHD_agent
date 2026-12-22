# 压测Robot游戏角色未验证TGS登记就交给用户OAP网页登录

- 日期：2026-11-06
- 现象：新号3001138在游戏Mongo及GM均正常、无领取记录，但用户按ID昵称网页登录OAP报10102。
- 根因：Robot未带unionRobot时用CLIENT_FLAG_STRESS_ROBOT直接构造游戏UID建号，未走正常TGS平台角色分配；Mongo角色存在不足以证明平台可登录。
- 处理：撤回该真人测试号，查固定部署SHA的LoginPlayerModule与ServerBoot建号分支留证；通过leader调度正常SDK/已注册平台空白角色，必须确认平台角色查询或OAP登录成功后才让用户付款。已停止让用户盲重试，保持退款测试环境不动。
- 状态：已修正
