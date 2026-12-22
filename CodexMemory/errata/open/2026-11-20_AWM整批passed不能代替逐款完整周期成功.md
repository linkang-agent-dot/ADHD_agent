# AWM整批passed不能代替逐款完整周期成功

- 日期：2026-11-20
- 现象：A组作业passed后误报4款录制成功，完整receipt实际只有16044/16054/16060三款captured=true，16083正式周期因缺材质失败。
- 根因：把最后一款START_NATIVE cycle当成功，未等逐款captured和cycle_done证据。
- 处理：已向用户更正为3；导出只接受逐款captured且capture_complete，整批passed与进入cycle均不计合格。
- 状态：已修正

- 再犯 2026-11-20：16256原生receipt captured=true且fit已完成，最终全帧最大485触边像素；导出在首款断言后同批4款无成品。压缩恢复后也曾未核存在便读未落盘U接触表。

- 再犯 2026-11-20：远端002作业passed且尾部最后根captured，曾回报十根全部捕帧；逐根文件核查发现29200687未生成完整cycle，实际9根完整。
