# unity_prefab_tree误用--depth参数

- 日期：2026-08-12
- 任务：英雄至尊demo反查马戏抽奖Prefab节点树
- 现象：脚本把 --depth 当成整数解析并退出
- 根因：未先确认 unity_prefab_tree.py 只接受第二个位置参数
- 处理：改用 python unity_prefab_tree.py <prefab> 4；今后陌生脚本先看 -h 或源码参数定义
- 状态：已修正
