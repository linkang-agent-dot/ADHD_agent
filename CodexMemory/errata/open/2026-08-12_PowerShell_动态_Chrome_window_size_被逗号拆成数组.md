# PowerShell 动态 Chrome window-size 被逗号拆成数组

- 日期：2026-08-12
- 任务：批量导出 D1-D7 分享图
- 现象：Chrome 报 Invalid --window-size specification ignored，输出退回默认尺寸
- 根因：命令中 --window-size=1080,$height 被 PowerShell 将逗号表达式拆分
- 处理：先构造完整字符串 $window="--window-size=1080,$height" 再作为单个参数传入
- 状态：已修正

- 再犯 2026-08-26：构造像素坐标数组时 @(.Width-1,.Height-1) 被解析为对象数组减法并报 op_Subtraction
