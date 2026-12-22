# 重复沿用不存在的CSSharedHotfix Game Task目录

- 日期：2026-11-12
- 现象：查询任务配置接口时再次把CSSharedHotfix/Game/Task当根目录，rg报不存在
- 根因：沿用了未验证的模块路径，未按已知Common/Task路径查询
- 处理：改按真实Cfg生成文件与Common/Task定位；后续先核路径
- 状态：已修正

- 再犯 2026-11-25：M2查找活动入口时附加不存在CSSharedHotfix/Common/Activity目录，rg同时返回os error2

- 再犯 2026-11-25：只读核字段时rg不存在的CSSharedHotfix/Game/Task目录失败
