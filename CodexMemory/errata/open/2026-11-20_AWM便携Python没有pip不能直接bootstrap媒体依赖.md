# AWM便携Python没有pip不能直接bootstrap媒体依赖

- 日期：2026-11-20
- 现象：SS编码job232750-4b87f4在node16因No module named pip退出1，尚无媒体产物
- 根因：仅探测PIL/numpy缺失，未探测pip，worker使用便携Python310
- 处理：本地按cp310/win_amd64下载官方wheel到E，随独立新输入携带，worker用标准库zip解到工作区_deps，不改全局Python，不重复跑同一失败bootstrap
- 状态：已修正

- 再犯 2026-11-20：交接脚本记录的022423 Python探针作业在当前协调器status/logs均404；未据此认定worker不可用。
