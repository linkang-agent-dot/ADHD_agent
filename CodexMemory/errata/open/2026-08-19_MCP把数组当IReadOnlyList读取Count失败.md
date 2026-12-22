# MCP把数组当IReadOnlyList读取Count失败

- 日期：2026-08-19
- 现象：mGroupCfg.PackList运行时是System.Int32[]，链式读取Count报MissingMember
- 根因：生成配置接口声明IReadOnlyList，但反序列化运行时对象为数组；反射按实际类型查成员，数组只有Length没有Count属性
- 处理：数组配置字段在MCP运行时一律读取Length，界面条目数另用LoopScrollRect.totalCount交叉验证
- 状态：已修正

- 再犯 2026-08-20：读取CHeroSkin.AdvanceCost.Count时反射器报System.Int32[].Count不存在。
