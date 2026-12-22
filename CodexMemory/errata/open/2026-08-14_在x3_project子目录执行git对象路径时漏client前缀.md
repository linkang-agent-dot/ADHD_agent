# 在x3-project子目录执行git对象路径时漏client前缀

- 日期：2026-08-14
- 现象：git rev-parse ref:Assets/...失败并提示实际路径是client/Assets/...。
- 根因：把shell工作目录相对路径误用于git tree对象路径；git对象路径始终相对仓库根。
- 处理：所有git show/rev-parse <ref>:<path>使用client/Assets/...仓库根路径。
- 状态：已修正

- 再犯 2026-09-01：诊断磁盘时把worktree的git-dir输出当作common仓库git目录，直接读取主仓.git报不存在

- 再犯 2026-11-02：check_dk_integrity同时给--ref和--client返回FATAL退出2。

- 再犯 2026-11-02：在KB证据目录执行固定ref的git grep报unable to parse object

- 再犯 2026-11-04：离线重算中猜GuildGift__GuildGift.tsv，冻结ref查表失败，未写仓库

- 再犯 2026-11-05：验收员报告两次在C:\x3与C:\x3\gdconfig只读rev-parse失败。

- 再犯 2026-11-10：从节日分支读取猜测的ActvFishingGame表路径失败，正式钓鱼配置仍在独立基线提交

- 再犯 2026-11-25：根AIDocs/common-rules路径不存在，文档在client/AIDocs或需物化

- 再犯 2026-12-01：审查候选对象时，先用猜测的 UIHeroInfo.SkinChroma.cs 查询发生路径不存在；后续 Git rev-parse --path-format absolute 被本机 Git 拒绝。
