# 新表Config测试引用的client DLL缺少正式Cfg类型

- 日期：2026-11-25
- 现象：Config.Tests首次编译13个CS0246，全部为8张新配置生成行类
- 根因：待核：提供的新GameMainLogic.dll可能没纳入新表生成源
- 处理：按systematic-debugging核DLL类型及csc输入，已回根；不改API不造替身
- 状态：open
