# Codex 落地报告｜X3 十日充值签到 · 藏宝图航线

2026-12-11。第 2 轮返工已完成自验，待 Claude 独立复验。当天点亮后显示「今日已前进」「今日已完成，明天继续」，同日再买不加进度并给原生提示。跨日后无需重进即可恢复正常金额。最终提交 **cfd2a3e8bc39d41742e9225a03beb84e93e59ebe**，[Draft MR !7083](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7083) 未合并。

- 隔离工作树 D:/X3Worktrees/checkin10-route-20261211（实际 E:/X3Worktrees/checkin10-route-20261211），目标 dev_festival，基线 18a1455277e6de093f00880f402202199e5a42bd。
- 本文简写 EV = E:/CodexEvidence/Checkin10_20261211/。最终实录 SID/NID 4510，QA 14649007，签到实例 7717799161121734679。通过游戏原生协议和控件实测，不走真实扣款，不开 Unity 窗口，不部署活动。
- 当前总片 D:/KB_录屏过程稿/checkin10_20261211/checkin10_r2_six_scenarios.mp4，同目录有 6 段最新单片和步骤 JSON。旧 r1 片子仅供对照。

## 1. 现状与复用

- 节日签到 101403、101407、101409 使用类型 14。新活动 101461 仍复用节日签到类型、ActivityItem、原生日切与领取。活动内容组 1461，子节点 146101–146110，奖励组 66591–66600。老签到、旧 902 累充和补签路径不变。
- 白名单复用节日累充 100657 的 333 个礼包 ID。以 PackPrice 的实付美分记账，默认阈值 5000 美分，且溢出默认不结转。
- 客户端复用 UIActvSevenLogin、原生顶部与 CTA、日格框和完成标记。藏宝图与船用已有资源，终点宝箱复用周年资源，立绘挂原生皮肤预览。
- 正式排期不自动启动。当前测试组合使用 101461 和黑五每日礼包 103015，共用活动组 168。

## 2. 改动清单

| 部位 | 当前实现 |
|---|---|
| 服务端 ActivityMeta.RechargeSign / GiftMeta.RechargeSign | 用成功发货和白名单过滤，按美分记桶。每 UTC 自然日只前进一天，未满保留，结转开关保留原行为。 |
| 服务端日期、重登与下行 | 真实 lastCompletedDay 和 carriedCents 仍只保存在 DB。在新活动的 ActivityItem.progressSubItems[0] 通过现有 UpdateSubActivityProgressNtf 下发当日标记，1 表示完成、0 表示清除。该项不是奖励，不标记 finished。日切、登录、重连均按服务端日期刷新，不改 protobuf 文件和字段号。 |
| Toast | 已在本日完成且后续合格礼包成功发货时走原生 PopTipsNtf。只对签到这一无参数 key 做本地化解析，不改变其他提示的字面文本逻辑。 |
| 客户端 | UIActvRechargeSign 用日态刷新金额、说明和进度条。不改页布局；当天满格，跨日恢复实际金额；领取和前往仍由待领奖状态决定。 |
| 配置与语言 | 配置活动、十档奖励、旧协议号兼容、已有 DK 注册，Text 表新加 TodayDone、TodayContinue、TodayPurchaseToast。每键 16 语言，只新增 3 行。 |
| 测试 | RechargeSignRouteTests 增加客户端快照往返和 marker 不产生奖励测试。原六个策略与 BSON 回归继续通过。 |

## 3. 功能逐条取证

下表未特别标注的当前运行 Game 行号均来自 EV/63-r2-game4510.out.log；客户端指 EV/r2-live/capture-runtime.log。初版已验证且本轮未改规则的场景，列原始日志，不将新录屏当作缺失用例的证据。

