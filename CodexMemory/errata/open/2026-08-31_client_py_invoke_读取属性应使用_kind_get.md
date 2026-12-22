# client.py invoke 读取属性应使用 kind get

- 日期：2026-08-31
- 现象：传 --kind property 被 argparse 拒绝，合法值只有 get/set/call/index
- 根因：把成员类型 property 误当作 invoke 的 kind 枚举值
- 处理：读取静态属性统一用 --kind get
- 状态：已修正
