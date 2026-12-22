# X3 打包失败已修复：dev · publish_android_dlc_m4

- **失败**：job #193392（12-21 21:26，dev 打安卓 beta DLC）报「减包按需资源未由收集器分到 OnDemand：Fx_XmasHolyNight_Ship_Trail.prefab」
- **原因**：20:29 机器人合 master→dev 的提交 04299aa9f7f 把资源白名单 tableResInfo.txt 删了 23 行（圣夜号船尾特效、两套圣诞皮肤、女仆俱乐部互动视频 17 行 + xmas_special 图标 6 行）。白名单没有 → 打包收集器不收 → 按需包校验失败。master 上这 23 行都在，所以 master 的 DLC 是成功的。
- **解决**：把这 23 行原样补回 dev，MR !7933（CI 通过）已合入 dev，合并提交 0cb6fc64f7a。
- **下一步**：dev 重跑安卓 beta DLC 即可，维罗妮卡真机测试可以继续；xmas_special 那 6 个图标之前不显示也是同一原因。
- 以后打包失败由监控每 10 分钟自动发现、Codex 自动修，修完在本群通知原因和解决方案。
