# Unity Asset 路径做 Git 对象检查时漏加 client 前缀

- 日期：2026-08-20
- 现象：Path_Memory.asset 的 objPath 以 Assets/ 开头，直接用于 git cat-file HEAD:<path>，导致 97 条实际资源全部误报 missing
- 根因：混淆 Unity 项目根路径与 x3-project Git 仓库根路径，未先将 Assets/... 映射为 client/Assets/...
- 处理：所有 Git 对象存在性和 meta 检查先统一加 client/ 前缀；重新审计并以实际 Unity Resources.Load 交叉验证
- 状态：已修正

- 再犯 2026-08-26：直接查询client/Assets/Res/UI/DisplayKey/Path_Activity.asset时报路径不存在
