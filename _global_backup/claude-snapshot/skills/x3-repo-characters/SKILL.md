---
name: x3-repo-characters
description: >-
  X3 角色（55 可招募英雄 + 53 NPC）身份 / ID 串法 / 立绘 Spine 语音 DK / 配置的对照入口——包装 x3-project 仓内 skill `x3-characters`（指向 AIDocs/characters 单角色档案）。
  触发：提到任一角色名（霍普金斯、贝拉、阿米娜、兔女郎、金海商会…）、Hero 1001~1058、Role 1~58、DK_Role_F_<n>、DK_Role_Spine_<n>、DK_Img_C_H_<n>、voice_<1000+n>、
  查英雄ID、这个英雄是谁、写角色对话/台本、画角色立绘/CG/行军表情前对人设、皮肤/养成/招募商店涉及的角色。
---

# x3-repo-characters（薄包装，真源在仓里）

**真源**：`C:\x3-project\.claude\skills\x3-characters\SKILL.md` → 单角色档案 `C:\x3-project\AIDocs\characters\<角色>\README.md`（写法规范 `CHARACTER-DOC-SPEC.md`）；海妖另有 `C:\x3-project\AIDocs\Siren\Profiles\`。
真源里的相对链接（`../../../AIDocs/...`）都相对 `C:\x3-project\.claude\skills\x3-characters\` 解析，**从家目录读时手动拼成 `C:\x3-project\AIDocs\...`**。

## 记住的硬规则（读真源确认后再用）
- Role ID 与 Hero ID 严格差 1000（Hero 1001 ↔ Role 1）；DK 与语音编号跟 Role 走。
- 「机甲」只是海妖的代码代号，严禁进玩家文案与生图 prompt（R:x3_aidocs_index 海妖段）。
- 画角色前先开档案里已有的立绘看，别凭印象描述（F:reuse_asset_open_and_look）。
- 配置真源 `gdconfig/tsv/Hero__Hero.tsv`；本地仓可能落后，判线上用 `git -C C:\x3-project show origin/<分支>:gdconfig/tsv/Hero__Hero.tsv`。

## 关联
`C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` §一 A 组 · x3-media 生角色图时先过本 skill 再过 `x3-image-promptdesign`
