本 MR 已按用户改路线由 **!5101（df11独立内容整支三方合入dev，非WIP）取代**。旧目标dev_festival不再交付，现关闭!5080，避免两条路线并行。新MR头SHA `96122229abbe414b3543c3e638d074ab0c6571c4`，远端已核；L1～L4/全量ExportTable exit0/五库离线编译0错，独立复核8/8。新MR待leader验收，尚未合dev。

资源空文件告警复核：以实际 Git 对象为准，两个资源均非空，不存在这两处 LFS 内容丢失。

核对了旧 !5080 头 `78c7462db5955955b86a2ec529c0da3997478967`、新 !5101 头 `96122229abbe414b3543c3e638d074ab0c6571c4` 及 df11 源 `ae67b836e7ebcb83242fe025e1bb83565d832ecc`，三树每个资源及meta完全一致。

| 资源 | 实际字节 | Git blob | meta GUID |
|---|---:|---|---|
| Fx_zhucheng_Haitun_tiaoyue02.anim | 302,905 | bc7777f100f423acf41870389d4f730dd496a7c7 | 95e7704340a4eee45adcc0018f615170 |
| JuneSuit2025All.prefab | 1,450,388 | 5ea7b1587ad9772d4c4f0a500dcdce198d5409e1 | ec578994eb7340cdaf5366b1de20af83 |

两者都以 `%YAML 1.1` 开始，不是 Git LFS pointer。动画含 AnimationClip、对象 `!u!74 &7400000` 和曲线段；prefab 含158个Unity文档、41个GameObject、58个Transform。controller 第67行实际为 `m_Motion: {fileID: 7400000, guid: 95e7704340a4eee45adcc0018f615170, type: 2}`，与动画meta及对象一致。

[动画对象](https://git.tap4fun.com/x3/x3-project/-/blob/96122229abbe414b3543c3e638d074ab0c6571c4/client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.anim)、[controller引用](https://git.tap4fun.com/x3/x3-project/-/blob/96122229abbe414b3543c3e638d074ab0c6571c4/client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.controller#L67)、[套装prefab](https://git.tap4fun.com/x3/x3-project/-/blob/96122229abbe414b3543c3e638d074ab0c6571c4/client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab)。

因此“diff里为空→实际资源为空”的判断不成立；未改动资源。该检查证明Git内容及该引用完整，不代替Unity播放/视觉验收。完整机器证据：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\df11单独合入dev_20261104\resource_empty_claim_audit.json`。
