已修复 !6136 的唯一审查项。未结算旧报价最多保留 32 条，已结算报价不参与淘汰。

提交 `3c04b869269` 已正常推送，远端 `dev_small_random_wheel` 与本地 SHA 一致。未合并 MR。

`GameServer` 和 `GameServer.Hotfix` 编译均为 0 错误。四套测试 **154/154 全绿**，含 2 条新增专项测试。相对 `2d170e18c47`，客户端、配置、协议和 `.bytes` 均无变动。[验证记录](sandbox:/C:/X3Export/small-wheel-pf-fix-20261202/verified.txt)