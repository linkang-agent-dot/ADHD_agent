---
name: reference_x3_exporter_int_eval_pitfall
description: X3导表器int字段填了「a|b|c」不报错，会被eval成按位或的非0值静默生效（ActvOnline.ForbidRestartOpen串列实例）
metadata:
  node_type: memory
  type: reference
  originSessionId: 8c7695d5-3def-4e42-a4ad-28e0b947310f
  modified: 2026-11-30T02:41:46.794Z
---

X3 导表器 `gdconfig/Tools/table_exporter/export_types/FieldTypes.py` 的 `Int.inputConvert`：先试 `float(data)`，失败后回落到 `int(eval(data))`。所以 int 列里填了 `210602|210604|…` 这种 `|` 分隔的礼包号，不会报错，`|` 被当成按位或，算出一个非 0 整数。

**实例（11-30 核实）**：ActvOnline 100594（尼罗之辉累充）和 100595（情人节累充）的 `ForbidRestartOpen` 列（int）都填了一串礼包号，属于串列。服务端 `ActivityMgr.InitSingleServerActivities` 和 `CrossActivityMgr` 只判断 `!= 0`，于是这两个累充在活动期间重启过的服不会自动重开。正确值是空：同类累充 ActvType 5 共 120 行，118 行为空，只有 103795 有意填 1。
- 100594 和 100595 都在 feature/nile-fixall-df-20261130 修了（11-30 e7 定）。全表扫过，int/bool 列里只有这两格带「|」。

**How to apply:** 审查宽表时，int/bool 列里出现 `|` 一律按串列处理，导表 exit0 不能证明这一格合法。可以用 `python -c` 扫一遍：按表头类型行找 int 列，再筛出含 `|` 的格。相关：[[reference_x3_actv_group_schedule]]、[[feedback_actvonline_column_by_header_name]]。
