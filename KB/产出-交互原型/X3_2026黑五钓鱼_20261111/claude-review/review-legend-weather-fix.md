# 传奇天气修复审查（只读、独立 Claude）

**结论：这次天气修复通过。没有 P0，也没有 P1。** 本次只审帧和源码。我没法播放 MP4，所以连续性只能依据你给的三竿抽帧和 results.json。我没有读 37MB 的 index.html，没有改任何文件，也没有控制电脑。

## 1. 天气是否还盖住鱼或 +1、人物是否还发灰：已解决
- **修前根因成立。** `before-native.css.txt` 里 `#weather` 用的是全屏 `linear-gradient(#06132877,#0b294b99)`，带 108° 的 `.rain` 和 0.14s 的锥形 `.speedRay`，层级 `z-index:4`。inspection.json 实测它的 opacity 是 1，层级 z4，高于 catchLayer 的 z1 和 sceneProps 的 z2。`before-ab-contact.jpg` 是同一帧关掉天气后的对比，人物的灰蓝罩色和白斜线都没了，这证明问题来自天气覆层，不是视频本身。
- **修后源码：**
  - `native.css:1`：`#weather` 改成 `background:transparent`；`.seaAccent` 位于 left 62%、top 35%，宽 35%、高 22%，径向渐变 alpha 约 0x1f 到 0x0d，带 2.4s 的 alternate 脉动（`@keyframes seaCurrent` 在 `native.css:4`）。
  - `native.css:57`：rareCurrent 也是透明。
  - `native.css:65`：`#weather{z-index:0}`。
  - 在 native.css 里搜 `rain`、`speedRay`、`rays`，已经没有任何残留。
  - `native.js:108` 只注入 `<div class="seaAccent">`。
- **修后帧：** `before-after-flight.jpg` 右侧、`cast3-reeling.png`、`q1-stormTrue-720-reel.png` 里，人物肤色正常，没有斜线也没有白纱。`weather-flow-contact.jpg` 三竿的 UI 鱼和落篓 +1 都清楚可见，没有被盖住。

## 2. 清除时机和层序：正确
- `catchFish`（`native.js:112`）在 `scene('catch')` 和 `playRodLift` 之前同步调用 `clearFishingWeather()`，所以起竿前天气已经清掉。`resetScene`（`native.js:100`）也会清。reward.js:31 在结算时再清一次，这是冗余的，无害。
- 天气只在 `bite` 的 delay 回调里设置，而且和 `beginReel` 在同一个回调里，reset 时 `clearTimers` 会把它取消。不存在天气在起竿后才被写回的竞态。
- 运行时证据：三竿都有 `weather removed before lift` 断言，fish_bounds 采样里 `weather:0`。

## 3. 结算和回归项：都保留了
- **普通 / 传奇 / NEW：**
  - 第 1 竿普通首获有 NEW；第 2 竿普通复获没有 NEW；第 3 竿传奇首获有 NEW，标题是「传奇收获」。
  - 布局和 `reward-static-v1/after.png` 的层级一致：标题、主卡、鱼币、目标奖（有才显示）、十连格子、「轻触继续」。
  - 375px 下的 `mobile-ten.png` 和 `mobile-legend-result.png` 正常。传奇单抽没有目标奖格，这和 `targetBonus=0` 一致，属于正常的条件显示。
- **背景暂停：** boundary-results.json 里各状态都是 `paused:true`，每竿也都有 `background video is frozen through result` 断言。
- **主卡缩向鱼篓：** 三竿的 card to basket 帧都显示主卡缩小并移向篓子。
- **关闭后恢复：** 每竿都有 close 恢复 idle 并能进入下一竿的断言，也有重复关闭不会重复发奖的断言。
- **单抽 / 五连 / 十连和目标奖：** x1、x5、x10 各 11 项，加上 8 项边界断言，共 41 项通过。只有 x10 真实达成目标时才出现 `targetBonus:3`。
- **结算时的整景暗化：** 这是已批准的 60% shade（有 `shade is sixty percent` 断言），不是这次用户拒绝的「整景发灰」，不算回归。
- **V7d：** 运行时 blob 的 sha256 `988e1000…` 等于原片，第 26 帧交接鱼的断言通过。三竿的起飞、落篓、结算时间和你给的数一致。

## 剩余 P2（都不影响这次通过）
1. **层序描述不准确，但实际效果没问题。** 在 `app_v2.html` 里，DOM 顺序是 `motionLayer → catchLayer → sceneProps → water → weather`。weather 和视频都是 z0，按 DOM 顺序 weather 会画在视频上面，而不是「视频在它前面」。好在 seaAccent 本来就应该叠在海面视频上才看得见，而且它仍然低于鱼（z1）、篮子（z2）和水花（z3）。建议把报告里的这句改正。我没读 index.html，所以无法确认最终构建产物的 DOM 顺序，只是推断它和 app_v2 一致。
2. **seaAccent 在帧里几乎看不出来。** 12% 左右的 alpha 放在深蓝海面上，cast3 收线帧和 storm 帧里基本看不见，所以传奇收线阶段在视觉上已经没有天气区分。品质感现在主要靠咬钩预警、拉力和镜头。这正好满足「不发灰、无斜线」的要求，但如果后面要更强的传奇氛围，应该在局部海面上加强，不能回到全屏覆层。
3. **传奇咬钩横幅里有 125° 的红色斜条纹**（`native.css:59` `.rarityWarning` 的 repeating-linear-gradient）。它只是 130px 高的横幅，色调暗红，不是白色，并且在 `beginReel` 时随 phaseFX 一起清空，所以不属于这次投诉的全屏白斜线。但这次交付的帧里没有截到传奇咬钩预警这一刻。如果用户对「斜线」的反感也包括这条横幅，建议补一张截图让用户确认。
4. **`escapeFish`（`native.js:170`）不清天气。** 脱钩后靠 600ms 后的 `resetScene` 才清。因为现在只剩透明的 seaAccent，影响可以忽略，修的话加一行 `clearFishingWeather()` 就行。
5. **reward.js:31 还在用 `innerHTML=''` 清天气。** 这和 `clearFishingWeather` 重复，可以统一成调用后者。

## 不计入这次的范围
- 已接受的源竿梢出顶，以及整页其它 17 项实机差异，都不算这次天气修复失败。
- 这次没有重测 Chrome Performance，不能说整页 60fps，也不能说已经和竞品一样。整页实机对齐验收还没做。