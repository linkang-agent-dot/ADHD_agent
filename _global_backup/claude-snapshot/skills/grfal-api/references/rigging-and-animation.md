# 绑骨与动画：按交付用途选择

2026-11-17 用户确认的选型提醒。适用于 `rig_model`、`generate_3d` 的 rig/animation，以及 `generate_motion`。先从会话和项目资料判断用途，不重复询问已经明确的信息；用户指定的模型或动作优先。参数以当前部署的 `--tool-schema` 为准。

## 选用顺序与效果要求

| 交付用途 | 优先顺序 | 实际效果要求 |
|---|---|---|
| 正式手游角色 | 原项目骨架与动作 → 新增普通人形试 Tripo + 精选 Mixamo，再适配项目 → 特殊体型对照 Hyper3D | 肩胯变形、武器握持、坐姿接触、接地、动作切换与风格一致；兼顾骨骼/材质/动画预算 |
| 小游戏 / Playable | 普通人形 Tripo + Mixamo → 基础需求用 Tripo 预设；Meshy 补充合适的人形动作 | 步频与移动速度一致、根位移可控、倒地不穿地、状态切换正确；按目标设备验收 |
| 买量视频 / 精灵图 | 已有合适动作 → 普通人形 Tripo + Mixamo；特定动作试 Meshy；需要新动作意图再用混元 Motion 草稿 | 最终镜头中的动作辨识度、角色一致性、穿插和接触；精灵图还需检查方向、基线和循环接缝。只需视频/2D 图集时可直接用对应管线，无需强行经过 3D 绑骨 |
| 动物 / 怪物 / 多肢 | 新资产优先试 Hyper3D → Tripo 对照；已有合适骨架仍优先复用 | 符合解剖的步态、多足接地、重心、尾翼与肢体运动。猿族、重装备等夸张体型优先项目专用骨架和动作，不直接把普通人类动作当定稿 |

顺序表示候选选择，不表示失败后自动跨模型重提付费任务。对明确选择的模型继续执行；需要换方案时依据实际变形或动作问题判断。

## 当前接入边界

- **Tripo（通用默认）**：`rig_model(model="tripo")` 支持人形及多类非人形，`rig_kind` 选择 auto/biped/quadruped/hexapod/octopod/avian/serpentine/aquatic/others。普通人形优先从真实 Mixamo 库选动作；Tripo 预设适合匹配的基础需求。
- **Mixamo 是动作库**：在本工具中由 Tripo 按兼容骨架绑骨、服务器 Blender 转移动作。`--list-animations` 取得真实 ID，传 `animation="mixamo:<id>"`。不要把本地 Sample Walk/Idle 程序化样例当成真品动捕效果。当前转移处理骨骼名与位移比例，不自动修复脚底接地、武器握持或碰撞。
- **Hyper3D**：只通过 `rig_model(model="hyper3d")` 使用，不能把它当 `generate_3d` 内嵌 rig 的模型值。先调用 `list_hyper3d_animations` 取得真实动作 ID，`animation_presets` 最多 10 个；`animation_urls` 是最多 10 个匹配骨架的单 Take FBX（每个 ≤25 MiB），与 presets 互斥。外部 FBX 不是任意骨架自动重定向。
- Hyper3D `bone_template` 为 auto/human/quadruped/bird/dragon/kaiju/custom。custom 需要 `skeleton_description` 或 `hierarchy` 二选一。Shell 是通用平滑蒙皮；Core 可用于人形关节对照，不保证所有模型更好。`in_place=true` 仅用于循环预设，不能与外部 FBX 混用。
- **Meshy**：显式传 `model="meshy"`；适合结构清晰的标准人形，支持空动作、`free:walking`、`free:running` 或 `meshy:N`。不将历史重绑变形案例推广成所有角色必然失败；复杂盔甲和夸张体型应检查实际蒙皮。当前 GRFal 未开放上游的骨架模板/手指选项或 multi-animation 接口，不能直接传入这些上游参数。
- **混元 Motion**：`generate_motion` 生成独立人体动作 FBX 草稿，不自动套到角色。已有合适动作时先复用；新生成动作仍需重定向及节奏、接地、握持调整。

## 使用时要避免的误判

- 已绑骨角色需要换动作时，先复用其骨架与动作资产，不因为工具名是 `rig_model` 就默认重新绑骨。
- 建模版本不等于绑骨版本；不能从 Tripo 3.1/P2 或 Meshy V7.1 的名称推断绑骨算法质量。未由工具 schema 开放的版本参数不要自行传入。
- 预设数量、文件可导入、骨骼/动画通道数量和单元测试通过，只能说明覆盖面或结构正确，不能证明视觉质量。
- 目前没有各家使用同一批项目角色与动作的视觉横测，不能宣称某家效果绝对第一。推荐效果应以真实角色在目标镜头/设备中的连续动画和返修量判断；静帧或“能播放”不等于正式可用。
