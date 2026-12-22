## 26 圣诞双至尊皮肤：赛米拉 101706~09 / 爱莉希雅 104006~09（配置 + 资源，进 dev_festival）

以 df tip 为底重建（非 cherry-pick）：tsv 用 row_sync 按行 key 逐字节搬（不一致 0 处），客户端文件 df 侧未改动、直接取源提交；numstat 与源分支逐文件一致。
用户 11-30 授权只合 df，dev / master 不提。

### 改了什么
| 类 | 内容 |
|---|---|
| 皮肤 HeroSkin 8 行 | 传说 101706/104006；至尊默认 101707/104007（AdvanceFromSkinID=传说，AdvanceCost=组件|头像框|璀璨冠铭牌）；至尊换装 101708/09、104008/09（IsHide=1，只换外观、属性清零；三层互动视频/首帧/边框/背景显式填默认至尊的 DK——代码无 Chroma 回退） |
| 换装 HeroSkinChroma 6 行 | 101707/104007 原色基础行（Sort0，配色珠入口必需）+ 换装 4 行 |
| 道具 Item 16 行 | 传说皮 5301706/5304006、换装 5301708/09/5304008/09、至尊组件 5301711/12/5304011/12、铭牌 82069~82074 |
| 铭牌 / 头像框 | PlayerTitle 349~354（3 品质 ×2）、PersonalizeAvatarFrameCfg 10234/10235 |
| 俱乐部互动 | HeroClubInteract 67~72（至尊默认 + 换装各一行，否则穿换装三层按钮不显示） |
| 排行卡 | HeroSkinRankCard 8 行（暂照同英雄现役取景） |
| 文本 | Text 96 行，16 语种 AI 译 |
| 客户端资源 | 2D 派生 24、展示 SBS 8、三层互动视频 6、首帧/典藏标/卡框/背景/互动边框 14、头像框 2、铭牌 6、组件图标 2、铭牌道具图标 6（登记进 AtlasItmeIcons_P10）；DK 68 个 Display/Path 双写 + tableResInfo |
| CG | DownloadVideo/HeroSkinCG：samira_skin07 / alicia_skin07 的 obtain、promo 共 4 支；HeroSkinCGPlayer.SkinCGPrefixes +101707/104007 |
| 俱乐部 | HeroClubVideo 72 支（8 款 × 9 动作）+ Club/images/mask 8 张遮罩 |

临时隐藏：传说皮 101706/104006 的 ShowReq 加 `actvstart Id=0`（恒未开启），未拥有者在皮肤列表看不到；至尊/换装 IsHide=1 只能经传说卡进入，一并藏住。先例 49745111722（黑五 104702 等）。

### 验证
- 本地 ExportTable（WT 内官方 export_tables）exit 0、0 error；HeroSkin-Club「会所素材齐全」
- `check_dk_integrity.py --ref HEAD --base origin/dev_festival --fail-incremental` BLOCKING/WARN 增量 0
- pre-commit 全过（含 atlas-paging），未用 --no-verify
- 离线 csc：HeroSkinCGPlayer.cs 0 错；改前改后错误集合一致（45 条为工具引用的旧 TFWCore/SDK DLL 存量）

### 独立审查结论
无 blocker；3 条 warn 已修或已补：传说皮道具 ObtainID 误带黑五福箱 101915 → 清空；换装 4 款属性与至尊叠加 → 清零（用户拍板）；传说皮可见门槛 → 临时隐藏。

### 待办
- [ ] **恢复隐藏开关**：101706/104006 ShowReq 的 Id 0 换成圣诞售卖活动 AO（或恢复旧值）。截止 = 12 月圣诞上线版本封包前；负责人 = 本案
- [ ] 获取途径回填：售卖活动定后新建圣诞 ItemObtain，回填 5301706/5304006（换装道具视售卖方式）；铭牌/组件 ObtainTips「圣诞活动获取 / 暂无获取渠道」为占位
- [ ] 占位待定：Chroma 原色底色 #C9D7E8/#A9DCF2、RankCard 取景（待测算）、获取文案
- [ ] 12+5 支俱乐部片待替换（同名换文件，不动配置）
- [ ] 实机验证「传说卡 → 至尊 → 切换装」：三层互动/首帧/边框、配色珠、换装态名字样式（UIHeroName/CG/分享卡按 AdvanceFromSkinID 判至尊）
