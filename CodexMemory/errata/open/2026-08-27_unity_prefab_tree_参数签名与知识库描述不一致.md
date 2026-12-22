# unity_prefab_tree 参数签名与知识库描述不一致

- 日期：2026-08-27
- 现象：按 GUI KB 写法传 prefab + 节点名 + 深度，脚本把第二参数直接转 int 并报 ValueError
- 根因：当前 C:\ADHD_agent\scripts\unity_prefab_tree.py 仅接受 prefab + maxdepth，知识库中的节点过滤参数属于另一版工具
- 处理：改用 prefab + 数字深度打印，再用输出或 YAML 定点检索节点
- 状态：已修正

- 再犯 2026-11-03：恢复后将GiftMeta路径误写到Scripts/Meta，另误以为第3包已有README。均只读失败未改文件。

- 再犯 2026-11-03：读取GitLab prefab并保存到D盘隔离参考目录时，被GUI_SOP门禁判为修改界面，未执行。

- 再犯 2026-11-20：SS原生媒体自验交付后Stop要求GUI布局验收ledger，但本窗没有改网页或任何GUI控件布局交互

- 再犯 2026-11-24：挂GUI inspection前对全部references做relative_to项目根，遇到仓外审查报告路径ValueError
