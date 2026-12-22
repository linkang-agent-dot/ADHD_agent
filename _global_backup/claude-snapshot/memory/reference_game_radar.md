---
name: reference_game_radar
description: 策略游戏雷达——每天抓中/美/日热门+飙升策略游戏出 HTML 的个人监控工具；改数据源/榜单/频率/调度时间，或排查它不出图时先读
metadata: 
  node_type: memory
  type: reference
  originSessionId: db146b9a-fa92-46f8-b533-36a4295b2cfd
---

个人工具：每天抓三国（中/美/日）热门+飙升策略游戏，出一张自包含 HTML 供用户挑游戏体验。计划任务 `GameRadar-Daily` 每天 09:00 跑 + 弹浏览器（见 [[reference_background_scheduled_tasks]]）。

## 位置
- 根目录 `C:\Users\linkang\game-radar\`
  - `scripts\build_report.py` — 主程序（抓取+排名变化+渲染，全在这一个文件，**改配置改这里**）
  - `scripts\gplay_fetch.mjs` — Google Play 取数（Node，**必须 .mjs**，ESM `import gplay from 'google-play-scraper'`；`scripts\node_modules` 已装 v10.x）
  - `data\previous.json` — 昨日榜单快照（算 ▲▼/NEW 用，每次跑后覆盖）；`data\run.log` — 调度日志
  - `output\latest.html`（稳定入口）+ `output\radar_YYYY-MM-DD.html`（每日存档）
  - `run_daily.ps1` — 调度入口（写死 `C:\Python314\python.exe`，末尾 `Start-Process latest.html` 自动弹，不想弹删这行）

## 数据源现状 + 各自的坑（关键）
| 源 | 取法 | 覆盖 | 坑 |
|---|---|---|---|
| Apple App Store | iTunes RSS `itunes.apple.com/{cc}/rss/{kind}/limit=25/genre=7017/json` | 中/美/日 × 免费/畅销/付费 | **genre=7017=策略**；无 key 全通；中文乱码只是终端显示，文件本身 UTF-8 正常 |
| Google Play | `gplay.list({category:GAME_STRATEGY,collection,country,lang})` 经 .mjs | 美/日 × 免费/畅销 | **中国无 GP**→CN 给 TapTap 手动链接补 Android；新版 scraper 是 ESM，CommonJS `require` 会挂 |
| YouTube | `python -m yt_dlp --dump-json --flat-playlist "ytsearchN:<query>"`，按播放量排序 | 各国分别用 zh/en/ja query | **无需 API key**（这是关键，省了申请 key）；flat-playlist 没有上传日期，只按播放量排 |
| Reddit | `old.reddit.com/r/{sub}/top.json?t=week` + Chrome UA | 全球(英文社区) | 本沙箱 IP 被 **403 限流**；失败自动降级成可点的子版块链接卡片。用户本机 IP 跑大概率能通 |
| TapTap | 仅给链接 `taptap.cn/top/download` | 中国 Android | API 需 X-UA 签名，没逆向；中国 iOS 已被 Apple CN 覆盖，价值不大故只给链接 |

## 飙升/新游算法
free 榜对比 `previous.json`：去年排名-今年排名≥3=▲；昨日不在榜今日在=NEW。**第一天没有对比基准，飙升区为空属正常**，跑满一天后才有。

## 推荐引擎（两段式：打分粗筛 → LLM 按工作画像精排，「🎯 今天推荐」首屏 tab）
**核心诉求**（用户2026-06-23明确）：不是粗糙看排名，要「读懂游戏+最近版本更新+扣到他做重度SLG设计能不能用」。

### 第一段 粗筛 scripts\recommend.py（`build_recommendations` 返回全部打分候选，不再切TOP/不写history）
- 偏发现打分：NEW +25 / 飙升 delta×1.3(封顶40) / 榜内基础分 / 多区每多1区+12 / 双平台+10 / 畅销榜+10 / 免费榜Top5+6 / YouTube命中+8~16 / TASTE_BOOST+8。
- 冷却 `COOLDOWN_DAYS=3` ×0.45（`data\recommend_history.json`）。
- 每条候选带回 `apple_id/apple_cc/gplay_id/gplay_cc`（供第二段抓详情）。
- `finalize_fallback()` = LLM 不可用时的降级出口（纯打分+stars）。

### 第二段 精排 scripts\analyze.py（默认主路径，2026-07-02 起主后端=Claude）
- build_report 取打分前 `N_ANALYZE=18` 候选 → `enrich()` 抓每个的**简介+最近版本更新说明**（Apple `lookup?id=&country=` 给 releaseNotes/version/date/genres；GP detail 给 recentChanges，扩了 gplay_fetch.mjs 的 `type:'detail'` job）→ `analyze_llm()` **一次** LLM 调用，传**工作画像** `config\work_profile.md` + 候选 JSON，返回每游戏 {relevance 0-100, verdict 必看/可看/跳过, what_it_is, recent_update, why_relevant(扣付费/活动/养成/数值/排行/留存), what_to_study}。
- build_report 取 verdict≠跳过 前 `N_SHOW=9` 展示，写 history。
- **工作画像可编辑**：`config\work_profile.md`（SLG系统数值+节日活动+变现live-ops；想改推荐口味改这个文件，不用动代码）。
- **降级链 fail-open**：Claude CLI → Gemini API → 纯打分（HTML 顶部挂⚠️提示）。报告永远出得来。

### 主后端 Claude CLI（无头，走订阅不用 API key）
- `analyze_with_claude()`：subprocess 调 `%APPDATA%\npm\claude.cmd -p --output-format text --model sonnet --settings '{"hooks":{"Stop":[]}}'`，prompt 走 stdin，timeout 600s，2 轮重试。
- ⚠️**Stop hook 污染坑（已踩）**：无头 `-p` 模式下用户的 Stop hook（pending_verify_gate 收工自检）会追加一轮，最终输出变成自检回复而不是 JSON → 必须 `--settings '{"hooks":{"Stop":[]}}'` 关掉。任何本机无头 claude 调用都适用此坑。
- 副作用（加分项）：无头 claude 会加载 CLAUDE.md/memory，分析能结合用户自己的项目经验做对标。
- 解析容错：`_parse_and_merge` 会从杂散文字里正则抠 `[...]` 数组。

### ⚠️ Gemini 免费层坑（现为备胎，坑仍在）
- `gemini-2.5-pro` 免费层 `limit:0` 根本不可用 → 模型列表只留 `["gemini-2.5-flash","gemini-2.0-flash"]`。
- 免费层有**每分钟**请求/token 限额：反复手测会 429（生产一天1次不会触）；3 轮重试 + 退避 `[0,25,55]s` 跨过分钟窗口。
- `GEMINI_API_KEY` 在 User 级环境变量，计划任务能读到。

### 首日现象
无昨日基线时飙升/新进信号为0，但**第二段 LLM 仍按工作画像精排**，所以即使首日也是「按对你工作的参考价值」排序，不是单纯榜单。第二天起飙升信号叠加进粗筛候选池。

### 调参入口
recommend.py 顶部 `TASTE_BOOST/COOLDOWN_DAYS`；build_report.py 顶部 `N_ANALYZE(18)/N_SHOW(9)`；analyze.py 顶部 `CLAUDE_MODEL(sonnet)/CLAUDE_TIMEOUT/GEMINI_MODELS/RETRY_ROUNDS/BACKOFF`；口味改 `config\work_profile.md`。

## 常见改动入口（都在 build_report.py 顶部）
- 加/改国家：`COUNTRIES`（含 yt_queries、是否有 gplay、gplay_lang）
- 改榜单类型：`APPLE_KINDS` / `GPLAY_KINDS`
- 改 Reddit 子版块：`REDDIT_SUBS`
- 改条数：`N_CHART`(25) / `N_YT`(8)
- 改频率/时间：`Set-ScheduledTask`/重注册 `GameRadar-Daily` 的 trigger
- 手动跑：`C:\Python314\python.exe C:\Users\linkang\game-radar\scripts\build_report.py`

## 可接的第二步
榜单冒出热门视频后，可用 `youtube-analyzer` skill（`GEMINI_API_KEY` 已配）深扒某个视频玩法：`python C:\Users\linkang\.agents\skills\youtube-analyzer\scripts\analyze_youtube.py <url> "分析核心玩法"`。

## 2026-10-29 新增：活动界面监控（八款固定对象）
- 入口：原 `GameRadar-Daily` 每天 09:00 计划任务不变；日报新增「🎪 活动实机截图」tab。公告在实机截图之后。采集逻辑在 `scripts\activity_monitor.py`、`scripts\ingame_evidence.py`、`scripts\tieba_monitor.py`，由 `build_report.py` 调用；榜单与推荐仍按原流程。
- 对象：元梦之星、蛋仔派对、王者荣耀、燕云十六声、英雄联盟手游、王者万象棋、和平精英、CF端游。**蛋仔派对/燕云十六声属网易，按用户指定仍纳入。**王者万象棋是「王者玩象棋」对应的正式名。
- 手机游戏先抓 TapTap 各 app 的 `topic?type=official`；官方分页无近 7 天匹配帖时，王者荣耀/和平精英/英雄联盟手游转 `allnet.hot` 对应官网新闻索引（只收 `pvp.qq.com`/`gp.qq.com`/`lolm.qq.com` 官方链接、近 14 天），再转普通社区页（仅有原图且与活动相关、滤口令广告）。部分 TapTap 官方源停在旧年份，日报显示每款实际抓取源和 0 条状态，不把旧帖当新活动。`GAMES` / `OFFICIAL_INDEXES` 是加改对象入口。
- CF 端游走 `allnet.hot/detail/445` 活动索引，**只收指向 `cf.qq.com` 的官网活动网页**，排除 CFHD/手游；索引日只是「监控发现日」，不能当上线日。首日纳入的活动页标「当前索引」作为初始基线，次日起才提示增量。网页属于端外线索，不能称游戏客户端实机截图。
- `scripts\ingame_evidence.py` 扫 TapTap 八款游戏社区近 8 页与官方页，仅取原帖正文 `.finder-gallery__image` 中的原图，避免把右侧推荐栏图片错归当前帖。逐图用 Claude Sonnet Read 视觉筛选；游戏内**专属活动**页/大厅、奖励/任务/商店/抽取页才收，海报、CG、外部网页、跨游戏素材一律排除。**通用玩法选择列表即使带「活动」角标，或显示「完成新手引导后可组队」，也不算活动界面；惊魂寻宝队专属大厅算。**每张命中同时给**原图直链 + 原帖链接**；人工确认写 `data\ingame_curated.json`，误判与重复图写 `data\ingame_excluded.json`，两个文件优先于模型缓存与旧 archive。找不到就展示对应游戏缺口，不拿公告图充数。首轮人工确认元梦祈愿页、蛋仔惊魂寻宝队大厅；其余 6 款缺有效截图，后续日更继续扫。
- 贴吧增量（用户 2026-10-29 要求“多去论坛找”）：`tieba_monitor.py` 每天扫描八个对应贴吧各近 10 页、近 14 天带图的活动帖；从移动版吧列表取帖子 ID，再从该帖 `/mo/q/album` 取相册，避免把推荐图错归帖子。普通 `/f`、`/p` 自动请求在本机 403，移动列表/相册可读。相册签名缩略图多为 320px、会过期；从图片 URL 的 `src` 取原图，仅 MIME 正确且实测≥600×350 才作为原图。原图不可取时，缩略图也送逐图视觉核验，只收能看清且属于目标游戏的活动实机界面，标注“贴吧缩略预览”，提供相册和讨论帖。**未通过视觉核验的线索图不展示；不再设待核对图片区。公告保留文字和链接，不展示海报配图。**已人工核实元梦「姜柿来袭」个人积分奖励页，1170×540，写入 `ingame_curated.json`。贴吧 archive 去重键用 `post_url`/tid，不能对相册 URL `split('?')[0]`；新命中刷新签名图片链接，人工复核条目优先。
- 贴吧活动线索过滤账号交易：先按标题筛，再读取相册 `descr` 并识别“官邮、换绑、支付活、不刀、走平台”等明确交易文案；不能只凭标题里的祈愿/赛季判断活动。只排交易帖，保留正常活动讨论。2026-10-29 已排除蛋仔 tid 11132891801 卖号帖。
- 用户 2026-10-30 再次确认：官网发布的图片本身若是游戏活动实机界面，就与玩家图同等展示；不得理解成抓官网网页本身的截图。视觉 prompt 明确发布域名不决定资格；图库为此类图片显示“官方公告实机图”标签和“打开官方公告”链接。
- 版本栏目是独立图片来源：王者 `allnet.hot/detail/153`（155 仅活动），LOL 460 的版本更新标题也要单独收，不能受活动词过滤限制。`announcement_evidence.version_posts()` 近30天抓正式服版本更新，排体验服、纯修复优化，并从正文接口校正发布日期；`collect()` 自动合入。2026-10-30 新核对63张候选，新增7张王者官网实机图（斗地主结算、共鸣进入/成长/选择、晶石乐园常规任务/共鸣任务/商店），总数13；不是7个新上线活动。原图、公告链接与 `first_seen` 写 curated，图库按发现日优先，新收录不能只改标签。审阅入口 `game-radar\data\version_review_20261030\accepted.json`。`scripts\review_media.py` 可复用生成编号审阅表；`scripts\refresh_reviewed_gallery.py` 仅将人工复核图合入既有日报，保留其他栏目与原数据时间，另标图库更新时间。首次打开交付用可见 Chrome（本机输出目录可用仅监听127.0.0.1的HTTP服务），必须确认页面确实出现新增图，不能拿 Start-Process 退出0当可见证据。
- 视觉口径变严时必须升级 `ingame_evidence.POLICY_VERSION`（当前 `client-event-v2`）；旧版本自动命中不可直接复用，只保留人工复核 archive 与负例缓存。正文多图改造曾暴露同一蛋仔新手引导列表的另一张旧缓存阳性图，已目视复核后加入 excluded；排除清单优先于缓存阳性。
- 公告正文图片也是实机来源，禁止把“排除海报”扩大为“排除公告图”。`scripts\announcement_evidence.py` 读取当前公告列表的正文图片：王者官网按页面实际脚本请求 WMP `searchNews.php?p0=18&id=tid` 的 `sContent`；LOL 手游按官方 `news-page.js` 的 CMC `complexDetail` 与 MD5 签名读取 `sContent`；和平精英取 `.content-inner`；TapTap 同时取 `.finder-gallery__image` 和 `.tap-rich-content__tap-image`，优先 `data-src`，避免漏掉懒加载富文本图。`build_report` 将本轮公告传入截图筛选，正文采样写 `data\announcement_evidence.json`。逐图判断后只将真实活动界面入图库，公告文字区仍不放海报。一篇文章可保留多张命中图，archive 键为帖子 URL/tid + 图片哈希，不能只按帖子去重。本轮 30 条公告提取 48 个去重图片地址、核对 40 张较大正文图，人工确认燕云「古冢摸金·摸金异事准备界面」1080×608，写入 curated；审阅清单 `data\announcement_pages\review_result.json`。
- `data\ingame_evidence.json` 缓存逐图判断并保留最近 30 天命中，减少每日重复视觉调用；`data\ingame_curated.json` 保存人工核实入口。`data\activity_seen.json` 记录公告帖子 ID/官网活动 URL 哈希及已采样来源，成功写出 `latest.html` 与当日归档后才更新；新增来源首次采样只记基线，次日起才标增量；源失败不阻断原日报。
- HTML 所有 `<img src>` 均内嵌为 data URI；商店图标/YouTube 图缩为 WebP，活动原图按比例缩成最大 1400×1800 预览，卡片保留原帖链接查看全部原图。2026-10-29 实跑从 53MB 降为约 5MB。
- 计划任务入口 `run_daily.ps1` 增加 Python 退出码与本轮 mtime 闸门：没有真正刷新 `latest.html` 就记 FAIL、退出 1，不再报假 OK。手测可用 `C:\Python314\python.exe C:\Users\linkang\game-radar\scripts\build_report.py`；`latest.html?activity` 直开活动 tab。

- ⏳待优化（用户 11-06）：监控要**重点看 SLG 竞品的节日活动录屏**（万圣/感恩/黑五/圣诞等节点），现在雷达只抓榜单+热门视频，节日活动实录没覆盖到。优化方向：节日窗口期按竞品清单（寒霜启示录、无尽冬日、Last War 等 SLG）定向搜「<游戏名> halloween/christmas event」类 YouTube 实录，命中后用 youtube-analyzer 拆活动形式/付费点，落 KB 竞品节日库。首个样本：`KB\产出-数据分析\竞品_寒霜启示录_万圣节_20261106\`。

- ☠ **11-07~09 连续三天没出报告（11-09 修）**：`run_daily.ps1` 开着 `$ErrorActionPreference="Stop"`，Python 只要往 stderr 写东西（11-07 子进程读 Claude 输出时 UTF-8 解码异常；11-08/09 帖子长图触发 Pillow DecompressionBombWarning），PowerShell 就当致命错误中断，报告根本没写出来。修法：调用 Python 时临时切 `Continue`，只按退出码 + `latest.html` mtime 判成败，并设 `PYTHONUTF8=1`；`ingame_evidence.py`/`analyze.py` 的 subprocess 加 `errors="replace"`；`activity_monitor/build_report/tieba_monitor` 设 `Image.MAX_IMAGE_PIXELS=400_000_000`。原文件留 `.bak_20261109`。排查入口：`data\run.log` 里看 `FAIL` 行后面跟的第一句 stderr。
