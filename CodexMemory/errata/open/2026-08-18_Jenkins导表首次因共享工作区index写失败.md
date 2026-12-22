# Jenkins导表首次因共享工作区index写失败

- 日期：2026-08-18
- 现象：X3导配置#2767在git reset --hard origin/dev阶段报fatal: Could not write new index file，未进入配置导表
- 根因：Jenkins共享客户端工作区索引被占用或不可写，属于构建机工作区瞬时故障，与本次TSV内容无关
- 处理：拉consoleText确认失败发生在导表前；保持提交不变直接重触发，#2768 SUCCESS。今后遇同报错先按基础设施瞬时故障重试，再判断配置
- 状态：已修正

- 再犯 2026-08-19：Jenkins #2802 在TSV schema gate PASS后，client_master执行git reset --hard时报 fatal: Could not write new index file

- 再犯 2026-08-19：MR合入dev后X3导配置#2810在git reset --hard时报fatal: index file smaller than expected
