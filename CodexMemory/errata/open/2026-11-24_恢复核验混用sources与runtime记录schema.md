# 恢复核验混用sources与runtime记录schema

- 日期：2026-11-24
- 现象：额外SHA校验读取runtime行的exists字段报KeyError
- 根因：sources行有exists而runtime行没有，未先查实际键
- 处理：先打印首项键核形状，runtime默认已存在，修正后61源文件与5126运行文件SHA核验通过
- 状态：已修正
