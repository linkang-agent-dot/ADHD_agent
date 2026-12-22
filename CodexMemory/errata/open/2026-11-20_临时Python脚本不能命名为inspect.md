# 临时Python脚本不能命名为inspect

- 日期：2026-11-20
- 现象：提交前断言失败输出中出现临时inspect.py的副作用打印，另对整个prefab断言不存在偏移误中无关节点；提交又遇稀疏add和项目日志格式门禁。
- 根因：helper覆盖标准库模块名、断言作用域过宽，git add未带sparse且commit未用X3NEW前缀。
- 处理：临时脚本改为inspect_prefab.py；只核已排查fileID的RectTransform；精确git add --sparse并用X3NEW提交；保留原生BetterOutline启用，不绕过组件禁用确认门。两commit与远端SHA均已核实。
- 状态：已修正
