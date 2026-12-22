# 资产分页glob误收HTTP回执导致缺少items

- 日期：2026-11-17
- 现象：生成资产索引时wos_models_p*.json同时匹配p1.json.receipt.json，读取items报KeyError。
- 根因：分页文件和HTTP回执共用前缀且都以json结尾，未排除回执文件。
- 处理：统一目录枚举函数排除.receipt.json并验证分页items形状，重新生成并核对覆盖数量。
- 状态：已修正

- 再犯 2026-11-17：诊断读取catalog_p*.json时包含catalog_p1.json.receipt.json，因无items报错

- 再犯 2026-11-20：用38作为文件名glob枚举源目录，把大量帧图与bundle一并输出导致截断
