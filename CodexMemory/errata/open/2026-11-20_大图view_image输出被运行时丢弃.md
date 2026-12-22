# 大图view_image输出被运行时丢弃

- 日期：2026-11-20
- 现象：1536x2048 PNG两次view_image均报session output limit图片丢弃，node sharp又被受限import拒绝
- 根因：原图数据超过显示通道上限且node运行时不支持sharp依赖内部package.json导入
- 处理：只生成用于目视的850px JPEG缩略预览再view_image，原始返图与交付PNG保持字节不变
- 状态：已修正

- 再犯 2026-11-20：view_image大PNG返回后functions转发图片被丢弃，未实际看到图

- 再犯 2026-11-20：本轮media-worker用functions转发原大PNG的view_image出现output limit discarded image；node_repl导入sharp又因package.json不受支持失败。
