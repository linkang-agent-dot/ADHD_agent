# 扩展Lua原生listing支持时误停自定义根函数

- 日期：2026-11-17
- 现象：lua_dis_slice新增原生格式后，LastWar自定义dis的top_level_aliases意外变空，函数范围切片仍正常
- 根因：新增首函数停止条件把自定义根function的0,0头也当成子函数开始
- 处理：仅在非零源码范围的顶层function处停止，并对自定义和原生两格式分别回归别名和切片
- 状态：已修正
