# D_配置 · 圣诞双至尊配置台账（2026-11-30）

- worktree：`D:/X3Worktrees/xmas-supreme-df-20261130`（稀疏，基于 origin/dev_festival 3a81715aac9），分支 `feature/xmas-supreme-skins-df-20261130`（已解除上游跟踪）
- 提交：`4786e7fd606` 配置 / `443071814a1` B 资源+DK / `147e8ade42f` C 的 4 支 CG + HeroSkinCGPlayer 映射（101707→samira_skin07，104007→alicia_skin07）；A 俱乐部待交付
- 离线编译：`D:/X3Export/xmas-supreme-df-20261130/csc`（改后）与 `csc_base`（改前，overlay HEAD 版）错误集合完全一致，均 45 条存量（工具引用的旧 TFWCore GameTime/GameQuality、SDKPayV3 DLL 与 df 源码不匹配），HeroSkinCGPlayer.cs 0 错
- 本地导表：`D:/X3Export/xmas-supreme-df-20261130/run_export.py`（官方 ExportTable.export_tables，cwd=WT/gdconfig/Tools/table_exporter，X3_CLIENT_ROOT=WT/client），exit 0，0 error；警告=367 条 protoc unused import + HeroSkin-Club 8 款「遮罩与 9 支视频全缺」（等 A 交付）。日志 `export.log`。

## 编号（全部 df/dev/master + 近 120 个远端分支查重为空）
| 表 | 新增 | 说明 |
|---|---|---|
| Hero__HeroSkin | 101706~09、104006~09（8） | 模板：传说=104702，至尊/换装=104703 |
| Hero__HeroSkinChroma | 101707/104007 基础行 Sort0 + 换装 4 行（6） | 基础行必需：`HeroSkinChromaData.GetSeries(skinId)` 以本皮自身行为入口，缺则不出配色珠 |
| Hero__HeroSkinRankCard | 8 | 暂照同英雄现役：1017=101705(1.211/-34.4/142.3)，1040=104004(1.211/34.6/74.4)；资源进仓后再测算 |
| Item | 5301706/5304006 传说；5301708/09、5304008/09 换装；5301711/12、5304011/12 至尊组件；82069~74 铭牌 | 5301707/5304007 不用（至尊默认靠组件解锁，照模板 ObtainItemID 空） |
| PlayerTitle | 349~354 | 3 品质，Buff 2000/1000/500 照黑五 |
| PersonalizeAvatarFrameCfg | 10234/10235 | 照 10099 |
| HeroClubInteract | 67~72（至尊默认+换装各 1 行） | 换装行不加则穿换装时三层按钮不显示（`HasSkinOwnInteract` 判据） |
| Text | 96 行 16 语种 AI 译 | |

AdvanceCost：101707=`5301711|5301712|82069`，104007=`5304011|5304012|82072`（璀璨冠进第 3 件）。

## 关键决定（为什么）
1. **换装行显式填默认至尊的 DK**：`LayerVideoPath`、`DK_Interact*LockedFirstFrame`、`DK_InteractBackground`、`DK_Background` 都只读当前穿戴皮肤的 HeroSkin 行，代码里没有 Chroma 回退（UIHeroClub.InteractLayer.cs 1059/1186/1413）。三层互动视频注册 DK `DK_video_heroclub_<角色>_<至尊>_interact_*`（照 hopkins 103402 写法），默认+换装 3 行都填。
2. 展示 SBS 改名 `<角色>_skinNN_entrance_sbs.mp4`，DK `DK_video_<文件名>`（照现役 elina/adina 至尊）。
3. 铭牌道具图标在 `ItemIcons/NewExtra`，属 AtlasItmeIcons 分页族 → 登记进 P10（pre-commit atlas-paging 闸要求）。
4. 赛米拉英文名 samira、节日前缀 xmas（B 交付口径，照现役）。

## ⏳ 临时隐藏（11-30 用户拍板，必须恢复）
- **机制（照现役先例）**：HeroSkin.ShowReq 加 actvstart 条件。先例 = 提交 49745111722「黑五内容进dev前屏蔽：英雄皮 104702/104004/104403 ShowReq 加『预购106911在开』」；判定代码 `client/Assets/Scripts/Entity/Player/Hero/HeroMeta.Skin.cs:53-77`（IsHeroSkinVisibleInList：已拥有恒显示，未拥有按 ShowReq 求值）→ `UIHeroInfo.Skin.cs:196` 皮肤列表过滤；actvstart 求值 `Entity/Player/ClientConditionHandlers.cs:75`（该 cfgID 名下无在开活动=未开启）。
- **改动**：`gdconfig/tsv/Hero__HeroSkin.tsv` 行 101706、104006，列 `ShowReq`（0-based 21）
  - 旧值：`{"Op":"ge","Typ":"player_level","Val":10}`
  - 新值：`{"Op":"and","Args":[{"Op":"ge","Typ":"player_level","Val":10},{"Op":"eq","Typ":"actvstart","Id":0,"Val":1}]}`
  - Id=0 = 不存在的活动号，恒为「未开启」⇒ 未拥有者一律看不到；不依赖任何圣诞活动的开启时间（圣诞礼物工坊 10072201 等开得早于皮肤上线也不会提前露出）。
