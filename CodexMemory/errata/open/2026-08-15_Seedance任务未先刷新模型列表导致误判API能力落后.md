# Seedance任务未先刷新模型列表导致误判API能力落后

- 日期：2026-08-15
- 任务：诊断个人火山方舟API与即梦视频生成差距
- 现象：本地配置继续使用Seedance 2.0 mini，并把即梦的新模式当作API未开放；实际GET /models已返回doubao-seedance-2-5-260628，支持VideoEditing、VideoExtension、MultimodalToVideo。
- 根因：沿用7月旧配置和旧能力记忆，未在任务开始时读取当前模型列表，也没有区分模型能力、产品层Agent能力和本地wrapper已实现能力。
- 处理：以后Seedance任务开工先GET /models核对版本与task_type；诊断时分三层对比模型/API、即梦产品编排、本地wrapper。
- 状态：已修正

- 再犯 2026-08-15：API 2.0 mini虽完成4个商品模块并拼成30秒，但用户判定整体不行，要求回到即梦

- 再犯 2026-08-15：用户指出 Seedance 2.0 同样支持参考视频
