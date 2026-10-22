# 批量生成 Unity meta 的 apply_patch 拼接缺少换行

- 日期：2026-08-12
- 现象：用 JavaScript 动态拼多个 Add File patch 时，文件末尾与 *** End Patch 粘连，apply_patch 验证失败，未写入任何 meta。
- 根因：模板结尾换行在字符串替换后未保证 patch marker 独占最后一行。
- 处理：改为逐文件静态 apply_patch 或保证内容后显式追加换行，再验证全部 meta 存在且 GUID 唯一。
- 状态：已修正

- 再犯 2026-08-24：apply_patch报multiple operations target同一文件

- 再犯 2026-08-27：重写目录说明时在单个patch内对同一路径同时Delete File和Add File，校验失败
