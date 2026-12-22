# D_配置 · 圣诞返场换装 5 套 + 凌霜换装直购（活动 C）配置台账（2026-11-30）

- worktree：`D:/X3Worktrees/xmas-reprise-df-20261130`（稀疏，基于 df 53b0cd35b12），分支 `feature/xmas-reprise-skins-df-20261130`（无上游）
- 编号见 `../规格与分工.md`「定号结果」。查重：df/master 本地 ref（ls-remote 核与远端一致）、dev 远端最新 37eed8207b8 经 GitLab API 读、20 个开着的 MR diff、本地 150 个最新远端分支。
- 本地导表：`D:/X3Export/xmas-reprise-20261130/run_export.py`，日志 `export.log`。

## 已落（未提交 / 见提交记录）
| 表 | 行 | 说明 |
|---|---|---|
| HeroSkin | 104305/104504/104206/103003/103004 | 克隆 103603；IsHide=1；PropType/PropNum/Power/buff备注 空（用户 11-30：换装无属性）；DK 按定号；CollectIcon/Txt/Frame 照原皮档位（凌霜/露娜/夜玫瑰=史诗 title3/bg3，弗莱彻=传说 title2/bg2）；DK_Spine 空（弗莱彻原皮用 Spine，换装走展示 SBS） |
| Item | 5304305/5304504/5304206/5303003/5303004 | 克隆 5303603；ObtainID 空；ObtainTips=暂无获取渠道 |
| Pack | 2081008 | 克隆 2081007（UIType8/PackType1/BuyCount1/Price116=$49.99）；DK 先占位 `DK_video_skin_pack_frost_xmas` / `DK_img_skin_pack_frost_xmas_cover` / `_frame`（等 B）；Tag 清空待 ROI |
| ActvOnline | 106154 | 克隆 106153（ActvType87，TC=0 iGame 后台上线不自动开，UIOverride=UIActvBlackGoldSkinPack）；GroupId 空（待定挂哪个圣诞入口） |
| Reward | 826843（行 16191120） | **只放了换装 5304305×1**，其余内容待数值 |
| Text | 31 行 | 皮肤名（=原皮现役译名+（换装名），照 103603）/档位/道具描述/获取提示/配色名/解锁提示/礼包名 |

## ⏳ 临时隐藏（必须恢复）
- **机制**：HeroSkinChroma 行暂不进 df（`chroma_rows_staged.tsv` 9 行：4 个原皮 Sort0 + 5 套换装）。原因：配色珠 `UIHeroInfo.Chroma.cs:101-103` 渲染整组 series、不看 ShowReq，一加行就在 104301/104502/104205/103001 这些现役可见原皮卡上露出新配色珠（带「获取」按钮）。换装 HeroSkin 行 IsHide=1，没有 Chroma 行时任何列表都进不去（`UIHeroInfo.Skin.cs:185`）。
- **恢复**：上线时把 `chroma_rows_staged.tsv` 追加进 `Hero__HeroSkinChroma.tsv`（配色值为初定，待从效果图取色）。☠ 不恢复 = 买了也穿不上（IsHide 皮无入口）。
- **活动 C**：ActvOnline 106154 TC=0，靠 iGame 后台部署才开（同黑五 106153）。
- **恢复截止日** = 各套上线前（凌霜随活动 C；其余 4 套等售卖渠道定）；最晚 12 月圣诞上线版本封包前。**负责人** = 本案。

## 11-30 用户 / 协调已定
- 三处偏离认可：换装表 9 行暂存不进 df（临时隐藏，到期恢复）、不加三层互动行、排行卡取景不配。
- 礼包 2081008 的鉴藏箱/自选箱/鉴赏星类道具全部用「圣诞节日收藏册」的道具（另一子代理在做，WT `D:/X3Worktrees/xmas-cardbook-df-20261130`）；拿到号前 Reward 826843 只放换装，回报率与 Tag 位置留空。
- 挂法照黑五：入口组、圣诞累充白名单、Tag 圣诞版。
- 原色值 / 5 套配色值等 B 的 hex 回填。

