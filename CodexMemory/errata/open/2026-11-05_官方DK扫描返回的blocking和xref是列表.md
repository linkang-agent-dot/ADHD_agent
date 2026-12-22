# 官方DK扫描返回的blocking和xref是列表

- 日期：2026-11-05
- 现象：修前后对照脚本把blocking列表与数字0比较导致断言失败；未修改WT
- 根因：未先核scan返回schema，将摘要列表当计数
- 处理：读取官方scan docstring和返回定义，用not blocking判空、len计数，重新审计通过
- 状态：已修正
