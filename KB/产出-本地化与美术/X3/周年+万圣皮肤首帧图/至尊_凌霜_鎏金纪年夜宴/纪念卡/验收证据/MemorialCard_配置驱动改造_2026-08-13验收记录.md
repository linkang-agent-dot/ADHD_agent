# MemorialCard 配置驱动改造验收记录（2026-08-13）

## 结论

- `MemorialCard` 内容字段、`MemorialCardLevel.UnlockContents`、84/85/87 数据迁移、导表校验和客户端去硬编码已接通。
- 赛米拉 85 保留投放，未删除；运行态已从 Lv1 逐级升至 Lv6。
- 84 当前没有通过正式验收的第二动态资源，因此按执行单约束保持 `DK_Dynamic2` 和 Lv6 `UnlockContents` 为空；不以候选件伪装正式资源。

## 自动验证

- `python -m unittest Tools.table_exporter.tests.test_memorialcard_content -v`：8/8 通过；包含未知图片/视频 DK 阻断反例。
- `python ExportTable.py`（工作目录 `Tools/table_exporter`）：exit 0；`protoc 编译成功`；`generate localization bytes success`。
- `i18n_leak_audit.py --prefix Text_MemorialCard_Content_`：0 block。
- 导表读取客户端 `Display_Memory.asset` / `Display_Video.asset` 真源，新增内容字段引用未知 DK 时直接阻断。
- Unity DebugUtils MCP 最终重编译：`success=true`，`hasErrors=false`。
- 15 个新增图片/视频 DK 均同时存在于 Display、Path 和 `tableResInfo.txt`；Unity 日志无“未被配置表使用”错误。

## GM + Unity 运行态

测试服：本地 3080；玩家 `28297`。服务端实体等级/数量为权威，每次升级实际收到返回码 `0`。

| 卡 ID | GM 初始态 | 逐级解锁 | 满级资源交互 | 回忆剧情与背景 |
|---:|---|---|---|---|
| 84 | Lv1 / 100 | Lv2 回忆Ⅰ；Lv3 第二卡面；Lv4 回忆Ⅱ；Lv5 第一动态；Lv6 无新增（无正式第二动态） | 第二卡面 DK 命中；第二面动态按钮隐藏；第一面视频根节点激活 | `840101/840201`；背景分别命中 `DK_img_memorial_card_84_memory1/2` |
| 85 | Lv1 / 100 | Lv2 回忆Ⅰ；Lv3 第二卡面；Lv4 回忆Ⅱ；Lv5 第一动态；Lv6 第二动态 | `DK_img_memorial_card_85_face2`；第二面视频根节点激活 | `850101/850201`；背景分别命中 `DK_img_memorial_card_85_memory1/2` |
| 87 | Lv1 / 100 | Lv2 回忆Ⅰ；Lv3 第二卡面；Lv4 回忆Ⅱ；Lv5 第一动态；Lv6 第二动态 | `DK_img_memorial_card_87_face2`；第二面视频根节点激活 | `870101/870201`；背景分别命中 `DK_img_memorial_card_87_memory1/2` |

Lv1 的四个/五个入口均显示锁态且不能提前使用；满级锁态全部解除。85/87 的解锁反馈标题依次显示配置中的回忆标题及通用第二卡面/双动态文案。

## 运行时修复记录

1. 修复客户端缺少 `Cysharp.Threading.Tasks` 引用导致的编译错误。
2. 补齐 18 个解锁反馈 UI 本地化键，消除运行时裸 key。
3. 补齐 15 个 DK 到导表依赖清单 `tableResInfo.txt`，解除 Unity DisplayKey 使用校验对正式资源的拦截。
4. 截图复核发现第二卡面状态下按钮裸露 `Text_MemorialCard_Content_FirstFace`，补齐 16 语键、全量重导并运行态复验为“第一卡面”。

## 截图

- `MemorialCard_84_MaxLevel.png`
- `MemorialCard_85_MaxLevel.png`
- `MemorialCard_87_MaxLevel.png`
- `MemorialCard_85_FirstFaceButtonFixed.png`

## 合入节日分支（2026-08-14）

