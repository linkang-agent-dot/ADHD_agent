# 结果模块并排补充

leader重点审**最新Q4的颜色、局部halo与真实木盘**；Q1/Q2只能作历史参考。已亲看全部7张不同输入图与4张成品并排。没有修改原图、源码、Unity或bridge，新产物仅本目录。

## 先看这四张

| 并排图 | 实机来源/被测版本 | 网页参考 |
|---|---|---|
| [01 Q4真实单竿](01-Q4单竿-464722bf.png) | `E:/X3FishingRestore_20261112/manual-q4-final2/07-harvest-settled.png`；被测464722bf | `reports/result-quality-only/after/q4-results.png` |
| [02 Q4正式召唤后十连](02-Q4十连-464722bf.png) | `E:/X3FishingRestore_20261112/multi-q4-final2/batch-1-harvest.png`；被测464722bf | 同上q4 |
| [03 Q2首竿历史](03-Q2首竿-历史a02.png) | `E:/X3FishingRestore_20261112/manual-first/07-harvest-settled.png`；**历史a02旧源** | `after/q2-results.png` |
| [04 Q1第二竿历史](04-Q1第二竿-历史a02.png) | `E:/X3FishingRestore_20261112/manual-second/07-harvest-settled.png`；**历史a02旧源** | `after/q1-results.png` |

网页路径根为 `C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/`。当前HTML入口SHA仍由主任务绑定 `cbc7f249df8732daffe23e4154ff02af75afd0ae7445bd31d3b8701332db6e7e`，本目录使用指定当前after图，没有重新渲染网页。

最新结果实机明确标注被测提交 `464722bf38af01c538c63b8428a67a22269a4aad`。root说明后来主源 `0bc0d1`只改加号生命周期、不改结果；这些截图仍标464722bf，不冒称已测试0bc0d1。历史a02图不能证明最新源效果，尤其HUD、篮子透明度和NEW样式的旧差异不可直接转报为当前缺陷。

## 业务差异：不要拿网页样例判实机缺奖

- 最新单竿为已发现抹香鲸1条，鱼币100。没有NEW、没有多鱼木盘，和该状态一致；网页Q4是新发现大王乌贼等2条样例，显示NEW、鱼币22及目标达成奖励11。
- 最新十连为正式召唤后真实10条，按鱼ID合并8分组，鱼币140，本轮无目标奖励。`multi-q4-final2/receipt.json`可核10条/8鱼ID、coin9840→9980、maxQuality4；本receipt未单列目标奖励字段，“无目标奖励”沿root正式业务回执口径。精简反查见 [business-evidence.json](business-evidence.json)。
- 历史Q2首竿为椰子蟹1条、鱼币4+目标达成22；网页Q2为鬼头刀等2条、22+11。历史Q1第二竿为大西洋鲱鱼1条、鱼币2+目标22；网页为珍珠贝等2条、22+11。真实鱼种、数量、发现状态和奖励不同，均非仅凭截图可判的布局或发奖BUG。

## 可见差异与审查点

- **最新Q4颜色/halo**：实机与网页均为粉色标题、粉紫卡框和框周局部光。实机框外粉光较显著，单竿帧另有少量白色粒子点；单帧不能证明其持续密度或动画节奏完全一致。实机标题“传说收获”，网页“传奇收获”，文案确实不同。
- **最新木盘**：十连图使用root已确认的最新web木盘原图，图中木纹/边沿样式相近；实机为两行8组，网页为一行2组，高度与格数因真实鱼获而不同。不能为了像网页删为2条。单竿不显示木盘不能作为缺失BUG。
- **真实奖励**：最新实机单一鱼币图标居中，网页双奖励左右排列；这反映实际目标奖励没有触发。没有把网页示例11补成实机奖励，也没有将已发现状态强加NEW。
- **Q1/Q2历史颜色**：历史Q1标题/框偏蓝，与网页普通色方向一致；历史Q2偏紫，与网页稀有色方向一致。Q2历史NEW更大、奖励上也有NEW，顶部HUD/FPS和篮子压暗等仍可见；这些均明确是旧源表现。
- 本目录不宣布像素一致、品质动画全验或业务全通过。图片只供leader审当前可见颜色、halo范围、木盘与数据差异。

## Q3为何没有并排

按要求只查可对应actual receipt的 `auto-progress` 与 `aux-threshold*`。发现maxQuality3的回执批次：auto-progress 11/12/14/16，aux-threshold120第4批、aux-threshold180第4批；**对应batch-N-harvest.png均不存在**。虽有其它批次收获图，不能借来冒称Q3，也不用升级/纪录页替代结果页。因此本次不做Q3，检索明细保存在business-evidence.json。

## 制作与校验

复用 `E:/X3FishingRestore_20261112/compare_views.py` 的实际位置参数签名：

```text
python compare_views.py <actual.png> <web.png> <new-output.png> <title> [difference ...]
```

四图均保持完整原画面与长宽比，实机1080×1920缩到720×1280后并排，不裁内容、不改色、不修改奖励。每张同名JSON含原始路径、尺寸、SHA256和说明；[output-validation.json](output-validation.json)保存成品尺寸/SHA与完整解码、人工看图记录。四张成品标题/页脚均已检查，没有溢出裁切。
