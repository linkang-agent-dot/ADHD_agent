# 阶段 7：入 Unity（类型无关的步骤 + 按类型分路线）

| 类型 | 装配路线 | 状态 |
|---|---|---|
| 船皮 | [07-unity-ship.md](07-unity-ship.md)：`FestivalHeroShipBuilder` 装配 prefab、发光槽、粒子、Model DK、离线渲染与 Play 大地图自检、配表后验证、整船重做 | 已跑通 |
| 其它 3D 单位 | 本文 §5：照资产类型卡里的参照 prefab 搭 | **未实证** |

不管哪种类型，§1~§4 都要做。

## 1. 先确认在哪装、Editor 什么状态

- **只在 Unity 打开的那个工作区装配**（`Get-CimInstance Win32_Process -Filter "Name='Unity.exe'"` 看 `-projectpath`）。会话在 worktree、Unity 在主工作区时，先问用户落哪；
  在 worktree 写好文件再复制过去，只新增 / 改本资产自己的文件，不碰别人未提交的改动，不提交。复制共享文件前先比对两边原文一致（md5）。
- **每次向 Editor 发命令前，单独一条命令查 `EditorApplication.isPlaying`**；Play 里不编译、不装配。不关 Unity（卡死才关，关了要重开）。
- 下文的 `client.py` 指 `.agents/skills/DebugUtils/scripts/client.py`（Editor 里 unity-editor-debug-mcp 的命令行客户端）。
- 编译：所有代码改完后只编一次 `client.py recompile`，再 `eval UnityEditor.EditorUtility.scriptCompilationFailed` 判成败。
  域重载后 `client.py editors` 有时暂时为空：到 `%LOCALAPPDATA%/Unity/Editor/Editor.log` 找「`[EditorDebugMCP] 服务已启动，监听 http://127.0.0.1:<端口>/`」，用 `--port` 直连。

## 2. 落工程

```
python scripts/unity/stage_model.py --src <大文件导出目录> --prefix <Prefix> --root <资产目录名> --repo <Unity 所在工作区根> \
       [--dest-dir <资源根>] [--tpl-dir <贴图 .meta 模板目录>] [--tex <提亮版图集>] [--only fbx,tex,fxmask,particles] [--dry-run]
```

- `--dest-dir` 缺省是船皮目录 `client/Assets/Res/Unit/WorldMap/Ship`；其它类型填参照 prefab 所在的分类目录（类型卡第一行）。
  产物落 `<资源根>/<资产目录名>/{Fbx,Texture,Material,Anim,Fx}/`；先 `--dry-run` 看目标路径与 guid（已有 .meta 一律保留 guid）。
- 图集 / 遮罩先 pngquant 再落，打印前后 KB 与 PSNR；对照同类现网大贴图的 KB/MP，明显偏大就是没压够。粒子面片不量化。
- `--tpl-dir` 缺省克隆铜羽战扇的贴图导入设置（图集 2048 sRGB ASTC、遮罩 1024 线性、面片线性不回绕）。参照资产的导入设置不同时
  （类型卡里贴图尺寸 / 格式不一样），把参照贴图的 .meta 按 `CopperPlumeShipFx_tex` / `_fxmask0` / `_fxdisc` 三个文件名复制进一个模板目录再指过来。
- FBX 的 .meta 由 Unity 导入时生成；导入设置（动画类型、缩放、片段切分）船皮由 Builder 写，其它类型照参照 FBX 的 .meta 配。

## 3. 登记 DK

```
python scripts/unity/register_dk.py --repo <Unity 所在工作区根> --entry "<类别>|<裸 key>|<资源路径 Assets/…>|<desc>" [--entry …] [--dry-run]
py .agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit
py .agents/skills/displaykey/scripts/displaykey_gate.py --pre-save
```

- 类别（`Display_<类别>.asset` / `Path_<类别>.asset` 的后缀）与引用它的配置表，照类型卡里 `probe_ref.py` 量到的参照 DK 定；只追加、已存在的 key 跳过，exportCode 0。
- 写前看一眼目标 `Display_*` / `Path_*` 有没有别人未提交的改动（并行会话也会往这两个文件追加）。闸里报的孤儿 / const 缺失如果不是本次的 key，是历史欠账，汇报里说明、不顺手改。
- `--pre-save` 要遍历全部 .meta 建 guid 索引，常超过 5 分钟：后台跑、输出整份写文件再看，别接 `| tail`（会把孤儿明细截掉，只剩一个 FAIL）。
- 独立特效 prefab（航迹、命中）登记 Effect 类，并用 `--duration "<prefab 路径>|<秒>|<loop 0/1>"` 写 EffectDurationConfig。

## 4. 自检（所有类型）

- **离线渲染**：和 Blender 特效预览同一帧对（光晕 / 雾团大小、粒子时刻、发光范围）；与同屏的参照 prefab 比体量。
- **Play 里看实机**（本地服在跑才做；进来前不在 Play 的，看完退出 Play）：截图用 `python scripts/unity/play_shot.py --port <端口> --out <png> --hide-ui`（临时关 UI 相机，截完自动恢复）。
- **亮度要量**：截图里去掉背景（海面 / 地面）像素，比本资产与同屏参照的亮度中位 / p90；中位明显低、亮部差不多就是「偏黑」。
  暗色本来就是造型（黑漆、黑羽）时不硬提，把数据摆给用户定。
- 装完 `git status` 确认只新增了本资产目录与动画配置，没有改到别的资源。
- 配表上架后的游戏内验证、真机，不在本技能内（配表走 `x3-config-edit`）；船皮的做法见 [07-unity-ship.md](07-unity-ship.md) §8。

## 5. 非船类型：照参照 prefab 搭（未实证）

**未实证** —— 截至 2026-12-10 只有船皮走完过第 7 段。下面是按船皮 Builder 的思路（复制一个现网 prefab 当壳、换内嵌模型 / 材质 / 动画）
推出来的步骤；第一次做的类型做完后，把实际做法与坑写回本节。

1. **读参照结构**：`python scripts/ref/probe_ref.py <参照 prefab>` 的「组件」「动画」两节——Animator / SkinnedMeshRenderer / 碰撞体 / 嵌套 prefab / MonoBehaviour 的构成，
   以及 `client/Assets/Res/Unit/Animation/` 下的动画配置 `.asset`（船皮 `<Prefix>_anim.asset`、寄居蟹怪物 `MonsterHermitCrab.asset` 都在这里）。
2. **朝向与缩放**：`export_fbx.py` 出的 FBX 正面在 Unity 的 −Z，船皮在 prefab 里转 180°；缩放 = 类型卡的真实尺寸 / Blender 工作尺度 7 m（船皮 `Scale` 1.1）。
3. **材质**：用类型卡里参照的 shader 建材质、贴本资产的烘焙图集；参照 shader 若带法线 / PBR 通道，第 5 段「全烘进底色」的做法要先和用户定（见 [05](05-light-bake.md) 开头）。
4. **prefab**：复制参照 prefab 改名，换内嵌模型、材质、动画配置；动作片段名对齐参照（类型卡「动作段」）。能写成 Editor 脚本就写（可重复执行、保留 guid），参考船皮 `Build` 的步骤顺序（[07-unity-ship.md](07-unity-ship.md) §4）。
5. **DK 与配表**：DK 按 §3；配置表按类型卡里参照 DK 被引用的那张表加行，走 `x3-config-edit`。
6. **自检**按 §4。
