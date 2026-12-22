# 原捕获请求bundle相对路径须按原生输入original-bundles解析

- 日期：2026-11-20
- 现象：SS脚本恢复校验把capture_request的213303.unity3d相对名当当前工作目录文件，发生FileNotFoundError。
- 根因：旧批请求是绝对路径，本批工作端请求是相对文件名，资源实际在冻结原生输入original-bundles。
- 处理：先查冻结输入目录，确认original-bundles/213303.unity3d存在；绝对路径保持原意，相对路径按该明确输入根解析，校验不越界并核原root SHA。
- 状态：已修正

- 再犯 2026-11-21：15011 R2来源预检132帧及媒体校验已走完，最后只读断言O.read_bytes()==original失败。
