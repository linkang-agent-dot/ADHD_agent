# 两款俱乐部资源 → master MR 交付

审核者关心：仅带哪40文件、是否与df已验版一致、何时生效。

已提交 [MR !5939](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5939) → **master**；状态opened/mergeable，**未合并**，交zhangli合。

- 分支：`feature/club-two-skins-master-20261120`
- Commit：`716260d67c26d370faf61de518400757c9fae59a`
- 基座：`e07709a9491e80ed2f70203490a6302f83a4cc64`（本轮建分支前新fetch的origin/master）
- Worktree：`D:\X3Worktrees\club-two-skins-master-20261120`，稀疏包含/.agents/、hooks与检查脚本，当前工作区干净；保留，不删除。
- 文件数：40新增＝18支SBS mp4＋2张点击遮罩＋20.meta；GitLab MR changes已逐路径回读，精确等于payload_expected_files.json。

103603哈妮黑金、101705赛米拉原来缺专用俱乐部基础动作和遮罩，现役加载规则会回退原皮。资源内容来自df已验提交 `9f87b21ea052c908d305f993d02d5674f2393a91`，每个原Git blob单独读取；媒体只从已验payload取实际字节并先核df LFS OID/大小，stage和commit后再次核40个blob完全等于df。未cherry-pick df提交，未带无关代码/配置/DK。

## 已验证

- 172项离线检查通过：40精确Git blob、20 LFS OID/大小及native bytes、20不变GUID；18支1620×1080/H264/yuv420p/30fps无音轨完整解码，2张PNG可解码。
- 当前master加载源码按RoleF英雄_皮肤_动作_sbs.mp4及皮肤mask拼路径；HeroClubVideo/Club images既有目录收集、按皮肤分bundle及R8可读遮罩导入规则兼容，不需要新增DK/配置/代码。
- commit/pre-push均走正常hooks，未用--no-verify或闸门跳过开关。LFS20对象处理成功，DK objPath/atlas等push闸正常放行。
- `git ls-remote`真实远端、GitLab branch API与本地HEAD三者SHA一致；MR API回读标题/正文内容、source/target/40新增路径/无自动合并正确。

## 未验证与发布要求

**未做共享Unity实机核（待leader排期）**，离线路径日志不是运行时日志。按两款各九动作及头/手/身体点击验证自己的加载路径。生效需zhangli合入master后随发版DLC构建/发布并更新ResourceMgr索引；本轮未构建/发布DLC，未动master/dev分支，也未合MR。

## 证据与接管

- `MR交付回执.json` / `mr_readback.json`：MR状态、SHA、40路径回读；不代表后续状态永远不变。
- `push_verification.json`：本地/ls-remote/GitLab三方SHA核对。
- `commit_verification.json`、`staged_exact40.json`：提交/暂存内容与df逐路径一致。
- `offline_validation.json`＋`validate_master_port.py`：本轮资源命名/媒体/源码离线验证；仅用于尚未commit的同范围暂存重验，不要在已提交工作区直接重跑暂存断言。
- `*_master_source.cs.txt`：本轮读取的master加载/导入/收集源码证据，未进MR。
- `commit_hooks.log`、`push_hooks.log`：正常hooks执行输出。
- `MR描述.md`：实际提交正文；`create_master_mr.py`先验远端SHA、同分支已有MR则只复核，不重复POST。

后续由zhangli合并；共享Unity验证继续由leader排期，不自行占用。
