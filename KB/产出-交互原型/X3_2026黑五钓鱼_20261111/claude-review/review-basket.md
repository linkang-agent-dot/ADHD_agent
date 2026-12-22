我没有改文件，也没有打开页面、运行 Unity 或操作桌面。下面的结论来自读代码，加上查看 `compare-idle.png`、`landing-ordinary.png`、`after-reel.png`（只看静帧）和 `results.json`。`after-idle.png` 没有单独打开，用的是 `compare-idle` 右半边。

## 结论：没发现 P0/P1，可以过

### 父层和坐标系（代码 + results.json）
- `app_v2.html:4`：`#basketProp` 放在 `#camera > #sceneProps` 里，和 `#scene`、`#motionLayer`、`#catchLayer` 在同一层，都会跟着 `camera()` 和 `shake()` 一起变换。
- 按 `basketLayout()`（`native.js:13`）推算：`size=min(182,169)=169`，`u≈0.660`。素材是方图，CSS 是 `object-fit:contain`，所以实际画出来是 169×169、水平居中。alpha 底边 `244u=161.08`，正好落在锚点 y=1000。热区左边 `-84.5+19u=-71.96`，宽 `218u=143.9`、高 `232u=153.2`，和 alpha bbox 一致。篮口 `1000-161.08+130u=924.74`，和 events 里的 mouth 值一致。
- 弹跳中心 `transform-origin: 50% 161.08px` 是可见底边，没错。鱼的起点 (565,445) 等于 `.scene-fish` 的 left500/top380 加 130 的一半，终点落在篮口中心，算对了。
- results.json 里，待机时锚点在屏幕上是 1092（含 92px 的 gmBar），离开钓按钮顶边 1144 还有 52px。入篓时 camera 是 1.03 加 y+38，锚点到 1140.8，但这时 `.gameLocked` 已经把 `#mainControls` 隐藏了，不会和按钮冲突。

### 热区（代码）
- 热区范围是 x402–546、y847–1000，和开钓按钮（x204–504、y1052 起）、图鉴入口（y720–815）、升级鱼竿（x≥606）都不重叠。
- `.gameLocked #basketTarget{pointer-events:none}`，所以钓鱼过程中点不到鱼篓。

### 避让收线盘（代码 + 截图）
- `native.css:68` 在 reel 显示时把 `#sceneProps` 设为 `visibility:hidden`。`after-reel.png` 里收线盘下面是干净的栏沿。`catchFish` 先关掉 reel，500ms 后才开始飞鱼，顺序没问题。
- 有子页面打开时 `#sceneProps{display:none}`，鱼篓也会隐藏。

### 临时层清理和重置边界（代码）
- `clearBasketEffects` 会清空 `#catchLayer` 和 `#basketFeedback`，并取消鱼篓和接触影上的动画。调用它的地方有 `showReward`、`resetScene`，而关奖励（`rewardClose`）、脱钩（`escapeFish`）、GM 重置最后都会走 `resetScene`。
- 非 idle 状态下 `openTab` 会被拦住，钓鱼中途没法切页，所以没有残留路径。
- 飞鱼的 `fill:forwards` 节点在 660ms 时会主动 `remove()`。

### 遮挡（截图 + 推断）
- `compare-idle.png`：鱼篓底边贴着船尾横木板的上沿，离腿、存钱罐、选鱼按钮、开钓按钮都有距离。
- `landing-ordinary.png`：鱼篓左下角离脚趾大约只有 0–5px，算贴边但没压到腿。

## P2 视觉意见（不阻塞）
1. **鱼会从篮子后面消失（只是推断，没有飞行中间帧的截图）。** `#catchLayer` 的 z-index 是 1，比 `#sceneProps` 的 2 低，所以鱼飞到离篮口约 86px 内的时候，会被整张不透明的鱼篓图挡住，包括后沿和提手。终点时鱼缩到 0.42 倍、透明度 0.15，影响不大，但看起来更像"飞到篮子后面"。如果想做成"掉进篮口"，可以把鱼放到鱼篓上面一层，靠缩小加淡出收尾。
2. **+N 没播完就被切掉（代码推断）。** `.groundedBasketPlus` 的 `rise` 动画是 0.7s，但落篮 440ms 后 `settle` 就进奖励页，`clearBasketEffects` 会把它清掉，实际只播了大约 63%。弹跳也是在 1100ms 那一刻被 cancel，正好卡在最后一帧，问题不大。可以考虑把 +N 动画缩到 0.44s 以内。
3. **+1 和提手叠在一起（截图）。** `landing-ordinary.png` 里 +1 压在提手上，字可以读，但边缘有点乱，可以往上移 10–15px。
4. **接触影是写死的数值（代码）。** `#basketShadow` 的 126×15 和 left -63 是固定写的，没有从 `basketLayout` 算出来。以后再改鱼篓大小的话，需要手动同步。
5. **风暴时 +N 会被压暗（推断）。** 传奇或风暴状态下，`#weather` 的 z-index 是 4，盖在 +N 上面，入篓期间 +N 会被调暗。

## 证据边界
- results.json 里的 `layout.hit` 已经等于 alpha bbox。你说的最终版热区还在刷新，那个版本我没看到，如果数值有变化，需要用新的 results 再核一次。
- 没有检查 legacy 回退路径，因为它在 `.motionReady` 关闭时不会显示鱼篓，用的是烘焙进背景的旧画面。