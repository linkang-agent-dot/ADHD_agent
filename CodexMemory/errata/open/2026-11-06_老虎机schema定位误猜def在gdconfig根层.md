# 老虎机schema定位误猜def在gdconfig根层

- 日期：2026-11-06
- 现象：Get-Content找不到gdconfig/def/actvslotmachine_def.py
- 根因：沿用经验省略Tools/table_exporter层，未先验证路径
- 处理：rg按文件名确认实际在gdconfig/Tools/table_exporter/def，后续只使用核实路径
- 状态：已修正
