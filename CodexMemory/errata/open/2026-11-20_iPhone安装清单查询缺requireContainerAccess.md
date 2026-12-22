# iPhone安装清单查询缺requireContainerAccess

- 日期：2026-11-20
- 现象：iPhone16Pro iOS27.2.1，devicectl公开apps过滤WOS查询报CoreDeviceError5，Expected to find key requireContainerAccess
- 根因：本轮宿主CoreDevice解析设备apps数据失败，不能由此认定WOS未装
- 处理：保留原错误/failed任务回执，只报安装状态未核；无安装无启动，不升级Xcode或反复试，释放本人iPhone登记
- 状态：已记录
