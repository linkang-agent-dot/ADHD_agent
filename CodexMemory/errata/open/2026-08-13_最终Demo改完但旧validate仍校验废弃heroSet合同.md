# 最终Demo改完但旧validate仍校验废弃heroSet合同

- 日期：2026-08-13
- 现象：提交前运行 validate.js 报8项失败，包括缺 heroSet、project-reuse leaked、旧图片切换正则等
- 根因：结构合同已多轮覆盖，但验证器停留在旧版需求且 HANDOFF 曾标为禁止使用，未随最终路线重新对齐
- 处理：提交前重写为当前合同：关键DOM/资源/JS语法/自包含构建/英雄套装入口合并/第一层不弹套装/hidden规则
- 状态：已修正

- 再犯 2026-08-17：把 project.py validate 的必填参数 --root 误写成 --project，校验命令退出 1
