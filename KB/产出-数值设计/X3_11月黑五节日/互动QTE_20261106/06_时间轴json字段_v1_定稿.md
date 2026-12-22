# 互动 QTE 时间轴 json · 字段定稿 v1

> 2026-11-11 linkang-6c（代码线）定，给出片窗口（艾琳娜 / 星璃 = linkang-6a，阿米娜 = linkang-64）照此出文件。
> 代码真源：`client/Assets/Scripts/UI/Club/HeroClubQteTimeline.cs`（字段名 = json 键名，解析即校验，不合法整份不用、回退现役一遍播完）。
> 取代 `05_互动播放器方案_一条成片_v0.2.md` §① 里的 json 示例；与 v0.2 的差异见文末。

## 一句话
一条互动 = 一条不带人声的成片 mp4 + 一份 `_qte.json`。播放器播到每个 QTE 的 `stop` 就**定格**等玩家做手势，做对了从 `resume` 接着播。不操作就一直等，没有超时和失败分支。

## 三条硬规则（出片方最容易错的）
1. **所有时间都是成片时间（秒）**，不是「含等待的总时间」。定格期间成片不走，时间轴也不走。
2. **坐标是成片画面归一化坐标**：x 向右、y 向下，左上 (0,0)、右下 (1,1)。= 像素坐标 ÷ 成片宽高。
3. **滑动必须写 `dir`**（方向），箭头朝向和判定方向都只读它。方向 = **玩家手指划动的方向**，要和画面里的动作一致（例：衣服往下滑落 → `"down"`）。

## 完整示例
```json
{
  "version": 1,
  "video": "RoleF1047_104703_interact_intimate_qte.mp4",
  "duration": 30.0,
  "bgm": {"clip": "RoleF1047_104703_qte_bgm.ogg", "volume": 0.6, "duckTo": 0.71, "duckFade": 0.3, "fadeOut": 1.0},
  "amb": {"clip": "RoleF1047_104703_qte_amb.ogg", "volume": 0.3},
  "lines": [
    {"id": 1, "t": 1.0, "voice": "voice/{lang}/line_01.ogg", "text": "TXT_HeroClubQte_104703_L1", "dur": 4.3},
    {"id": 2, "t": 7.2, "voice": "voice/{lang}/line_02.ogg", "text": "TXT_HeroClubQte_104703_L2", "dur": 2.1}
  ],
  "replies": [
    {"t": 6.4, "text": "TXT_HeroClubQte_104703_R1", "dur": 2.0}
  ],
  "sfx": [
    {"t": 6.1, "clip": "sfx_clasp.ogg", "volume": 1.0}
  ],
  "qte": [
    {"id": 1, "kind": "tap",   "stop": 6.0,  "pos": [0.42, 0.33], "hint": "TXT_HeroClubQte_Hint_Tap",
     "onSuccess": {"sfx": "react_q1.ogg", "volume": 1.0}},
    {"id": 2, "kind": "swipe", "stop": 12.6, "pos": [0.55, 0.30], "dir": "down", "dist": 0.12},
    {"id": 3, "kind": "hold",  "stop": 20.5, "pos": [0.50, 0.58], "holdSec": 1.0}
  ],
  "preview": {"stopAtQte": 1}
}
```

## 字段表

### 顶层
| 键 | 必填 | 说明 |
|---|---|---|
| `version` | 是 | 固定 `1`。其它值整份不用。 |
| `video` | 是 | 成片文件名（与 json 同目录）。 |
| `duration` | 建议 | 成片时长（秒），用来校验停点没写到片尾之后。 |
| `bgm` / `amb` | 否 | 配乐 / 环境底噪，整条循环播；不写就不放。 |
| `lines` | 否 | 台词（语音 + 字幕）。 |
| `replies` | 否 | 玩家回应（只有文字）。 |
| `sfx` | 否 | 时间点音效。 |
| `qte` | 否 | QTE 列表，**按 `stop` 从小到大**，不能相等。没有 = 就是一条带字幕配音的线性片。 |
| `preview` | 否 | 预览小窗播到第几个 QTE 停住，默认第 1 个。 |

### `qte[]`
| 键 | 必填 | 默认 | 说明 |
|---|---|---|---|
| `id` | 否 | | 只是给人看的编号。 |
| `kind` | 是 | | `tap` 点击 / `hold` 长按 / `swipe` 按方向滑动。 |
| `stop` | 是 | | 停点（成片秒）。播到这里定格。**选画面最静的一帧**（配方页 §7 的「每 0.25s 帧间运动量最小」）。 |
| `resume` | 否 | = `stop` | 成功后从哪一秒接着播。一般不写。要跳过一段才写，被跳过那段里的台词 / 音效不会补放。 |
| `pos` | 否 | `[0.5, 0.5]` | 提示图标位置（归一化，x 右 y 下）。 |
| `dir` | swipe 必填 | | `up` / `down` / `left` / `right`，或角度数字字符串（度，`"0"` 向右、`"90"` 向上、逆时针，例 `"225"` = 左下）。 |
| `dist` | 否 | `0.12` | 滑动箭头长度，单位 = 画面高度的比例。玩家实际划过 60% 即算成功。 |
| `holdSec` | 否 | `1.0` | 长按要按住几秒（松手清零重来）。 |
| `hint` | 否 | | 提示文字的 Text 表 key；不写 = 只有图形提示。 |
| `onSuccess.sfx` / `.volume` | 否 | | 成功瞬间的音效（如角色反应声）。 |
| `wait` | 否 | `freeze` | `freeze` 定格（默认，用户 11-11 定）；`loop` 在 `loop` 窗口内循环播。 |
| `loop` | wait=loop 必填 | | `[起, 止]`（成片秒），止 = `stop`。要求该窗口首尾画面能接上。**默认不用**。 |

