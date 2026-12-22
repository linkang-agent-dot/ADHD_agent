# Tavern Legend 皮肤社区调研 Demo

- **现行公网分享地址：https://tavern-legend-survey.web.app/**（Google Firebase Hosting，免费静态托管；网页不依赖本机开机）。
当前方向：在相同价格与获取难度下，比较整套配色搭配与配件/服装部件独立替换（上装仅作为示例）。保持游戏内万圣节夜玫瑰的角色、原长裙和头饰，十语种自动匹配。当前图片只呈现两套配色和酒红立领泡袖上装示例；业务范围并非仅支持上装。

- 现行内网预览（外网不可用）：https://demo.tap4fun.com/tavern_legend_skin_survey/ ，用户明确选择不接登录。
- 离线单文件：`皮肤偏好调研_Demo.html`，约 5.9 MB，图片全部嵌入。
- 当前验证：`qa-immersive/verification.json`、`qa-immersive/public-verification.json`、`qa-immersive/*.png`、`gui-evidence-immersive.json`；以同轮源码哈希匹配为准。
- 回答集中保存到 Google Forms；已用匿名浏览器真实提交并通过私有 API 读回。玩家无须登录，不收集邮箱。

## 维护入口

`build_demo.py` 负责打包；`survey_content.py` 负责结构和交互；`survey_locales.py` 加载十语种基础文案，`survey_updates_v3.py` 的 TOP_COPY 是当前上装方案；`x3_theme.py` 覆盖游戏风格。修改后运行 `build_demo.py`，再运行 `verify_demo.py`（当前调用 `verify_immersive.py`，会真实写入带 QA 标记的验收回答）。不要只改生成 HTML。

所有预览与投票独立。偏好必选，原因选 1–2 项；保留无明显偏向、不感兴趣、不好判断。语言切换保留皮肤预览和已填答案；助手读取后统一稳定选项 ID、填写语言和提交时间，不翻译玩家原话。

## 视觉决策与可替换范围

A：原服装款式保持一致，用主色、辅色、点缀色搭配，当前为珍珠白＋霜蓝＋银色，以及午夜蓝＋酒红＋香槟金。避免再做整件单色染色。

B：配件/服装部件可独立更换颜色与款式。当前只用酒红立领泡袖上装演示，保留原黑银长裙、头饰与角色姿势；不增加其他示例按钮，不能将图片示例范围当作能力范围。

X3 主题复用游戏内 `img_heros_card_skin_bg_nightrose_104203.png` 与 `CommonNew/img_cm_anniu_gold.png` 的只读副本，分别为 `assets/x3-nightrose-bg.png` 与 `assets/x3-gold-button.png`。没有改动游戏仓库或共享 Unity。

`assets/nightrose-wardrobe-v3.png` 是内置 ImageGen 参考图编辑输出的四列透明母图。原 Prompt 锁定脸、黑短发、眼罩、角形银头饰、持扇姿势及全身画幅；前两列复用已确认配色，第三列是已弃用的墨绿裙，第四列是酒红上装。当前主预览与弹窗仅消费列 0、1、3，裙装列 2 不展示。母图保留追溯，不自行删除。图为概念候选，不是正式上线美术确认。

**四列图必须按 400% 宽度显示，逐列 left=0/-100%/-200%/-300%，并裁切容器溢出。** 不能只换图片而保留三列 300% 宽度，会压窄人物并露出相邻列。验证源图显示的横纵缩放系数相同，并查看所有可选款式截图。原立绘画布留白不同，按同高度显示，不让半栏宽度额外压小原角色。

## 自动语言

支持简中、英文、西班牙文、法文、印尼文、德文、韩文、繁中、俄文、乌克兰文。初始优先级：传入玩家语种 → 已保存的手动偏好 → 浏览器语言列表 → 英文兜底。可随时手动切换。

接入可传 `?player_lang=KR`，也兼容 `?lang=fr-CA`、`?locale=es-MX` 或脚本前的 `window.TAP4FUN_PLAYER_LANGUAGE`。项目代码大写 ZH 为繁中，浏览器小写 zh 默认简中；zh-Hant/TW/HK/MO 为繁中。Demo 没有账号 API，玩家语言由接入方传入。

