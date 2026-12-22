# 自建只读查询runner的job参数误传中文

- 日期：2026-11-06
- 现象：query_growth_chest_history.py只接受ASCII字母数字下划线job，但调用传了中文名称被断言拦截，SQL未发出
- 根因：调用前虽读到校验却没有遵守job的参数取值约束
- 处理：改用ship_fragments作job，中文保留在SQL文件名和产出目录
- 状态：已修正
