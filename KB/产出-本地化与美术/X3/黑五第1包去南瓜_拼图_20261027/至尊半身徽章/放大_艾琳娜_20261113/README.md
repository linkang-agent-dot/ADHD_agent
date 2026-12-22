# 至尊高级皮肤徽章放大（艾琳娜 ×1.3 + 星璃 ×1.2，11-13，linkang-07，leader 64）· 状态：FINAL 已提 df !5520 + master !5521，待合 / 发 DLC

用户原话：「这个你看看ICON也修一下，太小了」（黑五福箱 101047 世界排名第 1 名奖励第一格）。

- 链路：ActvOnline 101047 → RankCfg 2034 → RankRewardSlotCfg 第 1 名 → Reward 67021 → Item 5304711 → `DK_img_hero_supremeset_icon_skin_elina`（Path_Item，`HeroSupremeSet/img_hero_supremeset_icon_skin_elina.png`，256² 透明）。
- 现图 = 10-28 用 GRFal 生成的半身像 `../_raw/elina_gen_1.png`（2048²）缩成的；人物外框只占 w59%×h79%，长白发是透明的，放进粉框里人物显得小。
- 修法：用同一张 `_raw/elina_gen_1.png` 收紧裁切，不换画风、不换姿势；`make2.py`。
  - C ×1.3：人物 w93%×h95%（同族 柳柳 w82%×h96%）
  - D ×1.5：更大，弓与发尾贴边
- 否决：A（从 Role_F_47_Skin03 全身立绘裁）——立绘背后月亮是实底，裁出来四边全被切，和同族透明留边风格不一致。
- 定了以后：原 DK 原路径替换 png（guid/meta 不动），client df + master 各一个 MR；只发 DLC。

## 11-13 追加：用户「1.3版本OK的，星厘也得修」
- 艾琳娜定 C ×1.3。
- 星璃（`img_hero_supremeset_icon_skin_celeste.png`，现役 = `../_raw/celeste_gen_1.png` 缩图，逐像素核过一致）同法出 ×1.2 / ×1.3 / ×1.4，`make3.py`。推荐 ×1.2：脸的大小和艾琳娜 C 一致，宽 86%、高 95%；×1.3 起左边法杖贴边。等用户点头。
- 11-13 用户定「星厘1.2差不多」。**FINAL** = `img_hero_supremeset_icon_skin_elina_C_x1.3.png` + `img_hero_supremeset_icon_skin_celeste_x1.2.png`；其余（D、celeste ×1.3/×1.4、_废弃_A）作废。
- MR：df !5520（35e26ca3500）、master !5521（4e8de70d81b），只换 2 张 png。生效 = 服务器不动 × 客户端 DLC。
- 通用做法（下次别的徽章嫌小）：从 `../_raw/<hero>_gen_1.png` 2048 原图收紧裁切，人物外框对齐柳柳（宽 80~93%、高约 95%），再并排放进粉框模拟格子看；判断标准是脸的大小和同族一致，宽度贴边就停。
