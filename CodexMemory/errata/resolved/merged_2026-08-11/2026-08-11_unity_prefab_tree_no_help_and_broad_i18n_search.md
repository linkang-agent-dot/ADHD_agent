# unity_prefab_tree 无 help 参数且配置检索扫到大体量 i18n

- 日期：2026-08-11
- 任务：纪念卡 Prefab / 配置预研
- 现象：把 `--help` 传给 `unity_prefab_tree.py` 被当作文件路径并报错；同时在整个配置目录搜索 MemorialCard 关键词命中超长 i18n 行，输出被截断。
- 根因：未先打开脚本确认其参数接口；配置检索未先按文件名锁定 `MemorialCard__MemorialCard.tsv` 与等级表。
- 处理：直接读取脚本源确认能力；配置只读取精确 TSV 文件头与相关数据行。
- 状态：open

- 再犯 2026-08-13：apply_patch 修改 MemorialCard 表头时因空列制表符数量不一致校验失败

- 再犯 2026-11-10：猜测 ConstCfg__ConstCfg.tsv 在冻结提交不存在
