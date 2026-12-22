# P&S索引命名空间ID不能直接等同原CSV行ID

- 日期：2026-11-19
- 现象：夜班checkpoint用skin_id直接索引marchmodel.csv，索引值为march-3而原表是3，触发KeyError；同条命令又继续跑依赖台账的回报预览而报文件未生成。
- 根因：未把外显索引命名空间ID与原source_rows引用分开，且依赖命令未按上一项exit顺序阻断。
- 处理：以原source_rows的marchmodel.id绑定真实CSV行，不盲剥前缀；先检查checkpoint exit0和文件落盘，再独立调用hourly脚本。
- 状态：已修正
