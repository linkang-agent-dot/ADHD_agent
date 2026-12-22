# 未验证 ActivityConst 路径就用于联合 rg

- 日期：2026-08-27
- 现象：搜索 ActivityWeeklyCard 常量时假设 Assets/Scripts/CSShared/Game/Const/ActivityConst.cs 存在，导致 rg 路径错误
- 根因：按目录印象拼路径，未先 rg --files 定位文件
- 处理：先 rg --files Assets/Scripts | rg 'ActivityConst.cs$'，再对真实路径搜索
- 状态：已修正

- 再犯 2026-11-09：ActivityConst.cs并不在推测的Game/Const目录，rg报告缺路径