手势判定不看点在哪：提示位置只是引导，整屏任意位置做对手势都算。

### `lines[]`
| 键 | 必填 | 说明 |
|---|---|---|
| `t` | 是 | 触发时间（成片秒）。 |
| `voice` | 否 | 语音文件相对路径（相对 json 目录），`{lang}` 运行时替换为当前语言码；该语言没有文件回退 `en`。不写 = 只出字幕。 |
| `text` | 否 | 字幕的 Text 表 key。 |
| `dur` | 建议 | 语音实际时长（秒）。决定字幕显示多久、配乐压低多久；默认 2。按真实时间计，台词说到一半遇到定格也会显示完。 |

### `replies[]`
`t`（成片秒）、`text`（Text 表 key）、`dur`（显示秒数，默认 2）。

### `sfx[]`
`t`、`clip`（文件名，与 json 同目录）、`volume`（默认 1）。
可选 `duckMusic`（这条音效响的期间，bgm 和 amb 都乘这个系数，如 0.3；默认 1 不压）+ `duckDur`（压多久，真实秒）。渐变用 bgm.duckFade，和台词压低相乘。用于吻声这类长音效，不然会被配乐盖住。2026-11-16 加，df !5650，星璃吻段 0.3 / 6.5s。

### `bgm` / `amb`
`clip`、`volume`（默认 1）、`duckTo`（台词期间音量系数，0.71 ≈ 压 3dB，默认 1 不压，只对 bgm 有意义）、`duckFade`（渐变秒数，默认 0.3）、`fadeOut`（结束淡出秒数，默认 1）。

## 文件放哪、怎么命名（11-12 按打包规则改过，以此为准）
**分两处放**——打包配置 `client/Assets/TFWConfig/BuildConfig/BundleConfig.asset` 里，`HeroClubVideo` 目录只收 mp4/mov/webm 且**不递归子目录**，json / 音频放进去或放子目录都不会进包：

| 放什么 | 放哪 |
|---|---|
| 成片 mp4 | `client/Assets/Res/Video/HeroClubVideo/` **根目录**（平铺，不建子目录） |
| `_qte.json`、bgm / amb / sfx、`voice/<lang>/line_XX.*` | `client/Assets/Res/Audio/HeroClubQte/<皮肤ID>/` |

- **时间轴文件名是代码按规则拼的，不能改**：`RoleF{英雄ID}_{皮肤ID}_interact_{层名}_qte.json`，层名 = `drink` / `whisper` / `intimate`（例：艾琳娜亲昵层 = `Res/Audio/HeroClubQte/104703/RoleF1047_104703_interact_intimate_qte.json`）。这个文件存在，该层就走 QTE；不存在就播现役视频。
- **成片文件名随意**（只写文件名，不带目录），写在 json 的 `video` 里。名字里带 `_sbs` = 左右并排带透明通道（和现役层视频同格式）；不带 = 普通不透明视频（一条成片直接出的 720×1280 就用这种）。成片入库要过 pre-commit 视频校验（h264 / yuv420p / ≤30fps / 单边 ≤1920 / 码率 ≤6000k，见 `.githooks/video_policy.json`）。
- 音频用 mp3 / ogg / wav 都行；音频文件名、bgm/amb/sfx 的 `clip` 都相对 json 所在目录。
- ☠ **json 和音频进包要走 DisplayKey 注册**（x3-dk-register 的落库流程）——音频目录没有按文件夹打包的规则。编辑器本地资源模式下不注册也能读到，**实机能播 ≠ 打包能播**。
- 新增字段 `aspect`（可选）：成片宽 ÷ 高，提示坐标按它换算裁切；不写 = 9:16。
- 成片**不要带人声**，配乐 / 底噪 / 音效也不要烤进去（单独放 ogg，才能做台词压低和多语言）。语言码用游戏内语言码（`en` / `ru` / `de` / `fr` / `cn` …，以 `LocalizationMgr.CurrentLanguage` 实际取值为准，落资源前和代码线对一次）。

## 出片方自查
- [ ] `qte` 按 `stop` 递增，且都小于 `duration`
- [ ] 每个 `swipe` 都有 `dir`，方向与画面动作一致
- [ ] `stop` 那一帧画面静止（定格不突兀）；`stop` 之后 0.5s 内就是玩家期待的回报动作
- [ ] 台词 `t + dur` 不要压到下一句的 `t`
- [ ] 所有 `text` / `hint` key 已进 Text 表

## 与 v0.2 的差异（为什么改）
| v0.2 | v1 | 原因 |
|---|---|---|
| 每个 QTE 必有 `loop: [a, b]`，等待时往返循环 | `stop` 定格为默认，`wait` / `loop` 变可选 | 用户 11-11 看艾琳娜成片：「感觉QTE可以定格」 |
| 滑动用 `pos` → `to` 两个点隐含方向 | 显式 `dir` + `dist` | 用户 11-11：「脱衣服的UI方向反了」——方向必须是一眼能核对的显式字段 |
| `replies` 没有时长 | 加 `dur` | 回应文字要有明确的收起时间 |
| `_qte_loop{i}.mp4` 预导出循环小片（方案 A） | 不做 | 默认定格后不需要；`loop` 模式只保留主片回跳 |
