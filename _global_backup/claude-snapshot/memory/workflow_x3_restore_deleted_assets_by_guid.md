---
name: workflow_x3_restore_deleted_assets_by_guid
description: X3 从 git 历史找回被「清理未引用资源」删掉的特效/资源时，必须按 GUID 判断哪些真删了、哪些只是搬了家，并放进资源归位后的标准目录
metadata:
  node_type: memory
  type: feedback
  originSessionId: c054217e-131b-4aa3-8e4e-8f13780c658d
  modified: 2026-11-05T10:36:41.181Z
---

从历史提交找回已删资源（`git checkout <删除前>^ -- ...`）之前，先做三件事，不要按原路径整批恢复：

1. **按 GUID 而不是按路径判断「还在不在」**：把依赖闭包里每个文件的 .meta guid 拿去当前分支的全部 .meta 里查。
   - 11-05 钓鱼 P2 水面特效：按路径判断有 44 个「没了」，按 GUID 只有 33 个真删；另外 11 个当时只是挪到 JuneSkin2025 / P2CityEffect / Res/Shader/FishingGame 这些目录，GUID 还在。
   - 重复恢复会产生重复 GUID，Unity 会随机给其中一份改 guid，引用就断了。
2. **查有没有「资源归位」类提交挪过目录**：X3 钓鱼 11-04 有 `4d1f9748d9f`，把 `Res/FishingGame/*` 挪进标准目录，为的是修 Android QA 打包的 Unbundled assets。按原路径恢复会把这个打包问题带回来。
   - 先用 `git show -M --name-status <归位提交>` 取出目录映射，按新目录落盘。
3. **LFS 文件写盘后要 `git lfs smudge` 成真实内容**，再核对暂存区里的 oid 和历史版本一致。

**Why:** 当天按原路径做找回清单，差点同时踩中「重复 GUID」和「Android 未打包」两个坑。在 `git checkout` 整批失败（清单带了 CRLF）之后、重新核对时才发现。

**How to apply:** 找回脚本照抄 `KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105/` 这单的做法：闭包 → GUID 对照 → 目录映射 → smudge → 门禁。
- 被代码通过 DK 常量消费的资源，会被清理工具当作业务引用而保留。所以找回后要接 DK（exportCode 1 + DisplayKeyConfig 常量），并在清理 README 里写明保留，防止再次被删。
- 相关：[[x3_client_merge_asset_loss]] [[x3_dk_registration]]
