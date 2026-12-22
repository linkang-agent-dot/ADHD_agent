# 海妖阶段奖改版（11-04）· 唯一入口

用户原话（11-04 看 650/1200 阶段录屏）：「阶段奖展示有大片空位，把通关那边的纪念卡拿过来，上面展示图片做大点，加上新海妖至尊版本的展示视频」。
用户拍板：**A 方案 7 档**；空出的 10 关**照相邻关补普通奖励**。

## 当前状态
- 配置 + 客户端代码：✅ 已提 **WIP MR [!5024](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5024)** → dev_festival_11，commit `af18ef83379`（基于 df11 `c2148abec3c`），can_be_merged，**用户点头前不合**。
- 本地导表：✅ 自有 WT `C:\x3p-wt-siren-stage-v2-20261104`（稀疏检出：gdconfig + 积分模板脚本/prefab + 校验需要的 DisplayKey/会所素材），`python -X utf8 -u C:\x3p-export-siren-stage-v2\run_official_export.py` exit0；警告只有 4 个会所皮肤素材缺（既有，无关）；tableResInfo 与 df11 完全一致。日志 `C:\x3p-export-siren-stage-v2\export.log`。
- 离线编译：✅ `showcase_compile.rsp`（引用主仓 Library 程序集，cwd=C:\x3-project\client 只读）0 错 0 警告，日志 `showcase_compile.log`。**不是 Unity 真编译**。
- 实机/录屏：⏳ 未做（共享 Unity 待排）。GUI 证据台账 `gui-evidence.json`，inspect 已过，finish 未过。

## 决策记录（为什么这么改）
| 模块 | 做法 | 为什么 / 被否方案 |
|---|---|---|
| 档位 | 6031 新增 603103~107：100/300/1000/1800/2400，原 650/1200 保留 | 卡按原关卡进度对应耗铲（盲挖代理：L10≈106铲、L20≈323、L30≈683、L35≈1009、L40≈1454、L45≈1852、L50≈2348），拿卡节奏≈原通关线。否：B 三档 650/1200/2400（界面仍空） |
| 纪念卡 | 2/4/4(+7天)/3/3(+永久)/3/4=23 张，来自 L5+10/15+20/25+30/35/40/45/50 | 总量 62 不变，成就礼包 39 张不动。交接单写的「通关线 25 张」实查是 23 |
| 空出的关 | L5~L50 十关照**前一关**同款普通奖励（冒险阅历/技能书/神秘金属/深海自选箱/缚饰自选匣等） | 用户选「补普通奖励」；否：留空 |
| 行号 | 85355/85356 两组行号重排 16190441~449 | 导表规则：同组行号必须连续；行号无外部引用 |
| 视频 | 106031.DK_Video = `DK_video_siren_gold_tiamat_coronation_idle_v5`（已有成品） | 用户 11-02「接已有成品」 |
| 视频播放 | 不走 Role 的 EffectDisplay，克隆 Role/VideoRoot 独立播不透明片 | EffectDisplay 把 DK_Video 当 SBS 透明片播，方片会被切半；照 `UIActvCumRecharge.RankShow` 海妖橱窗已验证做法 |
| 顶部放大 | 配了 DK_Video 才进展示模式：Top +300、Page 上沿 -300、ActvRank/UIBtnGift/UIBtnProperty（锚在 Top 上沿）同步 -300；视频整宽方片贴 Top 上沿 | 积分模板此前 0 个活动配 DK_Video ⇒ 其余积分活动零影响，布局逐项还原。不改共享 prefab |

## 换皮/复用
- 骨：`UIActvScoreTemplate.Showcase.cs`（任意积分活动配 DK_Video 即得顶部视频展示；加高量常量 `ShowcaseExtraHeight`）。皮：DK_Video、阶段档位与奖励。
- 配置脚本：`edit_cfg.py` / `edit_cfg2.py`（会话 scratchpad，已归档本目录 `_scripts/`）。

## 未完成（11-04 晚更新）
1. ~~实机录屏~~ 已完成，见下方「最新状态」。待海妖窗口验收 + 用户点头后合 df11。
2. 配置审查里的真问题（尤其 #1 成就礼包不出）由 leader 分派，不在本单范围。

