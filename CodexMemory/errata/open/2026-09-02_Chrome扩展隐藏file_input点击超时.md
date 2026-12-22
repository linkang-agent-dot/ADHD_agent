# Chrome扩展隐藏file input点击超时

- 日期：2026-09-02
- 现象：GRFal页面直接点击input[type=file]在3秒CDP截止前未派发，上传未开始
- 根因：隐藏文件输入框的直接Playwright点击无法及时触发文件选择器
- 处理：改用可见的添加参考图入口触发filechooser，再setFiles绝对路径
- 状态：已修正

- 再犯 2026-09-02：GRFal候选downloadMedia在3秒selector截止前未执行
