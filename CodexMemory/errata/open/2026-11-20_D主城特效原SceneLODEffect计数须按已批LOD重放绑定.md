# D主城特效原SceneLODEffect计数须按已批LOD重放绑定

- 日期：2026-11-20
- 现象：D批40006/40007/40010的missingScripts为1，原请求明确SceneLODEffect和expectedManualLODCount=1
- 根因：将无SceneLODEffect样本的missingScripts=0写为整批约束，忽略已批手工重放原LOD证据
- 处理：仅在原请求脚本列表精确SceneLODEffect、缺失数等于原LOD数且重放数等于源LOD条数时接受；默认城体missing仍为0，非空未知脚本不放行
- 状态：已修正
