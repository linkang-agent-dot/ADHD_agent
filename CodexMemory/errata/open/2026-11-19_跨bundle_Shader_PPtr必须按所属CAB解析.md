# 跨bundle Shader PPtr必须按所属CAB解析

- 日期：2026-11-19
- 现象：Purple材质shader FileID3误按通用Shader缓存查PathID，出现KeyError
- 根因：m_FileID相对材质所属CAB，不能因同名shader资源就复用另一CAB对象表
- 处理：按材质CAB externals解析引用；原BaseMap与_UV1_ON通过材质精确字段保留，未核原shader表现单独标缺口
- 状态：已修正

- 再犯 2026-11-20：默认世界宿主原树审计遇KeyError，特效原根无此问题。

- 再犯 2026-11-21：只读诊断1052行时直接取source_original_object_closure报KeyError
