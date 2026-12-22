---
name: 活动设计全链路产出路径规范
description: 活动设计各环节（数值方案、美术需求、出图、数据分析）的固定产出路径
type: reference
originSessionId: 8b887c7c-4a4b-436d-8073-e5f718d1200d
modified: 2026-08-07T03:26:42.328Z
---
## 数值方案
```
C:\ADHD_agent\KB\产出-数值设计\{项目}_{年份节日}\{项目}_{年份节日}_{活动类型}_数值方案.md
```
例：`X2_2026科技节\X2_2026科技节_集卡册_数值方案.md`

## 美术需求文档
```
C:\ADHD_agent\KB\产出-本地化与美术\{项目}_{年份节日}_{类型}_美需.md
```

## 美术参考图 / 出图
```
C:\ADHD_agent\KB\产出-本地化与美术\ref-images\{节日}\          ← GRFal 参考图
C:\ADHD_agent\KB\产出-本地化与美术\{项目}\{类型子文件夹}\{类型}_{模型}_{日期时间}.png  ← 生成图
```

## 赛后数据分析
```
C:\ADHD_agent\KB\产出-数据分析\{节日}\
  图表1_Revenue_Trend.png
  图表2_Module_Structure.png
  图表3_User_Growth.png
  input_data.json
  notion_content.md
  wiki_content.md
```

## 要发给别人的 HTML → 必须出「单文件自包含版」（2026-07-29 新增）
凡是要**发出去**的 HTML（验收速览 / 交互原型 / 报告 / 对比页），除维护用的外链版外，
再产一个把图片视频 base64 内嵌的单文件版——对方本地没素材目录也能开，也省得部署内网 demo。
```
python C:\ADHD_agent\KB\方法论\tools\html_inline_assets.py <源.html>   → <源>_单文件.html
```
自动压缩：png/jpg→WebP(约1/6)、mp4→H.264 CRF28 去音轨(约1/4)；带缓存、缺素材中止、>15MB 告警。

**反向·读大 HTML**（自己要看内嵌 base64 的老产物时用，2026-08-07 新增）：
```
python C:\ADHD_agent\KB\方法论\tools\html_strip_text.py <源.html> -o out.txt
```
剥掉 base64/script/style/标签只留文字骨架（687KB 排期页→594 行）——**内嵌单文件产物普遍 >256KB，Read 工具直接读会超限**，先剥再读。
🪤 必须用 `-o` 不要 shell 重定向：Windows 下 stdout 走 GBK，重定向出来的中文是 mojibake，Read 按 UTF-8 读全乱码（脚本已内置 UTF-8 写盘 + stdout wrapper）。

