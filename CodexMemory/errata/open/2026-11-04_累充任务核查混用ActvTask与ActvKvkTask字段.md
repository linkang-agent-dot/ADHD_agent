# 累充任务核查混用ActvTask与ActvKvkTask字段

- 日期：2026-11-04
- 现象：只读核查ContentID629/633时先看ActvKVKTask空结果，后对ActvTask误用Group表头导致ValueError；未形成验收结论
- 根因：按每日901任务表沿用字段，未按实际英文表头选列
- 处理：目标累充只读ActvTask__ActvTask.tsv的ContentID，核实629十档633四档并写证据；不改配置
- 状态：已修正

- 再犯 2026-11-12：ActvTask按KvkTask的Group字段取组，返回空列表
