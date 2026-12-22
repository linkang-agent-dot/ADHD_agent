# Lua require模块被相邻CS调用误读成C#桥

- 日期：2026-11-17
- 现象：向用户称DarkWar LocalController为C#数据桥；完整反汇编实际是require SlgEngine.Common.LocalController，相邻CS.GameEntry是Localization
- 根因：只看字符串命中与邻近CS行，未读LOADK/CALL/SETTABUP完整链就定模块归属
- 处理：当场向用户更正，保留两源未定结论；native结构未发现LocalController不作源选择证据，后续追真正require模块文件
- 状态：已修正