当前回答存储在 Google Forms，不再以浏览器本地保存替代提交。手动语言沿用 `tap4fun-skin-survey-language-v2` 以保留已有选择，该键不显示在界面上。

## 发布和验收

使用 html-deployer 技能；源文件作为单文件上传并命名为 index.html。首次登录选择已由用户明确为否。安全扫描仅涉及最终页面。服务端会自动追加非阻断的访问统计脚本，因此发布验证核对完整应用源正文及末尾平台附加脚本，而不要求平台响应与本地文件全字节相同。

本轮覆盖：十语种文案与动态说明、1440/390/320px 排版；仅上装可换、三款概念图且无裙装入口；源图等比与正确切列；验证/摘要/导出语言、选择保留、原因上限、本地恢复与重置；17组自动语言案例；隔离单文件完整显示；公开网页无登录可访问并再次实测换上装。

`qa/`、`qa-v2/`、`qa-v3/` 及旧 evidence 是历史过程，不代表当前验收。旧四款非透明图、旧三款图、旧脚本保留追溯。旧临时发布 x3_skin_survey_6a27f3 已被当前网页替代。


## 数据回传与日常查询（现行）

用户已于 2026-11-09 启用 Google Forms API。接收仍为十种语言的 Google Forms。玩家在自定义暗色金边界面点选 A/B、选 1–2 个原因、写留言，再由普通 HTML form POST 将映射后的字段提交给该语种的公开 Google 接收表单。只有提交后的真实 Google 回执使用小型 iframe 显示；初始答题区不再嵌入白底 Google 问卷。Google 原生“您的回复已记录”才算成功，父页面不根据 iframe 加载事件猜测提交成功。

- `forms-state.json`：十个表单的真实 formId、公开 responderUri、题目 ID 和本地化选项→稳定 ID 映射；不含凭据。所有表单 published + acceptingResponses；通过 Drive 的 **view=published / role=reader / type=anyone** 允许匿名回答，不开放文件本体或回答结果。
- `google_forms.py`：`setup [locale]` 读取状态断点续建，不重复建表；`read` 读取全部十语种回答、分页、统一 preference/reasons ID、原因去重，输出 `survey-responses.json`，统计排除 `[QA-TAVERN-` 测试留言。玩家原文和时间保留。无登录模式统计的是回答份数，不能宣称去重玩家数。
- `google_forms_copy.py`：原生题目及收集说明十语种；第一原因必选，第二原因选填，合计 1–2 项。
- `immersive_survey.py` + `immersive_submit.js`：现行游戏风格表单和回执样式，公开 questionId 十六进制转十进制得到 entry 字段名；偏好/原因按实际本地化选项值映射。`build_demo.py` 按 provider=google_forms_custom 构建，enabled=false 仅关闭旧 Sites 接口。`google_forms_ui.py` 为已被用户纠正的旧原生问卷版，保留追溯。
- `verify_immersive.py`：十语种自定义界面、320/390/1440px、卡片选中和原因上限、校验修正即清错误、语言切换保留答案、草稿恢复、真实 POST→Google 原生回执→私有 API 读回核对全部四个字段、失败提交的中性待确认状态。验收记录带 QA 标记，不混入玩家结果。`verify_forms.py` 是旧原生问卷版历史验收。

以后用户说“看看调研结果/汇总一下”时，直接运行：

```powershell
$env:PYTHONUTF8='1'
python 'C:\ADHD_agent\KB\产出-交互原型\Tap4fun_皮肤社区调研_20261106\google_forms.py' read
```

再读取 `survey-responses.json`，排除 isTest=true，汇总 A/B/无明显偏向/不感兴趣/不好判断、主要原因、语种分布及留言。无需向用户索要表格链接。OAuth 凭据由现有 gws 账号管理，不放进网页或项目文件；回答只通过已授权 API 私有读取，公开页不提供结果接口。未创建自动定时任务。

## 决策和历史归档

用户 11-09 纠正“表单不能做成更带入点的界面嘛”：本案的答题体验应融入 Tavern Legend 游戏风格，不能以收集形式不限为由牺牲整体体验。现行方案为暗色金边 A/B 方案卡、金色选中态、原因选项、留言和提交按钮；十语种自定义 UI 共用同一套交互。Google 只负责保存和真实回执，父页面不自称成功，失败可返回重试。此纠正仅针对本案游戏问卷，并非禁止所有任务使用 Google 原生表单。

