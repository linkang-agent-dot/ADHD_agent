# X3 公会远航赛 · 节日船皮肤（FINAL，2026-12-08）

入口：配置表 `ActvGuildRegattaShipSkin`（MR !6858 → dev_festival），机制见 memory `x3-regatta-ship-skin`。

| 目录 | 节日 | DK（ns=Activity） | 配置行 |
|---|---|---|---|
| xmas/ | 圣诞 | DK_img_Activity_regatta_ship_xmas_{1,2,3} | 938101 |
| cny/ | 春节 | DK_img_Activity_regatta_ship_cny_{1,2,3} | 938102 |
| val/ | 情人节（12-08 配置行已删，1~2 月统一用春节；图和 DK 留着备用） | DK_img_Activity_regatta_ship_val_{1,2,3} | ~~938103~~ |

- ✅ 12-08 晚用户过审：xmas/cny 的 `*_3.png` = 第二版 **FINAL，已进 MR !6858（ee1d000f589）**；val 的 `*_3.png` 是第二版但情人节已下线、未进工程。旧版留作 `*_3_v1.png`（废弃），圣诞冰晶版 `ship_xmas_3_v2ice.png`（废弃），旧版留作 `*_3_v1.png`；raw 与提示词在各目录 `raw_v2/`，抠图脚本 `post_keying.py`（末参 g=绿幕）。
- 每个目录的 `*_1/2/3.png` = **FINAL**（已进 client `Res/UI/Spirits/ActvGuildRegatta/`，进工程时文件名改成 `img_Activity_regatta_ship_*`）。4 阶不出图，复用 3 阶 + 程序光晕。
- 规格：400×400 透明，船底 y=356；1 阶 bbox≈(63,80,337,356)，2 阶≈(51,68,349,356)，3 阶≈(31,6,369,356)。新节日照这个规格出，代码不用改。
- 原始候选 / 提示词 / 后处理脚本：`C:\x3-project\AIDocs\alliance\mobilization\assets\generated_ui\ships_{xmas,cny,valentine}\raw\`（不是 FINAL）。
- 已知短板：圣诞 2/3 阶都是红帆；春节 3 阶红配红；情人节 3 阶船头像换成丘比特；春节/情人节 3 阶比万圣略矮。

## 美术过审 Demo（2026-12-08）
- 线上（需内网登录）：https://demo.tap4fun.com/regatta_ship_skin_review_7df96eb1/
- 源：`demo/demo_tpl.html`（模板）+ `demo/build_demo.py`（把 KB FINAL 图和万圣 stage 图、赛道图 base64 内嵌）。
  重出图后重建：`python demo/build_demo.py demo/demo_tpl.html <out>/index.html`，再注入登录闸门（`demo/login_gate.html`，插在 `<head>` 后）用 html-deployer 原名重传。
- 加新节日：模板里 `SKINS` 数组加一项（颜色/窗口照配置表抄），build_demo.py 的 `for k in (...)` 加目录名。

## 出图规律：3 阶必须换主色（2026-12-08 用户反馈「3-4 阶和 2 阶区分度不够」）
- 万圣线 2→3 阶是整船变身：主色从紫棕换成幽灵青绿，剪影变高变尖，船体烤进发光。首批节日 3 阶只在 2 阶配色上加装饰，所以小图上看不出升级。
- 新节日出 3 阶时：参考图喂「本节日 2 阶 + 万圣 2 阶 + 万圣 3 阶」，提示词写明主色换掉、剪影更高、船体烤进发光（船外不发光）。4 阶 = 3 阶 + 程序光晕，3 阶换了 4 阶跟着换。
- 船身是紫色或粉色系时别用品红底，抠图会把船吃掉。改用 #00FF00 绿幕，后处理 `post.py <src> <stage> <dst> g`。
- 圣诞冰晶版被用户否了（「太丑」「应该还是圣诞配色」）：节日 3 阶的主色仍要是该节日的标志色，区分度靠**同色系换布局**（2 阶红船红帆 → 3 阶绿船红帆 + 圣诞树主桅），不是换成别的颜色。冰晶版留作 xmas/ship_xmas_3_v2ice.png，第三版候选在 xmas/raw_v3/（当前用 E2=xE_alt1）。
- 第二版 3 阶方向：圣诞＝冰晶蓝白（已否），春节＝金龙配翡翠，情人节＝午夜紫红玫瑰宫。工作目录 scratchpad/s3v2，定稿后覆盖各目录 `*_3.png` 并重建 demo。
