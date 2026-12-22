# 日期类datetime按模块datetime.datetime调用导致归档中断

- 日期：2026-11-21
- 现象：SS10源预检和队列登记已成功，更新接管入口时AttributeError datetime.datetime，入口尚未写入
- 根因：from datetime import datetime导入类，却在新增入口格式化时使用模块调用写法
- 处理：只续写未完成的入口，统一datetime.now；不重复入队、不重复预检或发布
- 状态：已修正
