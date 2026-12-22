---
name: reference_x3_recording_flow_pitfalls
description: X3 共享 Unity 实机连续录屏的流程坑：切语言重载主界面、购买后 VIP 弹窗、HUD 图标位置会变、合成爆内存
metadata:
  node_type: memory
  type: reference
  originSessionId: c054217e-131b-4aa3-8e4e-8f13780c658d
  modified: 2026-11-23T06:07:32.272Z
---

2026-11-09 录 3735 封包验收时连续踩坑，重录了 3 次。

- **切语言会重载回主界面**：`UISettingLanguage.ChangeLanguageAsync` 切完后所有窗口都关了。要看另一种语言下的界面，得等回到 UIMain，再从入口重新进；运行时注入（标题、Tag 等）也要重新注一次。
- **购买可能触发 VIP 升级提示**：`UIVipLevelUp` 上只有「前往查看」一个按钮（关提示并打开 UIVipMain），点空白不会关。真实流程是点「前往查看」→ 再点 VIP 页左下返回。VIP 没升级时就不会弹。
- **主界面 HUD 图标位置会变**：购买或活动变化后，Left_list/Entrance 会重排。别用写死的坐标，按 sprite 名定位（例：`hud_hero`），脚本在 `D:\X3Rec3735_20261109\scripts\hud.py`。
- **每步点击前先核对最上层窗口**：不对就停（`guard.py`），否则后面的点击会打到别的界面。录屏还在跑时可以分多次调用脚本，步骤时间点存文件（`recstep.py`）。
- **测试号登录会弹引导和通行证小游戏**（UINpcDialogue、UIQuarantineDialog，是别人的在途功能）：跳过对话，或者 Hide 掉，不要去玩。
- **合成分屏成片曾经爆内存**：面板图片流和录屏在同一个 overlay 里合，ffmpeg 会囤帧，吃到 12.5GB，把全机拖卡。`x3_review_rec.compose` 已改成两步（先把面板编码成视频，再叠加）。
- **用户说过「都过了合成个啥」**：验收通过后不必再合成成片，保留原始录屏就够。

相关：[[workflow_x3_shared_client_temp_record]] [[feedback_leader_no_hands_on]]

## 11-10 多倍券受控录屏新增坑（linkang-53）
- **x3_game_rec.start 会挤断驱动的 unity_bridge 长连接**（WinError 10053）→ 驱动每次 execute 新建连接再关（`D:\X3Coupon3740_Claude_20261110\drv.py`）。
- **Editor 不在前台时 `EditorApplication.delayCall += isPlaying=true` 不触发**（日志无 playmode 行）→ 进 Play 用 DebugUtils `editor_reload.py start --project C:/x3-project/client --ready http`。
- **controlled_integration verify/restore 的 raw index SHA 恒变**（git status/Unity 刷 stat 缓存）：restore 写完原件后最后一步 verify 失败、不写 restored.json。判法=暂存区空 + `ls-files -s`==`ls-tree -r HEAD` + porcelain 字节==status_before.z + 保护文件 SHA 0 差 → 另写手工回执。
- **GM 开的 120 分钟活动会在录到一半时到期**（RemoveActivity）→ 所有礼包实例消失、CheckGiftCouponPurchase=10。长录前看剩余时间，不够就重开。
- **后台 Bash 在系统内存紧张且会话空闲时会被 Claude Code 回收**（录屏驱动被杀在第 6 步）→ 录屏驱动前台跑；被杀后不自行重启，报 leader 定。
- 原包点原价前必核「券标在 + 券≥1 + 新SKU CheckGiftCouponPurchase==0」，否则点击直接按原价买（11-09 Codex 误买 2810016）；金砖不够也会让券标消失。

- ☠11-12 截图截在界面淡入动画中间：`UIHelper.OpenChainPack` 打开阶梯礼包（UITieredPack）后只等 5s 就截，偶发标题和礼包柱整片不见、只剩背景视频，看着像「UI 被隐藏」。重开再截就正常了。判据：同一界面连拍两张对比；换视频后第一次打开要多等几秒。临时换视频或贴图只需 `AssetDatabase.ImportAsset(path, ForceUpdate)`，Play 中可以做（不碰 .cs）。视频正在播放时文件被锁，要先关掉界面再拷文件。

