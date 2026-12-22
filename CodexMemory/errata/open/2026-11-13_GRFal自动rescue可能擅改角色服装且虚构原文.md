# GRFal自动rescue可能擅改角色服装且虚构原文

- 日期：2026-11-13
- 现象：Seedance prompt审核失败后rescue建议新增sheer mesh bodysuit并声称替换原文不存在的裸露词
- 根因：后端自动改写未忠实保留输入且与角色服装不变约束冲突
- 处理：不采用自动rescue，不擅自重生；记录subject=prompt和无返片，交主对话决定受支持模型或参考素材调整
- 状态：已修正