| 规则 | 结论与可复查证据 |
|---|---|
| A1 白名单/反例 | 白名单 3735004/5 入账。历史同流程的非白名单 2023005 发货 ACK0 未进入桶，见 EV/30-native-robot-session.log 8828、9528、9558 行及 21-game4420.out.log 5966 行。 |
| A2 未满跨日与重登 | 场景 02 实机 $19.99 跨日保持。重登保持历史证据 EV/32-native-robot-session.log 162 行。 |
| A3 达标清桶 | 6297 行 stage=1、bucket=0，6296 行下行日态完成，客户端 67 行已收标记。 |
| A4 同日不计、溢出两态 | 6348 行第三笔 BuyGiftAck 成功，同一窗口 6315–6672 不新增该 QA 的 RechargeSign 入账。6346 行原生 Toast。默认不结转与开启后次日结转的历史实服对照见 EV/40-game4420-restart.out.log 5908、6318 行及 41-carry-expiry-evidence.json。 |
| A5 非连续 10 天 | 04 在 Day 1 后跨到下一 UTC 日，未购买，再到 Day 2 继续。场景 05 到 10/10，完整出货轨迹在 EV/63-r2-run.log 和 63-r2-game4510.out.log。 |
| A6 逐日领奖、重复拒绝、皮肤 | 6358 行 Day 1 ACK0。场景 05 的 11532 行皮肤 5304704 ×1 到账。重复领奖拒绝 1017003 见 EV/32-native-robot-session.log 16149 行。 |
| A7 CTA 与实际礼包页 | **交互和跳转已实机验证。** 可领时「领取」，领完切回「前往」，场景 06 真进入 UIActvSchedulePack 黑五每日礼包。当前 103015 是占位，103015 → 内容 3011 的礼包 800050–800054 均在 101461 的 333 项白名单里。正式节日页 ID 待产品拍板。客户端 115 行、EV/64-r2-a7-scope-proof.json 可复查。 |
| A8 停止计入、重启保持 | 历史同分支实服 EV/40-game4420-restart.out.log 4971、5386、5593 行证明重启恢复；EV/41-carry-expiry.log 到期后发货未再次入桶。此次未动边界。 |

## 4. 录屏和 B/D 实机验收

总片 D:/KB_录屏过程稿/checkin10_20261211/checkin10_r2_six_scenarios.mp4。六段真实客户端连续帧合成，左游戏、右步骤和 Game 行号。沿用稳定离屏 540×960 原生相机和 Canvas。段内未用 demo 或截图拼片，剪辑只发生在场景边界。导航段在 Day 1 领奖、首次跨日后录制，放在叙述的第六段，画面仍是 1/10。

| 场景 | 主片秒点 | 独立片时长 | 编码帧 / 原始帧 | 同时段 Game 行 |
|---|---:|---:|---:|---|

| 01-open | 0.00–6.53 | 6.53 s | 196 / 137 | 5954–5963 |

| 02-carry | 6.53–13.70 | 7.17 s | 215 / 150 | 5964–6255 |

| 03-complete | 13.70–21.87 | 8.17 s | 245 / 178 | 6256–6314 |

| 04-same-day | 21.87–35.10 | 13.23 s | 397 / 285 | 6315–6672 |

| 05-day10 | 35.10–45.47 | 10.37 s | 311 / 218 | 10859–11547 |

| 06-go | 45.47–50.13 | 4.67 s | 140 / 101 | 6674–6676 |

ffprobe 实测总片 50.13 秒，1504 帧，2000×1740、30/1 fps、H.264、yuv420p。所有单片同格式并通过 FFmpeg 完整解码。EV/r2-encoded/r2-video-receipt.json 含逐段原帧数、编码帧数、采样间隔和 ffprobe。EV/64-r2-six-scenes-contact-sheet.jpg 是逐段肉眼复核入口。

| 项 | 实机结果及证据 |
|---|---|
| B1 | 横幅、N/10、倒计时、皮肤立绘、可滚动, 底部进度和单主按钮均正常。新 01 实录和 r2-encoded/01-open-comparison.png；原生预览初证 r1-live/08-runtime-skin-preview.jpg。 |
| B2 | DAY 1–9、3/6/9 原生高亮、Day 10 宝箱及皮肤头像，领取后宝箱打开。新 01/05 和 r2-live/runtime-route-top.jpg。 |
| B3 | 小船、红航段、绿勾和自动定位继续有效。完成当日显示「今日已前进 / 今日已完成，明天继续」，同日再买有原生提示。无重进跨日后恢复 $0/$50、原说明和空进度条。新 03/04；EV/64-r2-b3-today-comparison.jpg 并排对照。 |
| B4 | Day 1 实际点节点，只显示该日两项完整奖励并能独立领取。Day 10 气泡皮肤 ×1，未铺表。新 04/05。 |
| B5 | 原生边框、CTA、主体资产、奖励和宝箱均没有灰块。没有更改现有 prefab 或注册新图。原生样式来源 EV/52-style-contract.md，现画面 EV/r2-encoded/03-complete-comparison.png、06-go-comparison.png。 |
| B6 | 新增三个 key 各 16 语种，不在 UI 文件写死中文，实机 en 的 Advanced today 和 Done for today. Continue tomorrow. 不裁切，无裸 key。EV/64-r2-b6-language-comparison.jpg，客户端 236、238 行。 |

