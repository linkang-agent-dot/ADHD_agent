# AWM录屏受worker三路镜像上限阻塞

- 日期：2026-11-19
- 现象：OnePlus已合法登记且原LA108前台正常，record start返回HTTP409 too many mirror sessions on worker mac13 max3，无新recording ID或MP4
- 根因：设备ready不代表worker镜像容量可用，截图任务不占同一镜像通道
- 处理：先只读核帮助和录制列表，不关闭或takeover其他会话；保留征战之王新屏，不把截图拼片冒充连续实拍；独立推进源动图网页补齐，待容量释放再续录
- 状态：open

- 再犯 2026-11-20：N101编码提交上传快照后返回no-eligible-worker HTTP409，未生成作业号

- 再犯 2026-11-20：X6871的自有SS工具卡在Android兼容确认；已确认是本作业自有工具，点按被max3镜像HTTP409拒绝。
