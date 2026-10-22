# Unity MCP eval读取数组元素缺少重载类型会失败

- 日期：2026-08-27
- 现象：用eval调用CustomParameters.GetValue(0)出现AmbiguousMatch，Item[0]又被当作不存在成员
- 根因：eval链无法为重载方法提供argTypes且数组没有Item属性
- 处理：改用invoke steps并显式传argTypes=[System.Int32]读取数组元素
- 状态：已修正
