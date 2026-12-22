# 按扩展类签名误判 StorageMeta 返回类型

- 日期：2026-08-28
- 现象：大富翁默认档 helper 按 int 编写，Unity 实际编译报 GetItemNumByID 返回 long，无法传入 int。
- 根因：只查到 StorageEx.GetItemNumByID(int 返回值) 就推断 StorageMeta 同名方法签名，没有以调用点的实际编译类型为准。
- 处理：helper 参数改为 long，并以 Editor.log 的新鲜 CS1503 作为修正依据；后续同名方法跨类型必须 describe 或编译验证。
- 状态：已修正
