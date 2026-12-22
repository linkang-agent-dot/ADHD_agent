# 临时QA登录的PlayerPrefs备份漏掉AccountGuard角色记录

- 日期：2026-11-03
- 现象：实机临时账号登录会改写7个AccountGuard键，原8键登录备份未覆盖。
- 根因：只追登录凭证，没有追登录成功后的RememberDeviceRole落盘副作用。
- 处理：本轮4项原角色身份按登录前真实弹窗恢复；channel/env/inited无原始快照，不声称字节还原；后续临时账号前一并备份7键及存在性。记录D:\X3SlotGuiAcceptance_20261103_R2\account_guard_restore_note.json。
- 状态：已修正
