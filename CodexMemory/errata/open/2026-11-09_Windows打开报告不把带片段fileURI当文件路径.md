# Windows打开报告不把带片段fileURI当文件路径

- 日期：2026-11-09
- 现象：Start-Process传入编码后的file URI加#exchange-cost报系统找不到指定文件；PS非终止错误后仍输出打开提示。
- 根因：把带锚点的URL当FilePath交系统文件打开流程；没有对启动命令设置ErrorAction Stop。
- 处理：改用已经验证的原生HTML绝对路径，Start-Process加ErrorAction Stop；实际打开命令成功后才回报。
- 状态：已修正
