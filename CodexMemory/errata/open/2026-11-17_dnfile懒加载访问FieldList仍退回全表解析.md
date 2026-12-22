# dnfile懒加载访问FieldList仍退回全表解析

- 日期：2026-11-17
- 现象：clr_lazy_load=True后访问FieldList或Constant.Parent仍触发full_loader，延迟复发
- 根因：dnfile base.py明确跨表属性统一升级加载全部表；只开lazy参数不足
- 处理：直接读struct.FieldList_Index和Parent_CodedIndex，按ECMA335 HasConstant tag解索引，避免跨表代理
- 状态：已修正