## 11-04 晚 · 最新状态（优先于上文）
- **!5024** WIP，HEAD `208c9d4dc1d`（af18ef8 配置+展示模式 → 2fadd25 ActvRank 只改 y → b384c1f 用户意见：顶部+380、榜奖条只露 2 个、54006/54008 Subtitle=7d → 208c9d4 展示模式隐藏说明文本）。本地 ExportTable exit0；离线 csc 0 错；共享 Unity 真编译通过。
- **!5051** WIP（挖孔主界面无榜时关 RankHud → 入口居中），HEAD `90e1e7c9891`，目标 dev_festival_11。ActvType85 只有 108501(有榜，不变)/108502(无榜)。
- **普通版弹窗「资源不对」**：df11 资源无误（40020204.DK_Model=DK_Mecha_SeaDragon_Ordinary，Path_MechaModel/白名单齐）；是共享主仓旧（缺 prefab 与 MechaSkin 该格）→ 回退本体红龙原尺寸被裁。不改资源、不开 MR。
- **实机成片**（30978/本地3080，左游戏右说明，全片解码 exit0）：
  - `海妖阶段奖改版_界面三处与重登防重_ui_161337.mp4`（119.9s）：顶部视频+榜奖条下移只 2 个、650 档 7d 角标、普通版/至尊版弹窗小窗对照、挖孔入口居中（留白 261/261）、重登持久化、两次重放 Ack 1017003 拒绝。
  - `海妖阶段奖改版_真领2400档_挖格跨档_final_155101.mp4`（46s，同次连续采集截 58~104s）：GM 造 2399 → 真实挖格 2400 → 原生领取 → 收到纪念卡x4（Ack errCode0 subIds=[603107]）。
  - `海妖阶段奖改版_去掉说明文本_desc_163355.mp4`（21.8s）：说明文本已去、规则按钮可看说明。
  - 过程/作废片已移 `D:\KB_录屏过程稿\<同路径>`。
- **测试号影响（本地测试号，leader 认可）**：服务端只清过 30978@106031 allSubActivityFinished（领完自然回 true）；积分 1942→2400；603103~107 已领；铲 3373→3369（4 次真实挖格，未返还）；纪念卡 92 领到 7→23，已用 telnet 改回 7（3 级不变；纪念卡领后自动进纪念卡系统，背包不留，故不能 GMReduceItem）。测试号 32477 登录卡网关（socket 断开、3080 未收到 LoginReq），未排查。
- **坑（已写进代码注释/本 README）**：①单阶段积分榜点任意档都走一键领取 ClaimAll；②EventTriggerListener 要 PointerDown 后才认 Click；③加档后旧号补判不了=粘性标志 allSubActivityFinished，仅影响开服前已领满旧档的测试号，线上不受影响（配置先于活动开启）；④补判只走真实耗铲任务路径，GM 加分不触发；⑤ContentIndexIds 导表已按 AimScore 排序，档位 ID 顺序无所谓。
- **还原**：主仓 status 1318 与基线逐行一致、32 个文件 SHA 一致、两份 AllTableDataMd5 逐字节一致；3080 重载回原三表；Unity 重编回原码；共享 Unity 已交回 leader（runtime/交窗回执.json）。

## 配置审查（x3-config-review，台账 verify ✅）
台账 `KB\_自动流水\配置审查\20261104_1430\`：通过 189 / 不通过 59 / 不适用 173。去重后真问题（多为 108502 克隆遗留，非本单改动引入）：
1. 🔴 成就礼包组 AchievePack 121 TriggerParameter=108501 ⇒ 108502 开启不生成成就礼包：15 档付费包与其中 39 张纪念卡拿不到，本期纪念卡实际只有阶段奖 23 张（「62 张」不成立）。已复核 GiftMeta.AchievePack.cs:131。
2. 挖孔付费包（859 链/成就包/锚点包/存钱罐等 32 包）不在黑五累充白名单 100652~656。
3. 108502 与 108501 共用内容 8501：本单改的通关奖励也作用于 108501（已结束的首轮测试窗；重部署才受影响）；规则 40006 标题「海底探秘」、道具描述旧名。
4. 打捞币/铲 ItemRecycle 为空但文案写「活动结束回收」；上期剩铲可刷 106031 榜。
5. 「待审不得发布」备注未清；普通版 40020204 属性与传奇版相同且叠加，未放行。
6. 8501002 ObtainID 指向扭蛋币礼包；L100 奖励为 26 情人节皮、L61 备注与值不符；108502/106031 共用图标；101051 不在提单表。
- 误报已复核：16190442「永久皮被改成卡x4」= 为组内行号连续做的重排，85355/85356 组内容不变。
- 未核（需 QA/beta/提单）：跨服合榜、同分名次、拼图计数、服列表、提单对账。

## 产物目录（FINAL / 废弃）
- FINAL：三段 mp4（见上「实机成片」）；`gui-evidence.json`+`挖孔入口居中/gui-evidence.json`（finish+complete 通过）；`inspection.json`；`runtime/交窗回执.json`、`baseline_*`。
- 废弃/过程：5 段失败或作废片已移 `D:\KB_录屏过程稿\<同路径>`；`unity_compile.json`(首轮)被 `unity_compile_final.json` 取代。
- `_scripts/`：edit_cfg/2/3.py（在 df11 新 tip 上重放配置改动，重建分支用）、record_*.py（共享 Unity 录屏：运行时 DK 登记、PointerDown 三连点击、纪念卡按 MemorialCardMeta 核到账）、md5_lines.py（只改 AllTableDataMd5 指定行）、compose_claim.py（从同次连续采集截段重合成）、ptree.py/mkinsp.py（prefab 树导出→inspection）。
- 后续：成就礼包组 121 不触发 108502 → 已派 linkang-53（leader=linkang-c3 验收）。