旧 Sites 项目 `appgprj_6aedb060232081918a656e8f6b74fcf4` 部署过但公网 Cloudflare403，不作为现役接收端。其代码、8项 SQLite 测试与 `collector-state.json` 保留追溯，不再重建项目。`survey_submit.js`、`survey_runtime.py` 和 `survey_local_save.js` 是旧适配器，不应单独开启或用于冒充 Google 提交。`qa-v5/`、`gui-evidence-brand.json` 是 11-06 本机演示版历史验证；qa-forms 是原生问卷版历史；当前验收只认 qa-immersive 的源码哈希。旧文件均保留，未删除。


### 自定义界面的回执与维护边界

Google Forms 不提供浏览器可读的官方写回答 REST API。现行使用已发布问卷实际 HTML form 的公开 action 与 entry 字段，不嵌入 OAuth 凭据；每次改字段/选项均需重新做实际提交与私有 API 读回，不能只看 POST 或 iframe load 返回。

父页面只显示“查看提交回执”，不会把 load 事件当成功，也不会填造 responseId。下载的是选择记录，status=confirmation_pending、submittedToServer=null；真实结果由可见 Google 回执确认。每次重试都会替换回执 frame，避免把上一次成功页面当作新回执。原生问卷匿名提交无法严格去重，重复尝试可能产生多份回答，汇总按回答份数解释。

用户修改必填内容后立即清除过期错误提示；初始 A/B 无默认偏好；预览皮肤不会替玩家投票。新界面的核心为 `survey_content.py` 现有语义控件 + `immersive_survey.py` 样式与本轮多语言覆盖；不要直接改生成 HTML。新建项目可保留原生问卷作为参考，但不能把本案已弃用的白底 iframe 重新放回答题区。


## 十语种完整回传与复用 skill（2026-11-09）

当前内网页面十语种均已完成（公司网络内测试）：实际界面匿名提交 → 原生确认页 → 私有 API 读回偏好、两个原因和该语种原文。覆盖简中、英、西、法、印尼、德、韩、繁中、俄、乌，10/10 通过；最新证据 `qa-languages/latest.json`（每语种 responseId、时间和截图），批次 `20261109T024221Z-d112b`。`verify_all_languages.py` 可复跑，会新增带 QA 标记的真实验收记录，汇总需排除。

第一次十语种矩阵把 reason1/reason2 的点击先后误当排名，部分语言误报；已用私有记录确认内容完整。当前无排名原因以两项数量和内容集合核对，偏好与留言逐值核对。旧失败报告保留，当前结论只认最新通过批次。

通用 Codex skill：`C:\Users\linkang\.codex\skills\survey-builder\SKILL.md`，触发“做问卷/玩家调研网页/多语种问卷/汇总问卷”或 `$survey-builder`。包含制作原则、产品风格、语种匹配、接收权限、原生回执真实性、逐语种实提和汇总排除 QA。`scripts/read_responses.py` 是可配置状态映射的只读工具，已读取本案十语种并验证 QA 排除、未知选项不丢弃和原文保留；验证证据 `skill-validation/`。不把本案真实品牌/表单 ID 写死成新问卷默认值。


## 外网诊断与待发布包（2026-11-09，当前阻塞）

用户要求验证外网后确认：demo.tap4fun.com 公司内部解析为私网地址，Google / Cloudflare 公网 DNS 均为 NXDOMAIN，控制域名正常。公司网络 HTTP200；云端网页读取器无法到达。证据 `qa-external/verification.json`。此前十语种实际提交/私有回读确实通过，但只证明公司网络内流程，不是外网验收。

修复需要公网托管地址。已连接的 Sites 项目虽然 public/active 且有公网 DNS，但当前入口在应用 Worker 之前被 Cloudflare403 拦截，原生 Worker 日志没有相应请求；不能靠重新部署应用或放管理 bypass token 到网页解决。未修改公司 DNS、共享服务或任何权限。

已准备 `public-release/index.html`，与十语种通过的源码 SHA256 完全相同；目录内只有这一份自包含网页，无回答/QA/凭据/管理脚本。归档 `tavern-legend-public-release.zip`；机器状态 `public-release.json`，当前 ready_to_deploy_pending_public_host_connection。

