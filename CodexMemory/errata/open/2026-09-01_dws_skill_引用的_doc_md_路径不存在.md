# dws skill 引用的 doc.md 路径不存在

- 日期：2026-09-01
- 现象：按 SKILL.md 相对路径读取 references/products/doc.md 报 Cannot find path
- 根因：本机 dws skill 包的参考文件布局与 SKILL.md 索引不一致，未先验证引用资源实际存在
- 处理：先用 rg --files 在 skill 根目录定位 doc 参考文件，再按真实路径读取
- 状态：已修正
