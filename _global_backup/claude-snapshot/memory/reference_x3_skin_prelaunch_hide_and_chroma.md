---
name: reference_x3_skin_prelaunch_hide_and_chroma
description: X3 新皮肤提前进分支时怎么藏（HeroSkin.ShowReq actvstart）、至尊换装(Chroma)属性会叠加须清零、克隆道具会带上别的节日 ObtainID
metadata:
  node_type: memory
  type: reference
  originSessionId: 232422f3-93a9-4219-8e65-b75b47360f94
  modified: 2026-11-30T07:32:57.799Z
---

2026-11-30 圣诞双至尊进 df 时核出来的规律（代码只读，没上实机）。

**1. 提前进分支的皮肤怎么藏**
- 做法：给 `HeroSkin.ShowReq` 加一条「活动开启」条件，`{"Op":"and","Args":[原条件,{"Op":"eq","Typ":"actvstart","Id":<AO>,"Val":1}]}`。
- 先例：提交 49745111722，黑五进 dev 前用这个办法藏了 104702/104004/104403。
- 判定代码：
  - `HeroMeta.Skin.cs:53-77`：已拥有的皮肤恒显示，未拥有才看 ShowReq。
  - `UIHeroInfo.Skin.cs:196`：皮肤列表按这个结果过滤。
  - `ClientConditionHandlers.cs:75`：活动开没开的求值。
- 售卖活动还没有号时填 `Id=0`。0 是不存在的活动，条件恒不满足，也就是一直藏着。必须登记恢复截止日，见 [[feedback_temp_hide_needs_restore_deadline]]。
- 只要藏传说皮：至尊和换装本身 IsHide=1，在 `UIHeroInfo.Skin.cs:185` 被跳过，只能从传说皮卡片点进去，传说皮藏了它们就一起藏了。ShowReq 不影响拥有判定，也不影响 AdvanceFromSkinID 进阶链。

**2. 换装（Chroma）行的属性要清零**
- `HeroUtils.Affix.cs:910 GetHeroSkinAffixInfos` 会把同一英雄所有已拥有皮肤的属性累加。换装照抄至尊的 PropNum/Power，集齐 3 款就等于拿 3 份至尊属性。
- 用户 11-30 拍板：换装只换外观，`PropType`/`PropNum`/`Power`/`buff备注` 全部留空（现役有 85 行无属性皮肤，导表器接受空值）。
- 黑五哈妮换装 103603 照抄了本体属性，那是史诗档的存量做法，不要再抄。

**3. 克隆道具行会带上别的节日的获取途径**
- 克隆模板 5304702 的 `Item.ObtainID=101915`，那是黑五福箱，克隆出来的新道具点「获取」会跳到黑五福箱。
- 新道具在售卖活动定下来之前，ObtainID 先清空。

**4. 换装的俱乐部互动**：三层互动没有 Chroma 回退，DK 要显式填，详见 [[reference_x3_heroclub_interact_mask]]。

**5. 大摆裙角色归一化**
- 俱乐部视频归一化时，脚部稳定窗口会被裙摆带偏，结果判成不纠正，人中途下沉 6~12px。
- 解法：把窗口收窄到只框露出来的鞋（`normalize_batch.py` 的 `TIGHT_SHOE`）。
- 位置：`KB/.../_补齐与进包_20261130/A_俱乐部/README.md`。

**6. 伸手动作脚底漂移 + 换装遮罩（11-30 返场换装 5 套）**
- seadance 做 touch_hand_high（向观众伸手）爱「前迈一步/前倾/踮脚」，脚底整体漂 6~13px，鞋窗相位稳定化纠不回；提示词加「鞋底贴原位、不迈步不抬脚不踮脚」也只救回一半 → 用 `foot_lock.py` 逐帧量鞋底整帧纵移锁死（只适用鞋底是最低点的角色，拖地和服/礼服不能用）。
- 拖地和服摆动时下摆会低于鞋底，「最低 alpha」脚底指标误报（LN 22px），要出鞋部对照图证明鞋没动。
- 换装遮罩继承原皮分区后要「人物内空洞按最近分区补齐」（换装轮廓更宽 + 原皮遮罩本身有暗部空洞）。
- 位置：`KB/.../_返场换装_补齐与进包_20261130/A_俱乐部/README.md`。

