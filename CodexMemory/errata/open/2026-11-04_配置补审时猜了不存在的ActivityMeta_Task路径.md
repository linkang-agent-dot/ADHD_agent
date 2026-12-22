# 配置补审时猜了不存在的ActivityMeta.Task路径

- 日期：2026-11-04
- 现象：rg带入不存在的ActivityMeta.Task.cs导致单项查询报os error2
- 根因：未先按文件名核实部分定义文件是否存在
- 处理：改用git grep冻结ref与已确认文件，后续先ls-tree/rg-files再查内容
- 状态：已修正