- 11-12 主仓升级 dev：本地服 GM 开跨服许愿池 `GMAddServerActivityByCfgId 105017` 回 errCode=10，要改走 Center：`x3_gm.py --csid 65 "!gm GMDeployAsArkByCfgId <cfg> <分钟> <服号>"`；本地服日志实际文件名带日期（`game-3080.20261112.log`）；bridge 里 `delayCall += EditorApplication.Exit` 不退出，要直接调 `Exit(0)`；切 dev 后 32448 的 df11 存档能直接登录。

## 11-13 福箱 !5543 叠加实机（linkang-d1）
- **共享 Unity 叠加别人代码时，另一会话一改 .cs 就会自动重编，Play 被踢掉**：录屏途中出现了 Play 退出加 CompileScripts，最近 10 分钟只有钓鱼文件被改过。开录前先确认对方停手；途中发现被踢就停下报 leader，不抢。
- **客户端 GM 单例 `GMDebug.GMDebug`（命名空间和类同名）用 DebugUtils eval 和 invoke-chain 都取不到 Instance** → 直接走本地服 telnet：`x3_gm.py --sid 3080 "!gm @<uid> additem <id> <n> 0"`（回 curCount 即成功）。
- **反射取窗口根节点**：`UIBase.GameObject` 是 protected，CoplayDev 的 execute_code 编译不过，改用 `typeof(UI.UIBase).GetProperty("GameObject",BF).GetValue(ui)`。
- **验证「点击区不挡按钮」要按屏幕坐标走 EventSystem 射线点最上层节点**，不要直调回调。驱动范例在 KB `产出-数据分析\X3_黑五福箱_点击卡顿_UITape_20261113\gui\rec_drv.py`（tap / center / state，用的是和 x3_game_rec 同一个 bridge）。
- **短动画中途点击（福箱开箱动画只有 1.6 秒）不能靠 bridge 定时**：bridge 往返约 1 秒，等点出去动画早就播完了（第一条录废了，还多开了一个箱子、误开了一次预览）。改成在 Unity 里挂一次性 `EditorApplication.update` 回调，检测到动画开始后按帧延时，在回调里直接发射线点击；动画时长也在回调里按帧计时。范例 `rec_drv.py` 的 `arm_tap_during_anim` / `arm_measure`。