- **恢复**：把 Id 0 换成圣诞皮肤售卖活动的 AO 号（照黑五先例，活动开了才显示），或恢复旧值。
- **恢复截止日** = 圣诞活动上线前（日期待定，先按 12 月圣诞上线版本封包前）；**恢复负责人** = 本案（圣诞双至尊配置）。
- **联动**：至尊 101707/104007、换装 101708/09/104008/09 都是 IsHide=1，英雄页列表直接跳过（UIHeroInfo.Skin.cs:185），只能从传说皮卡片进入（进阶页签 TryGetAdvancedHeroSkinID 反查、配色珠挂在至尊基础行）⇒ 藏传说皮即一并藏住 8 款。ShowReq 不影响拥有判定与 AdvanceFromSkinID 进阶链（已拥有恒显示），不会触发「至尊缺前置传说皮显示锁」。

## 11-30 用户拍板（已定）
- 审查走方案 c：主会话另派独立子代理逐行审 diff，不跑 build_review.py、不改 skill。
- 俱乐部 17 支接缝/脚底不达标的视频先合，以后同名替换（不动配置）。
- 传说皮 101706/104006 俱乐部素材由俱乐部 agent 补，主会话安排入库。
- ShowReq actvstart Id=0 先这样（协调方向用户说明）。

## 审查修复（11-30）
- Item 5301706、5304006 的 `ObtainID`（0-based 10）：101915 → 空。原因：克隆模板 5304702 时带进了黑五福箱的获取途径（ItemObtain 101915），玩家点「获取」会跳黑五福箱。空值有现役先例（5304711、5302211 等组件道具），ObtainTips 仍为「暂无获取渠道」。
- **待办**：售卖活动定了以后新建圣诞的 ItemObtain 行，回填这两格（换装道具 5301708/09、5304008/09 视售卖方式同样回填）。
- **换装 4 行只换外观、属性清零（用户 11-30 拍板）**：HeroSkin 101708/101709/104008/104009 的 `PropType`/`PropNum`/`Power`/`buff备注`（0-based 12/13/14/16）
  - 旧值：赛米拉 `220002`/`15000`/`180000`/`射手攻击 <color=#82b03d>{0}</color>`；爱莉希雅 `220003`/`15000`/`180000`/`斗士攻击 <color=#82b03d>{0}</color>`
  - 新值：四格全空。照现役无属性皮肤填法（101703、101705 等 85 行三列皆空），导表接受。
  - 至尊本体 101707/104007 不动（220002/220003、15000、180000）。

## ✅ 合入 df（11-30）
- 传说皮俱乐部 2 套入库 `d0165aec3a6`；导表「会所素材齐全」，DK 检查增量 0。
- df 前进 96 笔后 Text 表纯文本 3-way 冲突（GitLab 无 tsv 驱动）⇒ 以 df tip ace1f73382b 重建：tsv 用 x3_row_sync_branch（不一致 0 处），客户端文件 df 未动直接取源提交；Item/Text 逐行多重集校验 = df + 本案新增，无多无少。重建提交 `9db39bc5224`；源分支备份本地 `backup/xmas-supreme-df-20261130-r1`（d0165aec3a6）。
- MR !6417 https://git.tap4fun.com/x3/x3-project/-/merge_requests/6417 ，pf-robot AI 审查「无问题」，`x3_mr_wait_review_merge.py` 合入，merge commit `53b0cd35b12`。描述原文 `mr_description.md`。
- 生效（x3_mr_effect_check.py，输出 `D:/X3Export/xmas-supreme-df-20261130/effect_6417.txt`）：服务器 **热更**（同步配置：HeroSkin/Item/PlayerTitle/AvatarFrame/HeroClubInteract 有 s 列）× 客户端 **发 DLC**（310 个 Res 资源 + HeroSkinCGPlayer.cs 热更程序集 + 8 张表 c 列/多语言），两边同一次上线。df 无 webhook，X3导配置 构建未跑（按功能开发规则未触发 jolt）。未发 DLC、未部署。

## 待办（MR 里列）
- 获取途径：皮肤/组件/铭牌在哪卖未定；ObtainTips=「暂无获取渠道」/「圣诞活动获取」占位；传说皮已临时隐藏（见上节），上线前恢复。
- Chroma 基础行配色 #C9D7E8/#A9DCF2 为占位，待美术定。
- RankCard 取景待资源进仓后测算。
- 换装行 UIHeroName/CG/分享卡按 AdvanceFromSkinID 判至尊，换装态不走至尊字样样式——待实机确认是否接受。
- A 俱乐部 54 支 + 6 遮罩待交付。
- 现役遗留：RankCard 表 101705 重复两行（非本次引入）。

## 工具（本目录）
`xmas_supreme_config.py`+`xmas_supreme_i18n.py` 落表；`build_spec_B.py`→`spec_B.json`→`place_and_register_dk.py` 放资源/生成 meta/双写 DK；`atlas_p10_add.py` 图集登记。
