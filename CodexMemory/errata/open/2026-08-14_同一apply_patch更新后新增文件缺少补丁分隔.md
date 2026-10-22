# 同一apply_patch更新后新增文件缺少补丁分隔

- 日期：2026-08-14
- 现象：同时更新任务JSON并新增CG2任务时，Add File紧接在未闭合update hunk后导致invalid hunk
- 根因：在selection_status替换hunk末尾多写@@且未正确结束update文件段
- 处理：拆成两个apply_patch：先更新选中状态，再单独Add File新任务
- 状态：已修正
