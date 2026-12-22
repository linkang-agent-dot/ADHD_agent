# 媒体worker轮询输出在GBK终端打印Unicode替代符失败

- 日期：2026-11-19
- 现象：check-task响应已保存，但print时GBK无法编码U+FFFD退出1
- 根因：子进程输出编码与capture的UTF8解码不一致且外层终端GBK
- 处理：后续subprocess显式PYTHONIOENCODING=utf-8，打印JSON采用ensure_ascii=True；已有后端ID不重新提交
- 状态：已修正

- 再犯 2026-11-19：check-task捕获后print含替代符时GBK编码失败