已提供 Vercel 接入入口，当前未确认账号已安装授权。用户完成后：先确认连接状态与账户/团队，再发布该目录；记录真实返回的公网 URL，检查公网 DNS 和匿名访问，再从新地址实提并私有读回。新域名先做公共源文件一致性与关键回传测试，保持已有 Google 表单和数据；不能把新站发布状态当作外网端到端通过。


## 临时公网试玩已跑通（2026-11-09）

当前临时公网地址：https://financing-desktop-identified-lions.trycloudflare.com/

仅用于先外网试玩，长期托管仍未完成。两个进程必须持续运行，电脑关闭、停止服务或隧道重启会使地址失效/变化。未配置预览服务开机启动；后续按用户5天有效期要求新增的仅为一次性关表任务。

运行归口 `public-tunnel/preview-state.json`：本地 Python PID 和端口在 `server.json`，Cloudflare PID 在 `tunnel-process.json`，官方发行二进制 SHA256 记录 `binary-source.json`。本地服务只绑定127.0.0.1，GET白名单为 /、/index.html、/ready.txt，其他路径404、POST405；不会开放工作区或接收玩家 POST。

验证：公网 DNS 存在、经公网地址返回的HTML与已验收源SHA一致、独立 Jina 云读取器取到了真实首页两套设计文案和版本文本；证据 `external-homepage-proof.md`、`external-reader-proof.txt`。浏览器经此公网URL完成选择→真实Google回执→私有API读回；证据 `public-tunnel/qa/verification.json`。该浏览器仍运行在公司网络，未将它称为外部浏览器完整提交。云网页工具和Check-host探针各自不可达不作为目标站失败结论；替换为实际外部云读取的肯定证据。

停止/重启只针对状态文件记录且命令归属匹配本目录的本任务进程；不结束其他Python或隧道。目录、二进制和全部日志保留，未自行删除。后续若有正式公网托管账号再发布同一单文件并迁移分享地址，不重建Google表单或丢弃数据。


## 当前五天期限和配件范围（2026-11-09，取代旧 top-only 业务表述）

- 有效窗口：2026-11-09 11:38 至 2026-11-14 11:38（北京时间），精确120小时，结束边界不计入。真源 `survey-window.json`，重建/刷新不能延长。页面按玩家本地时区显示截止时刻，到期隐藏并禁用提交，保留方案预览和已收回答。
- B 的业务方向是“同款皮肤，配件可换”，说明“服装部件可独立更换颜色与款式；此处以上装为例”。图片、原裙与头饰不再新增/更换；只是示例图选上装。十语种现行文案在 `survey_parts_copy.py`，覆盖旧 TOP_COPY。接收选项通过 `sync_parts_forms.py` 原ID更新，不重建表。
- 历史映射保留 preference_aliases / reason_aliases；新版 b/part 是配件能力，不把旧上装文字读成 unknown。现有回答均为QA；后续汇总保留原文与时间，只统计窗口内非QA回答。
- 到期关表：`close_survey.py` 设置十份 Google Forms isAcceptingResponses=false 并私有get复核。当前任务 `TavernLegendSkinSurvey-Close-202611140338`，Ready；触发边界北京时间14日11:38，Windows报告下一运行11:38:38。该执行存在分钟内调度偏差及本机在线、用户会话和Google授权依赖，StartWhenAvailable并失败重试。页面和结果资格仍按固定UTC秒边界判断；迟到回答不计有效结果。已禁用本任务先前因时区命名产生的重复定义，未删除任何任务/文件。
- 任务用 pythonw 和无窗口子进程，当前提前触发验收 LastTaskResult=0、not_due、只有1个启用任务，没有提前关闭正式表。机器证据 `qa-window/task-verification.json`。不得把“电脑不关”当可用性保证：还需持续联网、不休眠、预览/隧道进程与用户会话正常；Quick Tunnel无连续5天服务保证。
- 验证：`qa-window/ui-verification.json` 验120小时、结束边界、到期页面和阻止构造POST；`backend-verification.json` 在独立QA表验证相同关表动作后真实匿名POST被Google拒绝且未新增回答；正式十份表当前仍接收。`qa-languages/latest.json` 是新配件标签在现行公网URL的10/10实提读回。首个简中导航超时未发POST，已仅重试该项，不重发成功项。`gui-evidence-window-parts.json` 为当前界面证据。
- 公网地址保持不变。静态只读源服务支持固定端口和源文件原子更新，不重启隧道；运行状态 `public-tunnel/preview-state.json` 已更新当前源指纹和PID。外部云新文案/版本证据 `qa-window/external-homepage.md`、`external-ready.txt`。内网两条旧链接同步更新。

