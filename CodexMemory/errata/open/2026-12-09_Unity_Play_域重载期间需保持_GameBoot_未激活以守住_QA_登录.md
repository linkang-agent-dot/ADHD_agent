# Unity Play 域重载期间需保持 GameBoot 未激活以守住 QA 登录

- 日期：2026-12-09
- 现象：R13 复录时 CoPlay 等待超时，Play 自行用旧 FastLogin 32693 登录；旧号未执行 GM 或购买。
- 根因：首趟成功依靠 bridge 在游戏登录前二次清 FastLogin，慢域重载让旧启动值先被读取；只在 Edit 清一次不足。
- 处理：退出 Play 恢复 GameBoot 和偏好，保留失败记录。重试在内存设 GameBoot inactive 再进入 Play，待 Play 侧清键和账号校验后再激活。
- 状态：已修正

- 再犯 2026-12-09：R15-Fix1 实拍完成，退 Play 已发出，随后 Editor bridge 读回 FastLogin 偏好收到 TimeoutError
