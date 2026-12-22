# Google Sheets XLSX导出超时时保留既有登录态改用CSV

- 日期：2026-10-30
- 现象：P2 activity_special 在 Chrome 已登录，exportGsuite xlsx 连续两次10秒超时，CLI另有invalid_grant；不能据此称数据不存在或要求重新登录。
- 根因：大型多页签工作簿xlsx导出超过工具等待时限，与账号权限或数据存在性无关。
- 处理：使用受支持的 tab.content.exportGsuite csv 导出当前已确认页签，落盘完整原始CSV后按命名字段筛ID；用官方P2 registry定位缺失表。
- 状态：已修正
