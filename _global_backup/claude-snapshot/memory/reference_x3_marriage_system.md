---
name: reference_x3_marriage_system
description: X3「结婚系统」(用户也叫婚纱系统)代码在哪、上线没、怎么判上线；别和26情人节婚礼主题混
metadata:
  node_type: memory
  type: reference
  originSessionId: fece6937-c7c9-4537-8cf3-bad1066ab6a6
  modified: 2026-10-14T07:01:53.409Z
---

X3 结婚系统 = 提交前缀「X3NEW-结婚系统」，只在 **origin/dev_wedding** 分支（作者 hehaofei，09-14~09-24 共 13 个提交）。
功能：心动日记 UIHeartDiary / 心动时刻 CG（HeroMeta.HeartMoment）/ 海誓录 UISeaVow / 誓约红包 / 俱乐部背景切换（HeroMeta.ClubBg）/ 缔约后对白 / 开婚标识 MarryOpen。只改代码，**没改 gdconfig 配置表 ⇒ 没有新增 Pack/iap**。

2026-10-14 实查：没合进 master/dev/dev_festival（`git branch -r --contains` 只有它自己），⇒ 未上线，查不到付费数据。

**Why:** 用户问「婚纱系统上线后付费」，按关键词搜 KB 和配置表全空，按 git log --grep 才找到。
**How to apply:**
- 再问的时候先重查有没有合进主线：`git branch -r --contains origin/dev_wedding`，再在 master 里 grep `MarryOpen`/`UISeaVow`。合进去了才去数仓按合入后的发版日期查。
- 名字容易混的：26 情人节（AO 102236 BP「为誓言而战」/ 105011 许愿池 / Pack 210717 誓言之门 / 永恒誓约·赛米拉皮肤 / 婚礼邀请函 Item 1137）是**婚礼主题的节日**，不是结婚系统。
- 搜 X3 新功能要不要先看 git log：KB 和配置表都搜不到的新功能，先 `git log --all --grep=<中文名>`

关联 [[reference_x3_project_repo]] [[project_x3_hero_interact_affix]]
