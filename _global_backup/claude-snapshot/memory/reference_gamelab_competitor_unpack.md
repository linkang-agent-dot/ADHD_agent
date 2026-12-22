---
name: reference_gamelab_competitor_unpack
description: gamelab（公司内网游戏包与美术资产站）查竞品拆包逻辑的用法与坑；SS 礼包折扣规则调研范例
metadata:
  node_type: memory
  type: reference
  originSessionId: 9db96598-52b7-45b1-b2c8-eb95db8c0e4c
  modified: 2026-11-26T14:03:12.869Z
---

gamelab = https://gamelab.tap4fun.com，skill 装在 `~\.agents\skills\gamelab`（`npx skills add git@git.tap4fun.com:skills/bi-web/gamelab-skill.git --skill gamelab`）。App Key 由用户给，只在命令里用，不写文件。

- 竞品「SS」= State of Survival，dir=`State_of_Survival`。有拆包产物：`package_tables/*.csv`（配置表 2858 张）、`lua_src/*.lua`（明文 xLua 11075 个）、`game_text/corpus_en_zh.jsonl`（中英文本+键名）。**查规则逻辑先搜 corpus 找键名 → 再按键名/表名下对应 csv 和 lua**，比看 UI 快得多。
- ☠ UI 成品的 `/assets/ui/download` 接口和 `/files` 详情接口对部分成品返回 404「这个成品不存在」；改用列表里的 `main_url` 直接下。
- ☠ Git Bash 下用 Windows python 打印 URL 会带 `\r`，curl 报「Malformed input」，先 `tr -d '\r'`。
- ☠ 别按名字批量拉 lua（用户会叫停）；先列清单只拉文件名带关键词的那几十个。
- 范例：KB `产出-数值设计\X3_月卡会员化_券载体_20261113\SS折扣券调研_20261116\README.md`（SS 打折券 = 原礼包+券礼包双 SKU、默认勾选用券+不用二次确认）。
- ☠11-19：APKPure 拦机器下载——mac13 上 GET 直接 HTTP403/0 字节，本机 Range 分段下到 ~598MB 后新分段也 403（Dark War code1636）。别绕 403；竞品新包优先走 gamelab 已有包 / 游戏官方 DLC 索引（Last War 348 根用官方热更索引 8 秒取 10 包可行）。
- Last War 主城原 DLC 材质是 **URP**：内置管线/只改 RenderPipeline 标签离线渲染全粉；在独立 D 盘工程接本机现有 URP 包、不改原材质即正常（11-19 主城窗 01a1f32a，管线见 交付暂存\A主城_20261119\接管_续做.md）。原机位 CIL 45/0/0、FOV10。
- 11-24 gamelab 整天 502 时的本地兜底：SS 纪念卡牌全套表（souvenir_card_* csv + souvenircardmodule.lua + corpus）在 `KB\产出-数值设计\X3_节日集卡册搬运\竞品集齐后机制_证据_20261119\State_of_Survival\`；SS itemlist / iap_platform / get_more 在 `D:\gamelab_cache\State_of_Survival\probe_20261116\tables\`。☠SS 的 IAP 礼包表没缓存 → 卡包价格要等 gamelab 恢复后按道具 id 211649~54/213285/213286/213296/214227 反查。分析结论见球星卡案 `竞品_SS纪念卡牌与MarvelSnap_20261124.md`。
- 11-26 gamelab 502 时 Dark War 表可离线自解：原分包 `D:\gamelab_cache\_awm\20261119\darkwar_dynamic\darkwar_a276c8c706d0\install_time_pack.apk`(1631) → UnityPy 取 `datatable_config_luatxt_<首字母>_*.bundle` 的 TextAsset(文件头有 `UnityRaw` 前缀,从 `UnityFS` 处切) → 去掉 magic 后的 0x03 → lupa(lua54) 执行得 `{index,data}`；中文文本在 `datatable_lang_localization_*.bundle`。脚本+盲盒表样例=`D:\KB_录屏过程稿\_D盘直写\产出-数据分析\竞品核查_20261126\`。Last War 原 XAPK 已清，离线解不了。
- 11-24 竞品「有没有代码」的口径：拆包只拿得到**客户端 lua + 配置表**。`lua_src_entries.json`/`package_tables_entries.json` 只是包内文件索引，本地不一定下过，要按索引再拉。cpp2il 的 `DiffableCs\*.cs` 只有类名、字段和方法签名，没有方法体；**服务端逻辑一律拿不到**，只能用规则文案加配置表反推。例：SS 交易所有约 60 个 auction*.lua 和 11 张 auction*.csv，11-24 时未缓存。

**11-26 用户：「gamelab 用不了了」**。竞品核查改成两步：①先翻 `KB\竞品节日限定知识库\`（DarkWar/LastWar 目录，以及 `真机验证\` 下 11-17~19 的启动检查和取证记录）里有没有现成录屏或截图；②不够再用 awm 借 worker 上的 Android 手机登游戏实机看。实机看不到配置表原值，「表里写死」「权重多少」这类结论只能标「概率公示是否支持」或「未核」。

**12-01 gamelab 不可用时取竞品「界面图」的兜底**（球星卡界面调研）：①SS 官方 YouTube 教程视频（如 Card Collection = QPsRVHmKOEI）在 Chrome 观看页把 `<video>` 挪到 body 固定铺满 → `currentTime` 跳帧 → zoom 截图存盘（嵌入页会报错，广告等它过去）；②fandom wiki 用 `api.php?action=query&list=allimages&aiprefix=Card` 找大图再 `prop=imageinfo` 取 URL；③腾讯 lol.qq.com 往期活动页未登录也能渲染框架，可用页面自带 art-template（`template('resultCardTpl',数据)`）填假数据看结果弹窗样式，产出里要标「模板假数据」。产物=球星卡案 `竞品界面_20261201\`。

**12-01 大富翁「格子升级」竞品源**（异族大富翁表现调研，产物=`KB\产出-数值设计\X3_12月圣诞节\异族大富翁_包装方案_20261124\格子升级表现调研_20261201\`）：Last War=`D:\gamelab_cache\last_war\probe_20261116\tables\rich_man*.csv`(exp=1|5|12、7组×26格、2025圣诞group7)+`lang\zh_CN.json`(snow_season_*/richman_*)；WOS=Tundra Adventure(包内alias 2421)+联动版`activity_linkage_monopoly_chequer.csv`(含boss攻击次数格)。YouTube截帧更稳的做法：**不要挪 `<video>` 节点**（会 readyState=0），改为 drawImage 到顶层 fixed canvas 再 zoom 截图；单次 JS 里 seek>4 帧易 45s 超时→每次 2~3 帧；暂停状态下前贴广告不走，先 play 静音等完再 pause。

## 入口与鉴权（合并自 reference_gamelab_competitor_unpack，2026-12-01）
- 站点内容：游戏包（竞品/自家，可下包解包查配置逻辑）+ 美术成品 + Quixel 素材库。(原 gamelab)
- 请求头 `Authorization: Bearer <App Key>`；Key 由用户发「请用 gamelab skill 访问 gamelab」那段话给出（11-16 那把有效到 2026-12-16）；☠Key 不写进 KB/提交/外发。(原 gamelab)
- 11-16 首用：让 e3 下 SS 包解包，**只查礼包折扣券规则逻辑**（数据结构/发放/使用/会员挂钩），用户明确「不用查表现」。关联 [[feedback_x3_coupon_discount_selection_rules]]。(原 gamelab)