**7. 给老皮加换装（11-30 返场 5 套核出）**
- ☠配色珠会把同一原皮下所有 HeroSkinChroma 行都画出来，不看 IsHide/ShowReq（`UIHeroInfo.Chroma.cs:101-103`）→ 现役可见原皮的换装行一进分支就提前露出（含「获取」钮）。解法：换装行暂存表外（`D_配置/chroma_rows_staged.tsv`），上线再追加，登记恢复截止日；不恢复则买到也穿不上。
- ☠导表器判资源列看表头第5行注释含 `DK_`（`TableDefLoader.py:98`/`FieldDef.py:60`）；HeroSkinChroma.TransitionVideoDK 原注释没带 DK_ ⇒ 值以 DK_ 开头时导表直接抛异常（`RowObjTransform.py:66-71`）、也进不了白名单。已改注释为「DK_换装视频」。新增 DK 列先核注释。
- 老皮原色行(Sort=0)多数没有，加换装时要补。
- 换装锚点一律「原皮现役件图生图只改色」，效果图只当配色参考（GPT 效果图常改姿势/剪裁：凌霜正面化、弗莱彻加火枪赤脚）。

**8. 黑五黑金礼包壳（UIBlackGoldSkinPack）复用的坑**
- `UIBlackGoldSkinPack.cs:492` 每次打开都隐藏 `Root/BG`（Pack.BottomBg 写入点）⇒ 配的外框永远不显示，看到的是预制体写死黑金件；页签版底图是秋季长廊。换节日要改程序（!6423 主题表方案：按 BottomBg DK 查客户端主题表换 7 件+4 处字色），纯代码 DK 要 exportCode:1+Path 双写+DisplayKeyConfig 常量。

**9. 节日集卡册多本并存的写死点**（圣诞册 1081003 核出，!6425 修 C1/C2）
- `ResolveFestivalBookId` 取第一本已激活册、`UICardBookDailyPack.cs:299` 写死 1081002、鉴赏证权益 120 / 礼包 2081006 / 商店组 163 页签 1603/1602 写死；清单与建议在 `KB/产出-数值设计/X3_12月圣诞节/圣诞收藏册_20261130/README.md` 第三、十一节。
- 新 UI 大图入 `UI/Spirits/BlackGoldSkinPack/` 这类非图集目录：抄 .meta 模板时注意 maxTextureSize（模板 256 只适合小图标，大图改 2048）；原稿边长 >2048 先等比缩到 ≤2048 并同比改九宫格边距，否则导入被压缩、九宫格错位。
- 鉴赏证按册区分（!6427）：CardGallaryBook 表尾加 `BpPrivilege`/`BpPack`（proto 19/20，原尾 18 无后处理字段不挤号）+共用 `CardBookCertificate.cs`；☠服务端代码与带新列配置必须同批部署（新代码+旧配置=两列为 0=黑五鉴赏证奖励领不了）；新册还要改 Privilege 行、鉴赏证礼包 Privilege/IsOn、入口 ActivityBoundPacks、ChainPack「权益|权益价包」、商店解锁权益 5 处。
- 节日册商店换期坑（圣诞册核出）：页签 1603 是活动型，任一带商店 163 的活动开着就全显示 ⇒ 旧节日商品要限时（ShowType/ShowValue 挂 TimeCycle 到旧节日结束，别直接关，防配置先上把旧节日商店提前关）；页签 1602「购证专享」只看持有任一鉴赏证 ⇒ 旧证（时长 21 天跨期）能买新节日 5 折，用户 11-30 定新节日另开 1604+程序按册取（并 !6427）。 实现：不加页签列，证专享页签=本册 BpPrivilege 权益(PrivilegeType=2)的 EffectParam[0]（单一真源，防册表与权益不一致）；服务端 ShopMeta 无写死，靠 PrivilegeMeta.cs:240 解锁；新册=新 Privilege(EffectParam=新页签)+ShopCfg 克隆+ShopGroup 163 Content 追加。
