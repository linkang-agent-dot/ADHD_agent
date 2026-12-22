# AWM verify须在冻结输入目录执行

- 日期：2026-11-20
- 现象：verify从C:/Users/linkang执行扫描到DingTalk不可读目录，stdout空导致JSON解码失败；未把失败当matches。
- 根因：AWM verify默认当前目录为比对工作区，收集器没有设置任务原输入cwd。
- 处理：verify指定cwd为注册的不可变native_inputs/id，仅比对该目录；同时保留stderr并先核退出码再解析。
- 状态：已修正

- 再犯 2026-11-20：SS第三批freeze实时查旧006原生/编码任务返回404，但原passed状态/verify matches/卸载与原帧完整留存；新0201之后任务可查
