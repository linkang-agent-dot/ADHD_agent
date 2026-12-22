# remote_zip使用相对gamelab文件URL

- 日期：2026-11-17
- 现象：SS包索引调用remote_zip传完整https URL，被构造函数相对路径断言拒绝
- 根因：只读CLI参数声明未读RemoteZipFile构造函数约束
- 处理：改用已观察的/api/game-files/相对URL；不更改安全断言，后续复用遵守构造约束
- 状态：已修正
