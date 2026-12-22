---
name: x3-daily-rank-grouping
description: "X3「远航战备/Voyage Prep」(ActvType48 日常小榜 TRIGGER_TYPE_DAILY_RANK) 跨服分组机制——每4h换主题重新洗牌分组、80/20混服；客诉\"被移到别的海域榜\"先读"
metadata:
  node_type: memory
  type: reference
  originSessionId: fef0d851-8660-4fb5-b6a4-dd9b968d368d
  modified: 2026-09-24T02:22:35.091Z
---

**活动**：ActvOnline 104801「远航战备」(英文 Voyage Prep)，Type=48，ContentID=4801，RankID=615(type12跨服)。主题轮换在 `ActvDailyRank__ActvDailyRank.tsv`(4801 → 480101~480111 英雄升星/研究加速/…)。

**机制（代码真源 `client/Assets/Scripts/CSSharedHotfix/Common/Utils/ActivityHotfixUtils.DailyRank.cs` + `server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityDailyRankMeta.cs`）**：
- 开服后+1天起，每 `ActvDailyRankStageDuration=4h` 一个阶段，每阶段 `RankBegin`：先结算上一阶段发奖邮件 → `MatchRankPlayer` **全体 Shuffle 重新分组、积分清0**。
- 每组 `GroupDefaultNum=100` 人；相邻两服配对，每组 = **80%(`GroupServerPct`) A服 + 20% B服**；尾数<100人进混合 independent 组(serverRanks[0])。
- ⇒ 96服玩家每阶段约 20% 概率被分进「95服为主」的组，榜上大部分名字显示 #95 —— **设计行为，不是 BUG**。
- 客户端榜只按自己 groupId 拉(`ActivityDailyRankGetRankInfoReq`)，行上显示各玩家服号(`showServerName:true`)。

**☠疑似真坑(2026-09-24 读码发现，未运行验证)**：`ActivityDailyRankPlayerInfo.CopyFrom` 会拷 score/isFake；GameServer 每日 OnDayUpdate 只把在线玩家留进 ActivityPlayerIds，离线玩家次日首次登录会再发 `ActivityDailyRankNewPlayerInfoNtf`(score=0) → Center 已有该玩家 → **CopyFrom 把本阶段积分覆盖成0**，直到下次涨分才被 UpdateScoreNtf 补回；若登录后本阶段不再涨分即掉榜/丢奖。

**客诉定位法（通用，本案踩坑）**：自动建单把玩家英文活动名意译成中文去搜（"Voyage Prep"→"航海之路/航海准备"）⇒ 策划层、研发层都搜不到。正确做法＝拿玩家原话里的英文名去 grep `gdconfig/tsv/i18n/Text__Text.tsv` 的英文列 → 命中 `TXT_ActvOnline_ActvName_<AO号>` → 反查 ActvOnline 拿到 Type/ContentID/RankID → 再搜代码。

来源案：X3NEW-3575（客诉 AI-40351）。结论：主诉是设计行为；CopyFrom 积分清0 那条待经办人用 center 日志（`MatchRankPlayer` / `UpdatePlayerInfo playerId:2748158`）确认。

**谁写的/谁动过（2026-09-24 git log）**：原作者=linzhangming(2025-11-06~11-17，X3-12885/13013/13092/13096/13122；CopyFrom 与"跨天在线重新放入center"均出自他)；之后只有 zhouyaoxu 2026-06-24 合服归并(TryRebuildOnMerge) + zhanghan/chenbaocheng/wangpeng 的静态检查/池化类改动，**近期无人动分组逻辑**。配置(104801/ActvDailyRank/ConstCfg 小榜参数)自 2026-05-21 转 tsv 起未改过。