## 当前文案约束（2026-11-09）
玩家端不展示 AI/辅助生成等制作方式说明；十语种统一只说明概念示意、非上线承诺及上装为配件替换示例。当前文案真源 survey_parts_copy.py；qa-no-ai/verification.json 记录当前公网版本十语种可见文本及桌面/手机验证。稳定题目/选项、接收表单和五天期限均未改。公网、内网两旧地址及单文件发布包已同步。

## 现行公网托管与接管（2026-11-09）

唯一分享地址为 https://tavern-legend-survey.web.app/ 。保留既有界面、十语种、Google Forms IDs/历史回答及固定五天期限；未执行用户已暂停的图片压缩/访问优化。Google项目 calm-repeater-489707-n1 未绑定账单（Spark免费）；用户已亲自完成独立gcloud登录与Firebase条款确认。新建项目因组织权限拒绝，故在已有且有权限的项目添加Firebase并创建独立站点，不改Workspace OAuth配置。

维护入口 firebase-hosting/deploy.py：Google官方REST部署、仅发布public-release/index.html，gcloud凭据保存在SDK自身目录，脚本只在进程内取token。状态deployment.json包含site/version/release；脚本重复运行复用同一版本，不重复创建站点。源SHA变更需先按新的文案/页面修改完成验收，再显式准备新版本状态，不能把旧验收沿用成新版本。firebase.json供CLI工具接管。

验证：qa-immersive/verification.json当前url为Firebase，十语种页面、1440/390/320适配、一次匿名实提→真实Google回执→私有四字段读回通过。firebase-hosting/qa/source-check.json验证远端正文与源SHA一致。独立Globalping美国HTTP200，国内四个抽测节点三通一失败；不可据此保证国内手机流量直连。公司网络浏览器的实提不等于外部节点实提。原临时隧道与内网地址保留追溯，未停止/清理。

期限仍为2026-11-14 11:38北京时间。页面到期停止填答，统计按固定UTC截止过滤；Google接收端一次性关表任务仍运行在本机，届时需电脑/登录/联网及gws授权正常。固定托管只消除网页对电脑的依赖，并未把关表任务迁到云。

## ⚠️ 现状（2026-11-17）
- 11-14 11:38 关表任务**失败**：gws OAuth `invalid_grant`（token 过期），`qa-window/production-close.json` status=retry_required ⇒ 十份表单可能仍在收；截止后回答靠 withinWindow 排除。
- `survey-responses.json` 本地快照停在 11-09 15:14，41 条全是 QA（isTest=true），**0 条真实回答**。
- 恢复步骤：按 memory `reference_gws_cli.md` 重新 `gws auth login -s sheets,drive`（drive scope 足够读 Forms responses）→ `google_forms.py read` 汇总 → 补跑 `close_survey.py` 关表。
- 教训：一次性定时任务依赖 OAuth，5 天窗口内 token 会过期；下次设定时任务前先刷新授权，到点后核 `production-close.json` 状态。

## ✅ 结果（2026-11-17 重授权后拉取，已补关表 status=closed）
- 有效回答 40 份（窗口内 40，迟到 0；QA 41 份已排除）。B 部件替换 18（45%）> A 整套配色 11（28%）> 无明显偏向 10（25%）> 不好判断 1。
- 语种：en 32 / de 4 / es 2 / fr 2；其余六语 0。日期：11-10 占 32 份（发布首日后集中），之后几乎停。
- 选 B 的主因 part 10 / custom 8；选 A 的主因 color 6 / cohesion 4。
- 补关表命令：`close_survey.py --window survey-window.json --state forms-state.json --log qa-window/production-close.json`（三参数必填）。
