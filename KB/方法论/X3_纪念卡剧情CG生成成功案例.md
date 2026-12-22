# X3 纪念卡剧情 CG 生成成功案例

> 用途：记录经用户明确选定的剧情 CG、有效参考图组合、Prompt 结构，以及 GRFal 异步任务误判时的恢复方式。

## 赛米拉 T2 回忆Ⅱ：掌心交付罗盘吊坠

- 日期：2026-08-12
- 状态：用户从 GRFal 页面明确选定结果 `1786502070.9428337-0`
- 定位：承接高级卡第二卡面；同一晚、同一船长私人套房，以第一人称交付罗盘吊坠完成关系推进。
- 正式图：[samira_t2_memory2_user_selected_1786502070_v4.png](../产出-交互原型/X3_卡册优化/纪念卡Demo/_assets/memory_cg_v2/samira_t2_memory2_user_selected_1786502070_v4.png)
- 原生规格：`1152×2048`，SHA-256 `829B46173ABCD9323E168E9F230074B8CD7FF8815B31F0F3EB3ED630EB3171EC`
- GRFal 映射：UI ID `1786502070.9428337-0` → 文件 `17865020697207_0_0.png` → server task `generate_image_c54a84c5_1786501801`

## 最关键成功变量：双参考图

同一批单独使用第二卡面的多个方向均被内容安全网关拦截；加入第二张赛米拉角色参考图后，成功产出两条候选。当前最可信的变化是：

1. 图 1：用户选定的第二卡面，锁服装、场景、配色和关系距离。
2. 图 2：赛米拉角色图，补充身份、脸和角色特征锚点。

这不是绝对通行规则，但对“尺度较高的卡面继续生成剧情 CG”应优先使用：**卡面参考 + 官方角色参考**。不要只传卡面让模型同时推断身份与剧情。

本案参考图：

- `纪念卡Demo/_assets/card_faces_1360x2048_FINAL/samira_t2_face2_lingerie_user_selected_v6.png`
- `纪念卡Demo/_assets/samira_t2.png`

## 用户定稿对应 Prompt

```text
Elegant adult woman with long rose-pink hair and bright blue eyes, wearing exactly the same midnight-navy and champagne-gold satin sleepwear set and the same open sheer embroidered robe shown in reference image 1, seated closely on the same navy velvet sofa in the same moonlit navy-blue and antique-gold captain suite, leaning forward to place a small sapphire-and-gold compass pendant into the viewer's open palm, her hands softly enclosing the viewer's hand, strong eye contact, tender trust atmosphere, cinematic warm lamplight and cool blue moonlight, polished semi-realistic premium mobile-game story illustration matching the reference card's rendering, coherent close first-person perspective, anatomically correct hands, one single unframed vertical composition, absolutely no text, no letters, no words, no border, no UI, no collage, no duplicate person.
```

## Prompt 结构

```text
成年角色身份与外观
+ 完全沿用图1的服装
+ 沿用卡面中的沙发与套房
+ 一个具体的关系动作
+ 第一人称玩家手
+ 眼神与情绪
+ 冷暖光线
+ 单张无框竖版剧情 CG
+ 禁止文字、UI、拼贴和重复人物
```

本案有效的具体事件是“把罗盘吊坠放入玩家掌心”。道具、动作和第一人称视角共同承担剧情，不需要再额外堆叠性感、亲密或露出描述。

## GRFal 恢复教训

- 该请求第一次因上游 edit 队列拥堵失败，唯一重试在 `/api/tasks` 交付层仍显示安全失败，但图片已经落入输出桶。
- 因此 `task success:false`、`result:null` 或 worker 的 `candidates=[]` 不能证明绝对无图。
- 用户给出 UI result ID 时，以该 ID 为真源，精确映射 `/api/outputs`、PNG meta 中的 prompt/media/server task，再下载并回写正确任务。
- 禁止根据相近时间戳或本地候选序号猜映射；本案相近结果 `1786501893...` 属于另一方向。

## 复用清单

1. 先准备卡面与官方角色图两张稳定参考。
2. 每条任务只写一个具体互动，不同时变化服装、场景和事件。
3. 使用完整、自然的剧情描述，不把 Prompt 写成大段审核规避词。
4. 所有返图先按 UI ID、meta prompt 和 media 路径确认归属。
5. 用户选定后记录 UI ID、原图、尺寸、哈希、Prompt 与参考图组合。
