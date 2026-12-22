# X3新增剧情CG只改Path未补DK白名单与Sprite导入

- 日期：2026-09-01
- 现象：Dialogue已引用新memory DK，但Unity剧情页仍显示上一张旧背景；日志提示DK未被配置表使用或导出到代码。
- 根因：只补了Path_Memory运行时映射，遗漏Display_Memory源登记与tableResInfo有效DK清单；新PNG还按普通Texture自动导入而非Sprite。
- 处理：补齐Display_Memory/Path_Memory/tableResInfo三层，统一改为Sprite且关闭mipmap；重新进Play分别点两段回忆截图验证。
- 状态：已修正

- 再犯 2026-12-08：R4 Hall 探针把动态 Sprite.Create 的空 sprite.name 判失败，改看 texture.name 后又把原生锁的 SpriteAtlas 名判作锁图缺失

- 再犯 2026-12-21：玫瑰三档开箱图白块，AssetDatabase有Sprite但ToDisplayKeyAssetPath为空
