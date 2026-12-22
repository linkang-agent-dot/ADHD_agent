# 超哥双倍券 UI 本地验收

目标：验证超哥已合入的改动确实在现有 Unity + 本地服运行，区分数量比较生效、文案接线问题与发布状态。

## 结论与下一步

- MR6017 的原量比较确实运行：传奇信物 **划线 x11 → 绿色 x22**，阅历 **划线 x14,000 → 绿色 x28,000**。钻石 x10,000、VIP 与金币维持普通数量，没有 ×2 或原量划线。原量和购买区不重叠。
- **顶部新增说明未接线**：实际配置 103741.ActvDesc 是 `TXT_ActvOnline_ActvDesc_103741`，`UIHelper.SetActivityBaseInfo` 使用这个字段；6014 修改的 `TXT_GiftCoupon_ShopDesc_3740` 不被该页面描述绑定。本地 Getter 已能读到新 ShopDesc，页面仍显示旧描述；冻结目标提交的 ActvOnline 原文也仍是旧句。不能用“翻译已有”代替“页面生效”。证据 `runtime-text-binding.json`、`target-config-bindings.json`。
- 新规则第三条已在真实 EN/RU 规则窗显示：仅带 ×2 的道具，展示数是普通礼包 2 倍后的最终数量，不再翻一次。俄语正文完整容纳。
- RU 既有 Viewed「刚才的礼包」红条文字分成三行，压到限购/购买区域；不是本轮数量代码新增的节点，但界面整体不能报无问题。数量对比本身可读。
- 主线程下一步：决定修复现有 ActvDesc 真正绑定文案/或切换绑定，并处理 RU Viewed 标签适配，再做对应最小验证。不重复我们未推送的候选，不从本次本地验证推断 DLC 已发布。

## 实际加载与范围

使用唯一现有 `C:/x3-project/client` Editor、21891/6401 桥；分支仍 `local/df-20261118`。仅临时同步 MR6017 源提交 `b0b1c9d60c360bfe838bc662c3d1b730d2cb471e` 的 `UIActvGiftCouponShop.cs`，文件 SHA256 `bbf7b2495c853e40fcffcc01c17d194ce65d721fa0677fd1620648519d5009a8`。未载入我们的 `1b91881` 候选；未改 prefab、奖励、价格、支付链路或磁盘 i18n。

必要编译成功，109.04 秒，`hasErrors=false`；随后实际程序集 describe 出现 `GetDisplayNum`、`GetOriginalRewardNum`、`OrigCountOffsetY`、`DoubledAmountColor`。首次编译与进 Play 的域重载均有延迟，未通过重启/电脑控制绕过。

当前 GameBoot 原来绑定既有账号，先备份 UUID 与账号/语言 PlayerPrefs，再以全新 UUID 创建 **QA 32850 / 本地 3080**。通过真实「创建新角色」按钮，服务端/客户端跳引导并升至 30 级。活动实例 `7709428948091797504` 原本开放，使用现役 `UIHelper.OpenGiftCouponShop(2810006)` 路由定位原礼包，不伪造活动 ID、奖励或购买状态。选择定位通过 `SetPendingOriginalPack/ApplyPendingToActiveShop`。

两条目标 LC 在 CN/EN/RU 当前加载内存中备份后临时替换；不写脏 i18n bytes。该措施只能验证本地目标文本，不能证明线上 DLC。一次手动 OnShown 刷新与重开异步状态相撞，产生 TargetInvocationException；之后使用现役 active-shop 定位 API，未修改游戏代码兜底。

主线程收敛本轮范围：未执行完整现金/金砖购买回归、已购状态、额外小屏分辨率或长录屏。现有 1080×1920 GameView 截图是真实运行帧，不是演示图。页面无券状态与真实类别/档位定位已观察。

## 截图

全部位于 `D:/CodexEvidence/X3_Coupon_Chaoge_Unity_20261122/`，不写 E：

- `cn_shop.png`：数量对比首图，中文旧描述，不能当顶部新说明的证据。
- `en_target_lc.png`：英文数量区与旧描述；文件名记录临时 LC 预览流程，不代表描述成功绑定。
- `en_rule_stable.png`：英文最终规则，稳定窗口。
- `ru_rule.png`：俄语最终规则，稳定窗口。
- `ru_legendary_actual.png`：俄语传奇信物 11→22 与 Viewed 长字溢出。
- `cn_actual.png`：引导遮挡的早期帧，**非验收截图**。

## 恢复与证据入口

Play 退出前已按 before 快照恢复 CN/EN/RU 两条 LC、原中文、备份的账号/语言 PlayerPrefs、运行态 GameBoot UUID。动态编译器把 `EditorApplication.ExitPlaymode` 误判为退出 Editor，安全检查未关闭；改用 DebugUtils 公开 `isPlaying=false` 退出 Play。

`restore_ui.py --apply` 已精确恢复源文件 SHA256 `8b730f6bca859bb28d78f663bbeaa82d8815aa7bc8c6b84b464a650f6fb93fcc`，git 状态干净。44 个既有 tracked dirty 的逐文件 SHA 均未变。恢复重编 54.97 秒、零错误；**最终旧程序集/Editor 状态回读见 `restore-receipt.json`，以该回执为准**。

独立台账 `chaoge-gui-evidence.json` 保存目标加载时的真实快照和 partial 状态：数量对比有证据，整体 GUI 因上述文本/俄语问题没有标完成。源恢复后台账仍记录被测目标 SHA，不拿恢复后的旧 SHA 冒充目标验证。

空间遵守本轮 2.0 GiB 启动 / 1.5 GiB 停止规则。同步时 C≈2.47 GiB，测试/恢复时最低观测约 2.25 GiB；只做单类必要编译，没有全客户端构建、新工程、下载或生产操作。
