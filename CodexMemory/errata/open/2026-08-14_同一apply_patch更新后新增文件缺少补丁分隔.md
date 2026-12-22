# 同一apply_patch更新后新增文件缺少补丁分隔

- 日期：2026-08-14
- 现象：同时更新任务JSON并新增CG2任务时，Add File紧接在未闭合update hunk后导致invalid hunk
- 根因：在selection_status替换hunk末尾多写@@且未正确结束update文件段
- 处理：拆成两个apply_patch：先更新选中状态，再单独Add File新任务
- 状态：已修正

- 再犯 2026-08-31：把 Path_Item 的 hunk 紧接在 Path_Activity hunk 后，apply_patch 在错误文件查找上下文并失败

- 再犯 2026-09-01：同时修改Display_Video和tableResInfo时，tableResInfo的DK行被写在Display_Video补丁段内，apply_patch校验失败

- 再犯 2026-11-17：整篇重写Markdown时将Delete File和Add File指向同一路径，补丁验证拒绝。

- 再犯 2026-11-20：LW回收请求10预检在16041旧diagnostic_probe.json缺失处停止，未apply

- 再犯 2026-11-26：R17辅助审计文件一次patch同时Delete/Add同路径，工具拒绝且未落盘
