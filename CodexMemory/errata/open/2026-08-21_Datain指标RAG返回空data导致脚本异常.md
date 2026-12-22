# Datain指标RAG返回空data导致脚本异常

- 日期：2026-08-21
- 现象：检索X3活动参与指标参考时 rag_search.py 在 resp.json().get(data).get(results) 触发 NoneType 异常
- 根因：RAG接口本次返回 data=null，脚本未对空data做兼容
- 处理：保留另一路成功的付费指标参考；活动实例查询改用已验证的 v1090.ods_user_activity 历史口径并先做字段抽样
- 状态：已修正

- 再犯 2026-11-16：身份仍是32693/3080，但Get UIActivityFishGame返回null；放宽IsActive判断不能解决窗口已销毁

- 再犯 2026-11-19：诊断同图记录时NoneType get失败
