# 异族大富翁 · 三只 Boss 上盘预览

窃礼雪怪、冰霜胡桃夹子统领、霜角坎卜斯已用本批交接的真实 Meshy 模型和动作，在同一张 16 格雪国棋盘上对比。仅用于确认造型、尺度和动作。未引入圣诞己方角色，不改 `DK_Role_M_47`，预览中不画己方棋子。Lv.4 不另起新模型，也不包含在本次预览内。

- [34.8 秒预览 MP4](D:/CodexEvidence/MonsterMonopoly_20261125/BossPreview/boss-board-preview.mp4)｜[三只并排图](D:/CodexEvidence/MonsterMonopoly_20261125/BossPreview/boss-lineup.jpg)
- 视频顺序为雪怪 0:00、胡桃夹子 0:13.3、坎卜斯 0:24.1。每只看待机、反击、受击、技能动作和击倒。H.264，540×960，24fps，836 帧，全片解码通过。预览未接战斗、计数或伤害，不是游戏实录。
- 预览使用干净棋盘及 16 格坐标与建筑源件，模型高度以站立帧一次归一，动作期间不动态缩放。逐一验源大小与清单 SHA 前缀，产出[完整 SHA 与动作时长回执](D:/CodexEvidence/MonsterMonopoly_20261125/BossPreview/render-receipt.json)。只选交接清单内的新 Meshy GLB，不用 delivery 根目录旧版 `*_animated.glb`。

## Unity 接线与未验项

1. [已校验导入清单](D:/CodexEvidence/MonsterMonopoly_20261125/BossPreview/unity-import-plan.json)区分 3 个主 FBX 与仅抽 Clip 的动作 FBX。生成物进 D 盘 feature WT，动作母 FBX、重复网格/贴图不进入最终包。每只模型单独 DK，P2 建议号不可直接用于 X3。暂未分配 DK、导表或修改活动启用值。
2. 当前客户端真实链路为 `ActvMonsterMonopolyMonster.DK` → `UIActvMonsterMonopoly.ApplySnapshot` → `Board/BossModel` (`ModelDisplayConfig`) → `InternalModelManager` → `ModelLoadAnimationTools.PlayAnim`。后者按**根节点** `IPlayableCtrl` 名称取状态，Animator 单挂不会响应。沿现役 `AnimPlayableCtrl` / `TransitionAssetWrapper` 接 exact 小写 `idle`、`hit`、`attack`、`castskill`、`die`。`in` 源缺失，先用 idle/简短进场，不等新动画。
3. WebGL 实测三个 `idle` 均为 0.033 秒站姿，不应当作有呼吸的循环。胡桃夹子、坎卜斯可试 `stance` 作为战斗待机，雪怪先保站姿。GLB 实测攻击 2.5 秒、受击 1.67 秒、倒地 3 秒，实际 FBX Clip 时长仍待 Unity 核验。现有播放队列普通事件只等 180ms，原样接入可能导致连着受击/换盘截断关键动作。先实测命中点和闪断，按表现定关键帧的等待，不照搬全长，也不改服务端结算节奏。
4. 共享 Editor 放行已撤回。未导入 Unity、未改共享主仓或功能分支，未触发构建或部署。放行后先生成 3 个候选 Prefab 与 TransitionAsset，核骨骼/材质/相机，确认反击、受击、死亡换怪不丢关键帧，再按后续资源接冰、火、破防箭、重击、封格等正式表现。只看本预览不能判原生接线通过。
