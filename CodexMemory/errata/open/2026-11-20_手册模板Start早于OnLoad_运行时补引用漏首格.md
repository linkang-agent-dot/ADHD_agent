# 手册模板Start早于OnLoad，运行时补引用漏首格

- 日期：2026-11-20
- 现象：两支静态绑定检查与编译0错，但Unity首格点击无详情；现场首模板listeners0，8克隆listeners1
- 根因：只证明TriggerListener字段非空，未考虑预加载实例Start已跑；第一格复用模板自身而非所有格都克隆
- 处理：推翻3行OnLoad修复，改手册嵌套prefab序列化引用，在实例化前绑定；双MR暂Draft后全9格实机复验
- 状态：待修正

- 再犯 2026-11-20：旧3行修复首格listeners0、8克隆listeners1；实机已推翻旧结论
