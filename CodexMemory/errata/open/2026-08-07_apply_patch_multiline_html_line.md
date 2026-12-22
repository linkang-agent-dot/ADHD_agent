# apply_patch 中单行 HTML 含裸换行导致 hunk 失败

- 日期：2026-08-07
- 场景：向纪念卡 Demo 添加 GM 调试面板和多行命令帮助。
- 现象：新增的一行 HTML 文本内部直接出现多行内容，后续行没有补丁前缀 `+`，`apply_patch` 报 `invalid hunk`。
- 原因：把 HTML 展示换行和 patch 文件行结构混在了一起。
- 修正：GM 帮助改用 `<br>` 或 `&#10;` 表达展示换行，保证每条补丁源码行都有合法前缀。
- 防复发：在单行压缩 HTML 中插入多行说明时，优先用 `<br>`，不要在 patch 的一条新增行内写裸换行。

- 再犯（由 2026-08-12_用Shell重定向创建HTML留档违反apply_patch约束.md 合并，2026-08-12）

- 再犯 2026-08-13：尝试用 @@ -4,0 +5,4 @@ 无上下文插入 Text TSV，工具把 hunk 头当上下文并失败

- 再犯 2026-08-13：用 JS 组装4行 TSV 补丁时仅首行带 +，后3行被解析为非法 hunk

- 再犯 2026-08-13：git apply --cached --unidiff-zero 报 corrupt patch at line 7

- 再犯 2026-08-21：把 git diff 的 @@ -old,+new @@ 原样转换给 apply_patch，校验将行号段误当上下文并失败。

- 再犯 2026-10-30：更新最终40铲文档时，第二个hunk只给旧长行前缀导致patch验证失败；未写入半成品

- 再犯 2026-11-16：apply_patch未写入，最后一处无关删除hunk排在更早源行后，校验失败

- 再犯 2026-11-16：同一轮LastZ补丁再次夹带前部print删除hunk在后部修改之后，apply_patch未写入
