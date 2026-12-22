# rg通配符路径再次用于UIActvKvkTask

- 日期：2026-11-12
- 现象：rg路径带UIActvKvkTask*报Windows错误123
- 根因：拼接同名前缀时未使用-g文件过滤，且一次旧DisplayKey路径猜测再次不存在
- 处理：后续仅用rg --files -g定位并读取精确路径，不传路径通配符
- 状态：已修正
