# Reward固定数量MaxNum空值被错误断言为非确定奖励

- 日期：2026-11-04
- 现象：离线给量复算脚本把MaxNum必须等于MinNum作为断言，对本案标准固定奖励空MaxNum报错。
- 根因：未先读取真实Reward行与导表默认规则，遗漏空上限按下限输出的常见约定。
- 处理：先核原始Reward行及导表规则；固定DropType1/DropPara10000且MaxNum空或等于MinNum时按MinNum复算，保留原行与导出bytes。
- 状态：已修正
