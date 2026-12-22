# AWM输出收集误写目录名而非递归pattern

- 日期：2026-11-21
- 现象：原生10款passed但收集0文件，--output out只匹配目录不匹配文件
- 根因：未按CLI给出的build/logs/**范式填写递归收集模式，不是归档异步
- 处理：同一workspace no-sync仅补收out/**，不device不重录不encode；以后提交前断言output模式带/**
- 状态：已修正

- 再犯 2026-11-21：早先把no outputs暂判归档异步；后查日志collected0已定位是output pattern错误
