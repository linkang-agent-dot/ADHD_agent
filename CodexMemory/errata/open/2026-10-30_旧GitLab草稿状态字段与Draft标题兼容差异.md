# 旧GitLab草稿状态字段与Draft标题兼容差异

- 日期：2026-10-30
- 现象：MR创建Draft前缀但work_in_progress=false且API没有draft字段，读取draft抛KeyError
- 根因：公司GitLab旧版本仅识别WIP前缀和work_in_progress字段，不能套新版API字段
- 处理：改WIP标题后GET核work_in_progress=true；描述PUT先成功，读取错误后只GET核验不重放变更
- 状态：已修正

- 再犯 2026-10-30：MR标题Draft但API work_in_progress=false，机器断言阻止了待验状态完成声明。

- 再犯 2026-10-31：MR4801以Draft前缀建立但API work_in_progress=false；另描述精确断言因API去除末尾换行失败，实际内容一致

- 再犯 2026-11-17：钓鱼5774标题加WIP后API仍返回draft=false和work_in_progress=false，不能据标题宣称阻止误合

- 再犯 2026-11-23：4078创建MR6088时标题WIP:但API的work_in_progress与draft均false，与旧12.10时代约定相反

- 再犯 2026-11-24：MR6135标题WIP但API draft和work_in_progress均false

- 再犯 2026-11-25：新建MR6206以WIP标题但API返回draft=false，尚未声称草稿成功即回读发现

- 再犯 2026-11-26：GitLab MR !6292 标题以 WIP: 开头但 API 回读 draft 与 work_in_progress 均为 false。
