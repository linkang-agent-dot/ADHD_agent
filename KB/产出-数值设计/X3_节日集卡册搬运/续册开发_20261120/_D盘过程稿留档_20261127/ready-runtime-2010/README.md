# Ready前实机补验

受众关心：三轮养成与关闭开关是否实测、录像边界、共享环境是否恢复。

新QA32842/MVID c3bf312a，R1→R2→R3真实领奖，两续轮同2R养成无外显；余卡5→4→3，券/币/未开包/首次与BP保留。实际重放无多发，第3轮封顶。客户端和服务端本地开关1→0后已有R3档、奖励和限时券不变，无入口，关闭页无遮挡。

- [最终连续录像](集卡册续册_三轮与关闭开关_连续实机_边界标注版.mp4)：358.167秒/7938连续原帧22.2fps；自看+全片解码0。
- [视频自验](video-review-v2.json)、[分步时间点](recording-timeline-v2.json)、[GUI台账](gui-evidence.json)。
- [R2净增](r2-reward-delta.json)、[R3净增](r3-reward-delta.json)、[关闭后状态](off-r3-after.json)、[服务端开关回读](server-book-off-dump.log)。
- [源指纹](tested-source-fingerprints.json)和录前overlay为实际被测源；tested-source是录后归档副本，不借其mtime当录前文件。
- [最终还原](最终还原回执.json)：9748文件/8016偏好/原MVID/HEAD/index/status等九项true，Game/Map原cmd重启，Center未动，owner=leader。
- [Ready回执](ready-receipt.json)、[AI重触](ai-retrigger-receipt.json)、[AI当前状态](ai-current-state.json)、[最新目标无交集证明](latest-master-target-delta.json)。

边界：233.7～323.1秒换号尝试仍复用QA32842，检疫开场明确橙色不计验收。首轮关闭态与重连引用前轮证据；旧DLC实包/已购BP/自然到期不冒称新验。领奖时同cfg/到期的旧11券+新4券聚为15，原断言误把“保留”写成数量完全相等；已用原始前后数据核实净增4、旧键非递减，不重发领奖请求。

原帧、原始片、首版视频、备份与过程全部保留。后续不再触共享环境。

审查接管：master !5957新AI904306“无问题”，已指定zhangli；df !5948新AI904305经完整框架回调重定向链核为误报，[证据回复904318](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948#note_904318)已发布并回读，待leader复核。[精确源码/日志证据](ai-callback-evidence.json)、[回复原文](df-ai-callback-reply.md)、[回复回执](df-ai-callback-reply-receipt.json)。未为误报改代码，原测试和录像源指纹不变。
