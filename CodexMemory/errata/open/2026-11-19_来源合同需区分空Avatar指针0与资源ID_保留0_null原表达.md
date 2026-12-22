# 来源合同需区分空Avatar指针0与资源ID，保留0/null原表达

- 日期：2026-11-19
- 现象：混合候选合同严格比对Easter原Avatar字段None与专家映射字符串0失败
- 根因：空PPtr的零值与派生记录null都表示无Avatar资产，不能当不同资产或虚构ID0
- 处理：只对0/null语义对齐为无资产，并分别保留原source和mapping表达；资产ID其余值仍严格比对，Transform层级模式不造Avatar
- 状态：已修正