## ⛔ 挂法的依赖（11-30 查）
- 黑五 168「黑五狂欢」在圣诞的对应 = ActvGroup **10024「圣诞狂欢」**；黑五累充 100652（总累充）+ 100653~100656（罗盘累充）的对应 = **10072154 圣诞累充（克隆100652）**、**10072158 航海累充（克隆100653）**。
- 这三行只在 `feature/xmas-pkg1-reuse-df-20261124-b`（MR !6135，**Draft 未合**，df 上不存在）。在 !6135 合进 df 之前，本分支不能填 GroupId=10024，也不能改这两行的白名单（行不存在）。
- **处理（协调 11-30 定）**：本分支照常推进、先不挂，等资源 + 收藏册道具号到齐后：
  - 若 !6135（圣诞第 1 包，12-02 封包）**已合进 df**：本分支以 df 最新提交重建（row_sync，禁 cherry-pick / stash pop），补三处——106154.GroupId=10024；10072154、10072158 的 `RechargePointPackWhitelist` 追加 2081008——再走独立审查和 MR。
  - 若那时 **!6135 还没合**：先开不带挂法的 MR；挂法等 !6135 合入后单独补一个小 MR。

## B 资源入库（11-30）
- 24 件放进 WT（5 套 × 头像/立绘/卡/展示 SBS + 活动 C 礼包视频/封面/外框 + 凌霜切配色过场），.meta 抄现役同类（43_Skin01 三件 / honey_skin03_entrance_sbs / HoneyBlackGold_*），新 GUID；DK 24 个 Display/Path 双写（Role 15 / Video 7 / Other 2），白名单取本地导表产物。
- 活动 C 的 DK 名改用 B 交付的 `DK_video_skin_pack_frost_xmaspine` / `DK_img_skin_pack_frost_xmaspine_cover` / `_frame`（照 honey 先例 DK≠文件名），Pack 2081008 / AO 106154 占位已同步改名。
- 配色回填进 `chroma_rows_staged.tsv`（B 定稿；103004 副色按协调改金 #D9AE55，避免与原皮红撞）；104305 的 TransitionVideoDK=`DK_video_frost_skin05_chroma_transition_sbs`。
- ⚠ **切配色过场的白名单缺口**：代码 `UIHeroInfo.Chroma.cs:205-215` 用 `ToDisplayKeyAssetPath` 取路径，取不到就静默不播。HeroSkinChroma.TransitionVideoDK 列注释是「换装动画视频DK…」，**不含 `DK_`**，导表 FieldDef 不把它当资源列 ⇒ 不进 tableResInfo 白名单，打包也不收这支视频。恢复 Chroma 行时要么在该列注释补 `DK_`（gdconfig 表头改动），要么程序加 DisplayKeyConfig 常量；否则过场不播（不崩）。df 全表此列都空，无现役样本。
- ⚠ **活动 C 外框不显示**：按 B 核查，`UIBlackGoldSkinPack` 现有布局会隐藏 Pack.BottomBg 外框，实际显示预制体写死的黑金件。DK 照样注册；要露出圣诞外框需改程序，**待用户定**，本案不改代码。

## 表头修复：切配色过场进白名单（11-30，提交 e0c565cfc81）
- 规则：`Tools/table_exporter/export_types/TableDefLoader.py:98` 取表头第 5 行（index 4）为注释；`FieldDef.py:60` `isRes = comment.find("DK_") >= 0`；`RowObjTransform.py:66-71` 值以 DK_ 开头但列非 isRes ⇒ **导表直接抛异常**（所以不修的话，暂存行一恢复就会导表失败，而不只是过场不播），isRes 且值非空 ⇒ 登记进 tableResInfo。
- 改动：HeroSkinChroma 第 5 行 TransitionVideoDK 列注释「换装视频DK」→「DK_换装视频」（照 HeroSkin「DK_皮肤头像」写法）。
- 副作用核查：现有 8 行（103602/103603/101707~09/104007~09）该列全空 ⇒ 不登记、不报错；注释还会进生成 proto 的注释文本，不影响字段。
- 验证：临时把 `chroma_rows_staged.tsv` 9 行追加进表导表 exit 0，tableResInfo 含 `DK_video_frost_skin05_chroma_transition_sbs`（日志 `D:/X3Export/xmas-reprise-20261130/export_with_staged.log`），验证后已还原，暂存行不进 df。

