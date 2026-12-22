# GUI样式新增partial未补inspection覆盖

- 日期：2026-11-13
- 现象：apply_patch新WebStyle partial/meta被GUI_SOP gate拦截，未落地
- 根因：已注册现有WebLayout但新文件未覆盖
- 处理：本次小样式同属WebLayout，合入现有已inspection的文件避免无必要扩文件；后续新partial先注册
- 状态：已修正

- 再犯 2026-11-16：仅对生成MP4抽帧并制作鱼竿鱼线风险检查图，被GUI_SOP以缺inspection阻断

- 再犯 2026-11-23：GUI_SOP拒绝包含sizeDelta的补丁，QA三文件未列入目标，零写入

- 再犯 2026-11-24：UI源码与localization audit脚本放同一apply_patch时GUI gate以audit脚本不在inspection中拒绝整包

- 再犯 2026-12-03：骰子私有 Shader 和运行时新组件未列入已验的 GUI inspection targets，apply_patch 被闸门拒写

- 再犯 2026-12-10：子任务独立inspection检查无缺项但GUI_SOP拒绝apply_patch

- 再犯 2026-12-16：apply_patch 被 GUI_SOP 拦截，当前会话缺失 GUI 验收记录