**多页分享包**（index + reports/*.html + assets/）用另一个：
```
python C:\ADHD_agent\KB\方法论\tools\html_bundle_site.py <入口.html>   → <目录名>_单文件版.html
```
递归收链到的 html、内嵌全部素材、**默认剥离 demo 登录闸门**（见 [[reference_html_deployer_gotchas]] 第5条，
不剥的话离线打开永远卡 Loading）。范式＝`KB\产出-数值设计\X3_下期节日优化清单\`：10 页 9.9MB → 单文件 3.1MB。
🔑**架构定案（踩过坑别回改）**：srcdoc iframe 实测 **contentDocument 取不到、postMessage 也不通**（http/file 都一样），
所以父子零通信——跨页链接在**打包期**重写成 `#p/<key>` + `target="_top"` 走顶层 hash 路由；
高度不测量、iframe 固定 `calc(100vh - 头高)` 内部滚；进页滚锚点靠把脚本拼在 srcdoc 末尾由子页自己跑。
🪤**srcdoc 的 base URL 继承父文档 → 页内锚点会把外壳自己加载进 iframe（页面套娃、header 两层）**：
子页里的 `href="#sec"` 被解析成「外壳URL#sec」而不是页内跳转。必须给每个子页注入 anchor-fix 脚本，
把纯锚点点击改成 `scrollIntoView({block:"start"})`（放行 `target="_top"` 的 `#p/` 路由）。
**别加 `behavior:"smooth"`**——长文档里会出现"点了半天在空白区滑"，原生 hash 跳转本来就是瞬间的。
🪤`--exclude <页名>` 可剔掉不想收的页（页签不出现），指向它的链接自动降级成不可点，免得点出 404。
💡**入口选谁 = 决定发出去的是哪一份**：以某个子报告为入口，就只打包它 + 它链到的页，得到一份独立可发的文件。
只有一页时自动**不套外壳**（没有可跳转对象，空页签栏碍事）。2026-07-29 就是这么从同一个分享包切出三份：
`X3下期节日优化清单_单文件版`(9页·index入口) / `X3双节回归_改动效果清单_单文件版`(5页·m4-changes入口) /
`X3双节回归_大盘增量_单文件版`(单页无壳·m1-daipan入口)。
范式＝`KB\产出-数值设计\X3_马戏节\_马戏节_验收_7.29.html`(外链版·改文案用) + `_单文件版.html`(发人用)。
🪤竖屏视频别直接 `<video>` 塞进固定高卡片（cover 会裁掉大半）→ 卡片放**原分辨率 poster**＋播放钮，
点击进 lightbox 按原比例播；poster 用 `ffmpeg -ss N -i x.mp4 -frames:v 1 -q:v 2`（**别加 scale**，加了就是放大糊图）。

## 交互原型（活原型+实时说明 一体 HTML）
```
C:\ADHD_agent\KB\产出-交互原型\{项目}_{年份节日}\{模块}_交互原型.html
```
例：`X3_2026深海节\大富翁_珍珠贝进度系统_交互原型.html`；范本：`KB\方法论\范本_交互模块_限时商店一体原型.html`。
原型即交互说明（可直接给测试/程序，不必再写文字说明）；策划案 sheet 里放**单独页签**存归档链接 + 派生美术（非首页签）。详见 [[quality-gate]] 交互模块工作流。


## 图片验收页（自包含 HTML）的两条实操（2026-08-24 周年庆块B 实测）

1. **内嵌前必须先 downscale，别直接塞原图**。AI 出图动辄 2-6MB/张，23 张原图 base64 内嵌会做出上百 MB 的页面、浏览器直接卡死。
   按用途定宽即可：整屏背景 540px / 图标对照 320px / 缩略核对 120-200px ⇒ 实测 23 张压到 **1.68MB**，肉眼判断完全够用。
   透明件存 PNG（保 alpha），实底件转 JPEG q82（体积差一个量级）。
2. **打开本机 HTML 用 PowerShell `Start-Process`，别用 `cmd.exe /c start`**。
   后者在本环境会挂住不返回、被当成超时后台任务回收（本会话撞了两次，其中一次被 killed）；
   `Start-Process "<path>"` 干净返回、无残留后台任务。
3. 交付前自查一行（CLAUDE.md 铁律的机检版）：
   `grep -oE 'src="[^"]{0,40}' page.html | grep -v '^src="data:'` —— **有输出＝还有外链/本机路径，不是自包含**。


## ☠ 找「某类资产怎么做」的配方，要搜 `KB\方法论\` 的**文档**，别只搜产物文件（2026-08-26 实踩）
补凌霜纪念卡动态卡面时，我为找生产口径搜了：客户端仓所有分支的 mp4、KB 里的 `*.mp4`、
含 `frost/凌霜` 的目录名 —— 结论「没有先例」。但其实 **`KB\方法论\X3_动态纪念卡面生成与验收.md`
（16KB，8-13 就建好了）就是这类资产的定版配方**，里面直接写着比例/时长/验收口径，
是 media-worker 找出来的、不是我。
⇒ **检索顺序**：①`KB\方法论\*.md` 按资产类型名搜（"动态纪念卡面"/"皮肤视频"/"地块"…）
②案子目录的 `_美术资源清单*.md` / `_目录说明.md` / `_决策记录*.md`
③最后才去翻产物文件。只搜产物 = 只能看到"做过什么"，看不到"该怎么做"。

## 交付三件套（2026-09-10 立）

多版本产出（AI 出图尤其明显）**不能直接把源目录甩给人**——文件名相似到肉眼分不清
（用户原话「真看不出来」，此前用表格逐条说明过也没用）。
在产出目录下另建 `_FINAL_可落库\`，放三样：

1. **编号命名的定稿件** `01_xxx.png`…（**copy 不是 move**，源目录保留过程件与废弃件供追溯）
2. **`_预览图.png`** — `python ~\.claude\skills\x3-media\scripts\contact_sheet.py --dir <目录> --title "xxx"`
   （编号徽章 绿=定稿/橙=待确认、尺寸、是否透明；透明件自动铺棋盘格底）
3. **`_清单.md`** — 逐项：文件 / 尺寸 / 用途 / **源文件** / 落库注意

未定稿件加 `待确认_` 前缀，预览图自动标橙。
**判据**：单独发给没参与过的人，他能不能不问一句就挑对文件。
范例：`KB\产出-本地化与美术\X3\万圣至尊首帧候选_20260909\_FINAL_可落库\`

## 录屏（2026-10-13 起）
```
过程稿：D:\KB_录屏过程稿\<KB 内相对路径>\          ← 抽帧 / raw 录屏 / review 轮次 / 录制脚本
终版：  C:\ADHD_agent\KB\<对应目录>\_FINAL_*\       ← 只放用户确认过的
```
详见 [[feedback_recording_drafts_on_d]]。

- KB 根目录（Obsidian 知识库）=`C:\ADHD_agent\KB`，方法论在 `方法论/`。(原 obsidian_kb)
