# B_UI小件 · 圣诞双至尊 UI 小件补齐 + 改号副本（2026-11-30）

编号以 `../规格与分工.md` 为准：赛米拉 101706~09 不变；爱莉希雅整体 +1（旧 104005~08 → 新 104006~09）。
撞名检查基准：`origin/dev_festival` 3a81715a（`git ls-tree -r --name-only ... -- client/Assets/Res`）。

## 目录
| 路径 | 内容 | 状态 |
|---|---|---|
| `renamed/` | **68 件进包副本**，已用新号和仓内命名（manifest 每条都有建议仓内路径） | FINAL |
| `manifest.json` | 每件对应的源路径、新名、建议仓内路径、实测规格、对应配置列、参考的现役件、撞名结果 | FINAL |
| `01_铭牌道具图标/icon_global_xmastitle_{samira,elysia}_{radiant,gold,silver}.png` | 第 1 项新出的 6 张，256×256 RGBA，已过 verify_transparency | FINAL |
| `01_铭牌道具图标/_gen_raw/` | GRFal gpt 绿幕原图，每张 2 选 1，都选 v1；`_contact.png` 是候选总览 | 过程稿 |
| `01_铭牌道具图标/_params/` | prompt、task_id、GRFal 返回结果、后处理记录 | 过程稿 |
| `02_互动边框修贴边/*_fixed_1000x1600.png` + `alpha_四边实测.json` | 第 2 项修完的边框和四边 alpha 实测 | FINAL |
| `_对照图/铭牌道具图标_现役万圣vs新圣诞.png` | 现役万圣 adina 3 品质和新出 6 张并排（深底、浅底各一组） | 验收用 |
| `_对照图/互动边框_修前修后_品红底.png` | 修前修后对照（品红底，能看出半透明） | 验收用 |

## 关键决定（为什么这么做）
- **赛米拉在仓里的英文名用 `samira`**：1017 的现役资源都叫 samira（`samira_skin05_sbs.mp4`、`voice_samira_*`），df 里没有一个 `semira`。源文件写的 semira 已经统一改掉，配置的 DK 名也要跟着用 samira。
- **节日前缀用 `xmas`**：照现役 hw（万圣）/ bf（黑五）/ anniv（周年）的写法。头像框 `Img_Player_AvatarFrame_xmas_<角色>_supreme`，铭牌 `img_Activity_xmas_title_<角色>_<品质>`，铭牌道具图标照万圣的 `halloweentitle` 写成 `xmastitle`。
- **三层互动视频用 `RoleF{hero}_{skin}_interact_{layer}_sbs.mp4`**：现役至尊 102204 / 104303 / 104404 / 104703 都这么命名，HeroSkin 第 29~31 列留空，走代码里的回退命名（`UIHeroClub.InteractLayer.cs: LayerVideoPath`）。另有一种 DK 驱动的写法 `video_heroclub_<角色>_<id>_interact_<layer>.mp4`，现役 104004 等在用，两种都能播。
- **展示 SBS 用 `<角色>_skinNN_sbs.mp4`**：按任务给的例子命名。现役至尊（adina / celeste / elina 04）用的是 `_entrance_sbs` 后缀，配置 agent 可以按需要改名，DK 名跟着文件名走。
- **组件图标进包**（用户 11-30 拍板），推翻了 11-27 总清单里「不进包」的说法。
- **互动边框只改 alpha、不重画**：从四边往里洪泛，找出和四边连通、alpha≥200 的实底带和挂在上面的装饰，把这些像素的 alpha 改成 255。RGB 一个像素都没动，不裁边，不缩放。
- **铭牌道具图标**：两张参考图一起传，图 1 是现役万圣图标（定构图：小铭牌卡、右上角尖角、左上小饰、右下大冠），图 2 是本款 752×192 铭牌（定材质和配色）。让 gpt 出绿幕图，自己写脚本抠图去绿边（G 通道压到 max(R,B) 以下），再按现役 bbox 摆位，放在 240 宽的框里居中。

## 废弃（不复制、不进包）
- `05_至尊UI与进阶组件/06_player_title_semira_101707_752x192.png`
- `05_至尊UI与进阶组件/06_player_title_elysia_104006_752x192.png`
原因：单枚头衔框已被 3 品质铭牌 06a/b/c 取代。

## 不归 B 管
主画（工作稿）、俱乐部基础动作视频和遮罩（归 A_俱乐部）、CG（归 C_CG）。