## 活动 C 礼包内容（11-30，提交 e0c565cfc81）
- Reward 826843 照 2081007/826181 结构：换装 5304305×1、圣诞鉴藏自选宝箱 230023×1（←鉴赏自选宝箱 230014）、圣诞鉴藏宝箱·橙 230025×5（←感恩鉴赏宝箱·橙 230016）、钻石 1002×25000、VIP 点 2022×250。鉴赏星 230024 黑五礼包里没有对应项，不放。
- 回报率（x3-numerical-design「相对守恒法」：同款同量只换皮 ⇒ ROI 不变）：收藏册道具是黑五同位克隆（开包奖励组 827001~004 / 自选 CustomCard 2330003 星级逐位照抄），所以 ROI = 2081007 的 **2700%**，Tag 填 `2700%`。可核算部分：换装 500000 钻（Item 钻石价格列，同 5303603）+ 钻石 25000 + VIP 点 250×200=50000 = 575000 钻 ÷ ($49.99×500=24995) = 2300%；剩余 ≈400% 为两类箱子（黑五口径，箱子无钻石标价，未独立复算）。
- ☠ 依赖：230023/230025 在收藏册分支（c2161560234，未推）。本分支单独导表会报 Item 依赖缺失；验证用本地临时分支 `verify/xmas-reprise-plus-cardbook-local`（合入收藏册，不推）导表。合 df 顺序：收藏册先合，或两者一起。

## A 俱乐部入库 + 外框换新（11-30）
- 提交 `40423f199ee`：45 支 sbs（5 套 × 9 动作，1620×1080/30fps/无音轨）+ 5 张遮罩（896×1200），meta 抄 RoleF1017_101704 模板、新 GUID；按文件名约定加载，无配置改动。
- **LN（104504）touch_body_high 脚底偏差 22px：协调 11-30 认可，不重做**——和服下摆甩到鞋底下方造成误判，木屐实际没动（证据 `../A_俱乐部/qa/LN_touch_body_high_feet_vs_hem.jpg`）。
- 提交（外框）：`FrostXmasPine_PopupFrame.png` 同名换成 B 新版 983×2430（内部不透明版，非 `_镂空版`），DK `DK_img_skin_pack_frost_xmaspine_frame`、meta/GUID 不变；旧 983×1600 作废。⚠ meta maxTextureSize=2048（照 honey 模板），Unity 导入时长边缩到 2048（约 828×2048），按 UI 拉伸显示；**协调 11-30 定：维持 2048 不改**——导入后约 828×2048，弹窗显示 720×1780，分辨率仍有富余、清晰度够；该图不进图集，省内存。外框以外 7 件由 !6423 带图注册。
- 103004 副色维持 #D9AE55（金）。

## 合 df 顺序（协调 11-30 定）
- 收藏册分支（c2161560234）先合，或与本分支一起合；本分支单独在 df 导表会因 230023/230025 缺失失败。
- !6135 合入后补挂法（106154.GroupId=10024；10072154/10072158 白名单加 2081008），再整分支走独立审查 → MR。

## 需要用户 / 协调拍板（历史，已处理见上）
1. **圣诞鉴藏箱不存在**：Item 里没有圣诞主题鉴藏/鉴赏宝箱（现役只有黑五/感恩的 230012~230017、自选 230014）。活动 C 内容的箱子部分没填。
2. **HeroClubInteract 不加**：四款原皮都没有三层互动（HeroClubInteract 只有基础行 DressCfgID=0），换装若加专属行会让三层按钮出现但没有互动视频 = 黑屏。俱乐部 9 支基础动作按文件名约定加载，不需要配置。
3. **RankCard 不加**：四款原皮都没有 RankCard 行（走默认取景），按「沿用原皮」= 不配。
4. 活动 C 挂哪个入口（GroupId）、累充白名单要不要追加 2081008（黑五追加进了黑五累充 100652~100656）、Tag 角标。