D4 隐藏用户会话计划任务，参数 -batchmode 和 -force-d3d11，不加 -nographics。Unity 录制前台句柄为 0，不打开或聚焦 Editor，见 EV/63-r2-play-unity-command.json、63-r2-no-window.json。

## 5. 工程与 Draft MR

- **C1** 最终工作树正式 Unity 2022.3.61f1c1 batchmode。EV/65-r2-compile-final-unity.log 第 413 行脚本编译，第 1420 行成功退出。扫描 error CS=0 和 error RA=0。EV/63-r2-final-server-build.log 第 6080 行 0 错误，63-r2-final-server-tests.log 通过 7/7。
- **C2** EV/62-r2-export-receipt.json exit 0，62-r2-export.log 有 protoc、localization 与 MD5 成功记录。运行输入 16 个本地化文件核 MD5，核心配置未变，见 62-r2-runtime-config.json。未触发 Jenkins/jolt。
- **C3/C4** 提交 cfd2a3e8bc39d41742e9225a03beb84e93e59ebe 只推 feature/checkin10-route-20261211。[Draft !7083](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7083) 仍 opened、draft=true、merged_at=null。共享分支未推，主仓 HEAD 和既有 dirty 状态未动。暂存清单及统计 EV/65-r2-staged-stat.txt，远端读回 EV/65-r2-push-verify.json。不提交 ProtoGen、LFS 现地文件、临时 harness 或 HybridCLR 文件。

## 6. 产品待拍板

1. 正式节日礼包页 ID，现配置仍用可入账的 103015 测试占位。
2. 溢出默认是否开启。当前为 false，两态都有实服历史证据。
3. 正式 Day 10 私密皮肤。当前测试用 5304704。
4. Day 1–10 正式奖励数值。
5. 正式活动期次与排期。

## 7. 第 2 轮返工

- **B3** 旧版只按桶画底栏，收不到「今天已经推进」的事实。保留验收人的失败抽帧 overnight/acc_r2_frames/04-same-day_06.jpg，对应 EV/62-r2-before-repro.json。当前由服端在现有子进度下行写 1 或 0，客户端不按购买按钮或本地计时猜日态。
- 实机 04 的三点证据。首次完成的子进度下行见 Game 6296 行。第三笔成功出货 6348 行，服务端原生 Toast 6346 行、Unity 真正显示中文 552208 行（EV/63-r2-play-unity.log）。保持在同一页面 GM 跨日，6366 行回执、6603 行日态清除，客户端 104 行保持 stage=1/桶 0 并清掉 today。EV/64-r2-b3-today-comparison.jpg 同屏核对。
- **E1** 已把 A7、视频目录、时长、编解码和全部 B 状态写到正文第 3–5 节，第 6 节只保留五个产品待拍板项。独立复验尚待 Claude，工程和视频证据不是合并授权。

## 附录｜历史试验与复查入口

初版无头 Unity 启动受 Codex 进程环境影响，第 1 轮以隐藏用户会话恢复。同机空工程 EV/50-scheduled-unity.log 79、723 行，正式第 1 轮编译 EV/54-render-unity.log。旧录制在 640×480 和 540×960 间临时切换造成取证留白，最终改用固定 RenderTexture。初版和第 1 轮过程归档 EV/65-r2-report-before-rewrite.md，验收记录在本案 overnight，旧视频文件名包含 r1。复验按正文的 r2 日志、原帧和成片。
