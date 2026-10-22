# Unity窗口截图坐标直接用于SetCursorPos发生偏移

- 日期：2026-08-20
- 现象：按gdigrab截图内坐标点击底部英雄按钮却点到游戏场景
- 根因：gdigrab title截图原点是窗口客户区，而SetCursorPos使用桌面坐标，漏加Unity窗口Left/Top偏移
- 处理：先GetWindowRect取得窗口左上角，再用screen=(window origin + screenshot-local)换算点击
- 状态：已修正
