# MR1183 配置探查：describe 短类型名无法解析

- 时间：2026-08-06
- 场景：查看礼包配置对象 `CPackCfg` 的字段。
- 错误：`client.py describe --type CPackCfg` 返回 `TypeAccessException: 无法解析类型`。
- 原因：Editor HTTP describe 需要可解析的完整类型名；生成配置类的命名空间/程序集不能靠短名猜。
- 绕道：先从真实实例读取 `GetType().FullName`，再用完整名 describe；同时保留实例方法的直接断言（本次 cfgID=2014001、可购买返回 0）。
- 防复发：未知配置类型先“实例 → GetType().FullName → describe”，不直接猜短类型名。
