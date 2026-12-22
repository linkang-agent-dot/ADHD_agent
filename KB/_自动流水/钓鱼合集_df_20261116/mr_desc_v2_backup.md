## 钓鱼 3749 合集（df）
把四个来源并进一个 MR，从 origin/dev_festival f9770d31dbd 开分支。
- 代码、资源：按提交搬。
- tsv：用 row_sync 搬行。
- 不带导表产物（i18n bytes 等）。

⚠ **规则说明页还要再改一轮**：用户觉得版式丑，要照「奇观女神」规则重排（绿色【】小节标题 + 编号短条 + 黄色高亮）。中文稿等用户确认后再追加到本分支，**追加之前不要合**。

### 四个来源各带了什么
| 来源 | 内容 | 本 MR 的处理 |
|---|---|---|
| !5566 `feature/fishing-final-review-df-20261113` @7e769316604 | cd75c5cc9ed：图鉴品质图、存钱罐切档、完整收线结算、3 段新视频、7 个新 DK；5b9f/revert/7e76：世界榜改 3 小时加速（Reward） | 1831434388c：35 个文件直接取 cd75 的版本，blob 逐个比对一致；`tableResInfo.txt`、`DisplayKeyConfig.cs` 两边都改过，三方合并，只追加了 cd75 的 15 行。9d94c9230a2：Reward 按 da6b..7e76 的净差 row_sync，44/32 与源一致 |
| 本地 ba54a886593 | 图鉴等非钓鱼领奖隐藏鱼币摘要（3 个 .cs） | 2e057cb3f40：三方合并，无冲突 |
| 本地 60a99413c7f | 规则说明与通用收益表（RankColumn.cs + Text 22 个新 key） | 2e057cb3f40：`UIActivityFishGame.RankColumn.cs` 的规则窗口函数和 cd75 冲突，**取 60a9 版本**（11-16 的新规则页取代 11-13 的旧规则页；cd75 对这个文件的改动全在这个函数里，合后与 60a9 逐字节相同）。Text 用 row_sync 搬，22/1 与源一致 |
| `feature/fishing-scene-v7-20261110` @119253b9db2 | 存钱罐金猪 / 底座、V7 视频、倍数按钮底图 | **跳过**：全部 17 个文件的 blob 已在 df（DK 条目也已在） |

### 校验（都在合集 WT 里跑）
- 本地 ExportTable：exit 0，三项签名齐全，0 个 Exception。
- 客户端离线编译：7627 个源文件，**0 错误**，305 条警告。
- DK 增量门禁（`check_dk_integrity --base origin/dev_festival`）：新增 BLOCKING 0、WARN 0。
- row_sync 基线检查：Text 23 行、Reward 67 行都等于基线，0 冲突。

### 需要关注
- **两个视频码率超策略**（上限 6000kbps）：
  - `FishingGame_AminaEnterReel20261113Video.mp4`：7.49M
  - `FishingGame_AminaReturnIdle20261113Video.mp4`：6.69M

  这是作者原素材，合集不改内容，本地提交时只跳过了视频检查。要不要压，由作者在源头处理。

### 发布方式
- 客户端：只有 C# 和资源，按 DLC 下发（能不能只发 DLC 未核）。
- 服务端：Reward 配置改动随导表下发，不涉及服务端代码和协议。
- MESSAGE_VERSION：不涉及。