## 11-17 俱乐部 QTE 多语实机（linkang-19）
- **x3_game_rec 没有声音**。要验嘴型、配音、混音，就并行跑 `x3_loopback_rec.py` 录系统声音再合成（见工具目录）。共享 Unity 的 Mute Audio 默认是 True，录前关掉，录完恢复。
- **bridge 里切语言**：`Cysharp.Threading.Tasks.UniTaskExtensions.Forget(UI.UIHelper.ChangeLanguageAsync("en",CancellationToken.None))`。写成 `.Forget()` 扩展调用会编译失败，而 call 只返回 None，驱动不报错就照样往下录，结果整条录成中文。驱动的 call 遇到 None 必须抛异常，切完要断言 `LocalizationMgr.CurrentLanguage` 已经是目标语种。
- 俱乐部 QTE 成片在 GameView 里嵌在边框中：星璃缩放 0.93、艾琳娜 0.92，各自位置不同。逐帧比对要先用 matchTemplate 标定。驱动、录制、核对脚本在 `KB\产出-本地化与美术\X3	月至尊层3QTE_20261110\多语嘴型_20261116\实机录屏_20261117\`（qte_drv / rec_hero / av_check）。
- ☠ **bridge（x3_actv_shot.call）编译失败只返回 None，不抛异常**。11-17 驱动调了不存在的 `WndMgr.Close<T>`（只有 `Hide<T>`），俱乐部页整场没关、没人发现，最后录出「切回 cn 但界面还是法语」，被 leader 当成疑似 BUG 来问。驱动的 call 必须在返回 None 时抛异常。切语言要照 `UISettingLanguage.ChangeLanguageAsync` 的完整流程：ChangeLanguageAsync → `UIHelper.BackToShowUIMain()` → Hide/Show UIMain。「回到主界面」不能只用 `UIMain!=null` 判断，因为 UIMain 一直压在下层。

- ☠11-17 B1 定案：驱动切语言必须走设置页同款 `UISettingLanguage` 私有静态 `ChangeLanguageAsync`（反射 Invoke + `UniTaskExtensions.Forget`），它会调 `CheckCurSelectLanguage` 重刷 UIRoot 下所有 TFWText（含缓存窗口）。只调 `UIHelper.ChangeLanguageAsync` 时，已创建过的窗口（TFWText 只在 Awake 翻译）会一直停在旧语言，看着像「界面没走翻译」的假 BUG。核文字可用 bridge 扫窗口下 activeInHierarchy 的 TFWText 是否含汉字（UIBase.RectTransform 是 protected，要反射取）。脚本＝`D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\B1核实_20261117\b1_check.py`。

- 11-17 老虎机 !5766 录屏踩的坑：①LoopVerticalScrollRect（排名奖励页等）设 verticalNormalizedPosition 不会滚，要反射调 `ScrollToCell(idx, speed)`；②`python -c` 里 C# 字符串写 `"\n"` 会被拆成真换行导致编译失败，C# 片段一律放进 .cs.txt 文件；③判断「中三」要读三个 Reel 的 Strip 里离中线最近的子节点的 sprite 名，三个一样就是中三，不要靠奖励数量猜；④mark 打点要放在动作之前，放在 sleep 之后的话面板会比画面晚几秒，后补要改 steps.json 再重新 compose；⑤录制器和驱动共用 bridge，偶尔报 WinError 10053，驱动的 ex 要包一层重试（注意先存原函数，不然会递归）。范本脚本 `KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\老虎机正式数值_20261104\tools\run6_drive.py` 和 `run6_supp.py`。

- ☠11-23 集卡册续册：驱动用 GM 跳引导、连发几十个领奖请求、再直接 Show 目标窗口盖在最上层时，所有「获得道具」弹窗（UIItemReceive 走 WndMgr.Push 排队）都不会弹，会堵在队列里。之后用户手点领奖，弹窗排到第 69 位，看起来像「领奖没弹窗」的假 BUG。核查：反射读 `Logic.UIModule.sPendingEndowPopups`（Count+Items+Reason）。规避：造状态后跑 `clear-pending-popups.cs`（ClearPushes + 清 sPendingEndowPopups + Hide 获得类弹窗）再交现场，11-23 实测清后 pending=0，或在交接说明里写明。读队列片段=`D:\X3PrestigeMerge_Handbook_20261120\selftest-1123\tools\inspect-pending-popups.cs`（已归档 KB 续册 自测_20261123\tools）。
- ☠11-23 补充（真根因）：新号还在开场检疫小游戏（QuarantineFTE）里时，`GameApp.CompletedPlayerCreated=false`，WndMgr 的 push 出队条件 CheckShow 直接返回 false，所有获得弹窗都被扣住。用 open-festival 把检疫 HUD 藏起来，并不会结束开场。造号必须先等 `UIQuarantineGameHud.IsActive`，再 DispatchGM `gmquarantineskipall`，等到 `CompletedPlayerCreated=true` 后才造状态。只清队列是不够的（32866 清完仍不弹，32867 按此流程处理后正常）。
- ☠11-23 用户在现场边看边点时，不要整队清空待弹队列（clear-pending-popups）。32876 补卡时用户正好点了领奖，清队列把他那次的获得弹窗一起清掉了。清之前先读 sPendingEndowPopups 的 Reason，只清自己造状态产生的（card_gallary_item_reward / category_reward），保留 book_reward 和 recycle。