- 配置仓先将 `dev_festival` 反向吸收到来源分支，再以真实 merge commit 正向合入；目标提交 `2e0e50baf5e6e369ae44e8ecef389a688c6cf8fa`，远端 `origin/dev_festival` 已核验一致。
- 客户端同样完成反向吸收和正向 merge；目标合并提交 `75d0b011aaf384032b980f56d9c7f08026ab9e20`，Jolt 机器人随后生成 `5bb807e2b0764cfe658acdd0a47b2f421bb7bb9f`，且合并提交是远端最终 tip 的祖先。
- 配置冲突决策：84 按执行单保留凌霜并替换旧马戏节弱档；85 赛米拉和 87 柳柳继续投放；节日分支已润色的通用解锁文案被吸收；剧情 CG 保留配置驱动 DK。
- 合并审计：cell 级违规 0、Text 新增重复 key 0、Text key 丢失 0；清理了被替换的旧 84 剧情标题重复键。
- `dev_festival` 全量本地 `ExportTable.py` exit 0；Jenkins `X3导配置 #2711` 为 `SUCCESS`，解析出的配置分支与代码分支均为 `dev_festival`。
- 原客户端主工作区 486 项在途修改保持未覆盖；合并在隔离 worktree 中完成。

## 节日分支合入后修正（2026-08-14）

- `#2711 SUCCESS` 后做产物语义复核，发现 `Text__Text.tsv` 被合并驱动横向拼接：表头由 27 列扩为 44 列，15 个语言缺少纪念卡标题，并误生成 `optional.bytes`。这说明导表 exit 0 / Jenkins SUCCESS 只能证明流程完成，不能替代多语言产物语义检查。
- 已从干净节日父提交重建 Text TSV，并按 key 合并 84/85/87 与通用解锁文案；新增导表阻断：重复语言表头、元数据列后的 `optional` 语言、非 key 列出现本地化 key 均直接失败。配置修复提交 `2f2f9884a089a2c636dddf3bdb9cfca47c07d8da`，节日分支合并提交 `c6ce375c8e15308e6b2b180157fc8937c6e4821f`。
- 修正后本地全量导表 exit 0，相关单测 11/11 通过；Jenkins `X3导配置 #2712` 为 `SUCCESS`。远端实际 LFS 产物 16/16 语言均含 `TXT_MemorialCard_Memory1Title_85` 及对应译文。
- 客户端误产物 `optional.bytes` 与 `.meta` 已删除并推送至 `dev_festival`，提交 `5de1beab8fa56dc69b0fde3867001d43bff5f9c1`；远端 SHA 已核验一致，i18n 目录仅保留 16 个正式语言 bytes。
- 3080 首次启动失败根因为新 `MemorialCardLevel.bytes` 搭配旧服务端生成类，日志报 `InvalidProtocolBufferException`。已在隔离节日分支工作树重新编译 Game/Map Hotfix 后启动；`26080/26081` 均监听，两端日志均出现 `Server Start Success`，启动成功标记之后无 protobuf/未处理异常。
- 本次修正后的 Unity/GM 可视运行态由用户手动复验；未在此记录中把历史截图冒充为最新合入提交的运行态证据。

## 主界面私密卡面术语修正（2026-08-14）

- 用户截图中的活动预览裸 key 并非远端配置缺译：配置与节日客户端产物均已有 16 语，实际原因是 Unity 主工作区仍加载 2026-08-13 的旧 i18n bytes。仅同步 16 个正式语言 bytes，经 `AssetDatabase.ImportAsset` + `LocalizationMgr.Update(cn)` 后，运行时 `Get` 已返回正常译文；没有复制整套 ProtoGen，也没有恢复 `optional.bytes`。
- 主纪念卡界面的 `Text_MemorialCard_Content_SecondFace` 已统一改为“私密卡面”，其余 15 语与预览窗 `Text_MemorialCard_Preview_PrivateFace` 保持一致；“切换动态”文案不变。Unity 运行时 `LocalizationMgr.Get("Text_MemorialCard_Content_SecondFace")` 实测返回“私密卡面”。
- 配置节日分支 merge commit 为 `ddd6ce4f77b5cfa5fc3e68218e13a06b707d973d`，远端 SHA 已核验一致；完整本地导表 exit 0，11/11 单测通过，双向丢行 0、cell 级违规 0、Text 新增重复/丢 key 均为 0。
- Jenkins `X3导配置 #2717` 为 `SUCCESS`；节日客户端机器人提交为 `ce42f3270237829673229f5144880858287cea93`。远端实际 LFS bytes 16/16 均含对应译文，且与 Unity 主工作区的 16 个 bytes 哈希逐一一致。
