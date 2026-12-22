# FindByFullPath扩展命名空间漏引TFW_UI

- 日期：2026-08-12
- 任务：编译柳柳纪念卡HTTP MCP点击探针
- 现象：CS0117 GameObject不包含FindByFullPath
- 根因：只引入TFW，漏了现有UIMemorialCard使用的TFW.UI扩展命名空间
- 处理：补using TFW.UI后重编译
- 状态：open
- 强制新建理由：true

- 再犯（由 2026-08-12_FindByFullPath被误当静态GameObject方法.md 合并，2026-08-12）
