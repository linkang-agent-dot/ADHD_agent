# 合并stage不携带原预滚header需沿冻结源引用读取

- 日期：2026-11-21
- 现象：16024只读预检查原预滚字段时在派生combined stage取header报KeyError，未apply
- 根因：派生stage只合records并保original_stages引用，原header仍在冻结原stage，不能把派生结构当原结构
- 处理：沿original_stages已冻结SHA回到精确原stage读预滚；旧新probe和请求仍严格比对，不补造header
- 状态：已修正
