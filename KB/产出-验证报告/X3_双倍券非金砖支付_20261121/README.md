# 双倍券非金砖支付：本地验证通过

用户关心：真机现金购买为什么失败，以及修复在本地真实请求链中是否生效。

根因：支付前的 PrepareGiftCouponReq 调用 CheckCanBuyGift，被公开环境下禁止未付费现金直发的守卫拦住，返回 1010010。旧版本本地实测同一礼包：非公开条件返回 0，公开现金条件返回 1010010。证据见 before_guard.json。

超哥的修复仅在预占阶段放行对应现金支付错误，发货、限购、扣券及防重保持。GitLab 本轮回读：dev !6001 和 master !6000 均已 merged；本窗口未创建、提交或合并 MR。

本地接入：local/df-20261118@58a3eb22553 上仅修改 server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs（未提交），内容与 !6001 的 71df60c4cdbd562b8d1ce6523e85047d4a4968eb 同文件一致。官方 Tools/start_local_server.bat skip-link build-only 成功：GameServer 2232 个既有风格警告、0 错误；MapServer 0 警告、0 错误，见 local_build.log。

本地 3080 / QA32847，使用真实 Unity 客户端协议、服务端事务和 MongoDB 存储，临时启用 IS_PUBLIC_VERSION=true 覆盖原故障条件，六项通过：

- 现金预占永久记录成功，不扣券、不发奖。
- 同一 requestID 重试不重复预占。
- 未付款 BuyGiftReq 被拒，券、金砖和已购态不变。
- 明确取消释放预约，不消费券，永久取消收据可回读。
- 原生 ReqBuyGiftCoupon 金砖购买：券 3→2，金砖 1000→801（价格 199），已购 0→1，57005 道具到账 240。
- 已结算凭证重放不再次扣券、扣金砖。

结果：local_acceptance.json（PASS）、runtime_calls.jsonl、对应 telnet JSON；服务端 game-3080.20261121.log 有 player=32847、order=Local:7710519272784527360 的结算记录。独立原源码回归 19/19 通过，见 results/regression.trx。

验后：公开开关恢复 false，QA32847 购买模式恢复现金 1；Center65/Game3080/Map3081 保持运行，Unity 留在 QA32847，测试券余2、测试金砖余801，3740001 本期已购。未清库、未删除日志、未改客户端源码；备份 168 个源/运行文件（约109MB）见 before_local_test/manifest.json。

运行文件注意：当前进程 cwd 是 GameServer/bin/Debug/net8.0，实际加载此处 Hotfix/Debug。官方构建先复制 Resource，再生成新 Hotfix，bin 下可能仍是旧 DLL；本轮将官方新构建三件套同步至实际加载目录后执行 ReloadGameServer，返回成功，并确认运行对象包含 CheckCanPrepareGiftCoupon。加载 DLL SHA256=822eef2c913e14979476b082c408e853e39c5872205a593db2d16dc2da267280。

边界：未执行手机 SDK/网页真实扣款与支付回调，也未交付连续录屏；本轮证明的是原故障条件下预占修复生效、未付费拦截保持及金砖发货回归。线上部署状态不由 MR merged 推断。

重测：verify_mr.py 可独立回归 MR 原源码；local_acceptance.py 是本次 QA32847 一次性现场脚本，已购状态使其不能原样重复。接手先读 local_acceptance.json，使用新的未购礼包或新 QA 角色，并同步检查热预约与 Common.GiftCouponPackReceipts 永久终态。
