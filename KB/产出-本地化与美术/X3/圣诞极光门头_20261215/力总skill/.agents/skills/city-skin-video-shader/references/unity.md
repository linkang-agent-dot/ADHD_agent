# Unity 侧说明：shader、材质参数、生成的资源、游戏内预览、正式入游戏

## shader：`X3/World/CityVideoFx`

只有一份，在工程里：`client/Assets/Res/Shader/X3/World/X3_World_CityVideoFx.shader`（GUID 固定 `492f9e7cd22c4f0ebd609e3c9183c77b`）。
改它就直接改这份；`to_unity.py` 只检查它存在且 GUID 对。

以 `X3/World/City`（主城立绘面片原 shader）为底，保留 instancing、云影 `_CLOUDSHADOW_ON`、stencil、AlphaClip；输出预乘颜色。

| 属性 | 含义 | 来源 |
|---|---|---|
| `_MainTex` | 立绘（原立绘或重画底座后的 `_base.png`） | |
| `_FxTex` | 差分图集（RGB = sqrt(加亮量)，A = 变暗比例，线性） | `out/<变体>_1x/atlas.png` |
| `_FxGrid` | 列数、行数、格宽、格高（图集像素） | meta.json `cols/rows/cell_w/cell_h` |
| `_FxFrame` | 单帧宽高、图集宽高 | meta.json `frame_w/frame_h/atlas_w/atlas_h` |
| `_FxCropST` | 网格 UV → 动态裁剪区坐标：`q.x = u*x + y`，`q.y = v*z + w` | 由 meta.json `crop_canvas_px/src_off/src_size` 算，见下 |
| `_FxFrames` / `_FxFps` | 帧数 / 帧率（12） | meta.json |
| `_FxPhaseSpread` | 按主城原点世界坐标 hash 错开的相位范围（秒），取一个循环的长度 | 帧数 / 帧率 |
| `_FxIntensity` | 动态强度（0 = 数学上等同原 `X3/World/City`，可做亮度对照） | 1 |

`_FxCropST` 换算（立绘 W×H 放在画布 (ox, oy)，动态裁剪区为画布像素 [x0, x1]×[y0, y1]，v 向上）：
`A = W/(x1-x0)`，`B = (ox-x0)/(x1-x0)`，`C = -H/(y1-y0)`，`D = (oy+H-y0)/(y1-y0)`。

UV 超出 0~1 的地方（加宽面片多出来的部分）不画立绘，只画动态层——浪花、孢子可以出原立绘框。

## `to_unity.py` 生成的资源（`<原prefab目录>/VideoFx/<原prefab名>_VideoFx_<变体>.*`）

| 文件 | 生成方式 |
|---|---|
| `.png` 图集 | 无损（不能 pngquant，见 pitfalls）；导入设置来自 `assets/fx_atlas.png.meta.tmpl`：关 sRGB、关 mipmap、Clamp、Android/iPhone 覆写 ASTC 6x6 |
| `_base.png` 立绘 | 仅 `--base` 变体；优先 fit 的 pngquant 版；导入设置抄原立绘 meta，边缘改 Clamp |
| `.obj` 面片 | 仅当动态裁剪区超出原立绘时；由原 obj 的 x↔u、y↔v 线性关系外推（obj 文件里 u 随 x 减小而增大，Unity 导入会翻 x）；切线 None |
| `.mat` | `assets/videofx.mat.tmpl` 填参数；`_SrcBlend`=1（One）、`_DstBlend`=10（OneMinusSrcAlpha）；渲染队列、`_ZWrite` 抄原主材质；`_Cull` 固定 0（关闭剔除，面片朝向无关） |
| `.prefab` | 复制原 prefab：根节点改名；主面片换网格与材质；删 EffectDisplay 组件（原粒子特效，`EffectRoot` 节点保留——`UnitBindData` 按名字 `EffectRoot` 找挂点）；`--base` 变体关掉水影 MeshRenderer（浪花已在动态层里） |

重跑会沿用已存在 .meta 的 GUID。原 prefab / 材质 / 立绘 / DK 映射一律不改。

## 显示尺寸与开销（静态推算，未真机实测）

- 大地图镜头（`client/Assets/Res/Camera/HomeCameraCtroller.prefab` 的 WorldMap 节点）：垂直视场角 30、`horizontalFOV` 17.14237、`zoomRange` 30~200、默认俯角 55。
  立绘面片宽约 6.3 单位 → 1080 宽屏上缩放档 30 约 617px、缩放档 90 约 205px（预览页按这两档显示）。
- 显存：2048² 图集 ASTC 6x6 约 1.78MB（2048x4096 约 3.56MB），同一皮肤所有主城共用一份。
- 每像素采样：立绘 1 次 + 相邻两帧图集各 1 次。

## 游戏内预览的原理（`unity_preview.py apply`）

- 改的是运行时 DK 字典：`TFW.DisplayKeyExtension` 的私有静态属性 `DisplayKeyAsset[<DK>].objPath`（`client/Assets/Scripts/DisplayKey/DisplayKeyExtension.cs`）。
  字典里放的就是已加载的 `Path_*.asset` 里那份 `H1DisplayPath` 实例（`FetchDisplayKeys` 的 `dict[dk] = dkPath`，引用类型、没有拷贝），
  改它就是改 Editor 内存里的资源对象：不 SetDirty 不会写盘，但 Editor 不重启就一直是改后的值，Play 重开不保证还原；
  期间在 DK 面板点 Save 会把它写进 `Path_*.asset`。看完跑 `unity_preview.py revert <workdir>` 改回磁盘原值，收尾用
  `git status client/Assets/Res/Config/DisplayKey` 确认没有被写盘。
- 解锁：客户端发 GM `gmunlockskin <皮肤ID> -1`（`GMDebug.GMDebug.RemoteGM`，服务端 `SkinMeta.GMUnlockSkin`，-1 = 永久）。
- 穿戴：`G.Player.GetMeta("SkinMeta").ReqUseSkin(id)`；主城特效（SkinType 6）同一接口换回默认空效。
- 进大地图：`G.Player.GetMeta("scene").TryEnterWorldMap()`（底栏「世界」按钮同一调用）。
- 这些都会改本地服测试号的穿戴与解锁状态，汇报时说明。

## 正式入游戏（用户确认用哪一版之后才做）

审片、预览、实机都通过、用户点名用这一版之前，新资源只和已确认的旧版**并列**存放（`to_unity` 出的是新名字 `VideoFx_<变体>`），
不动工程立绘、道具图标和 DK。下面是 2026-12-03（新皮肤首次入工程）与 2026-12-07（已上架皮肤换第二、三版）圣诞工坊两款的实际做法，
脚本在 `AIDocs/xmas-evo-lab/cityskin/`，按功能复制后改：

1. **工程立绘**：
   - 已有主城换版：`install_v3.py` 把新立绘拷到工程 `Homeland_<Key>/Texture/Homeland_<Key>.png`，沿用原 .meta，
     并把 `job.src.texture` 改回工程路径——`to_unity` 要拿工程立绘的 .meta 导入设置，所以这一步在 `to_unity` 之前。
   - 新主城：立绘随 `make_src.py` 新建 prefab 时就进了工程。
2. **道具图标**（`make_icons_dk.py` / `install_v3.py` 同一算法）：
   - 取入游戏的那张立绘（重画底座后的 `base/<变体>_fit.png`，就是 `VideoFx/_base.png` 的来源）裁出岛，等比缩到长边 206，居中放进 256 画布
     （留白与 `icon_island_snowglobe` 一致），pngquant 压缩，落 `Res/UI/Spirits/ItemIcons/New/icon_island_<key>.png`。
   - 新皮肤：.meta 抄 `icon_island_snowglobe`（新 guid）；进成员最少的道具图标图集页（12-03 是 `AtlasItmeIcons_P10`，
     图集四处列表末尾各追加一条）；`Display_MiscIcons` / `Path_MiscIcons` 登记。
   - 换版：覆盖原图、沿用原 .meta 与 guid，图集与 DK 都不用动。
3. **DK 切换**：
   - `DK_Homeland_<Key>` 在 `Display_Model` 换成新 prefab 的 guid 与描述，在 `Path_Model` 换 objPath 到 `VideoFx/Homeland_<Key>_VideoFx_<变体>.prefab`
     （`install_v3.py --dk`，在 `to_unity` 之后跑，只原地改这两条）。
   - 新皮肤是在 `Display_Model` / `Path_Model` 追加（exportCode 0，配置表驱动；Path 的 keys 与 values 按同一下标插入）。
   - 改完跑 `py .agents/skills/displaykey/scripts/displaykey_gate.py --pre-commit` 核对（上述脚本不会自动跑）。
4. **删上一版**：用户确认新版后，旧变体五件套 `VideoFx/Homeland_<Key>_VideoFx_<旧变体>.{png,_base.png,obj,mat,prefab}`（各连 .meta）
   先按它们的 guid 全仓 grep，没有引用再删。删除前确认要删的就是旧变体，别碰刚确认的新版。
5. **原粒子特效** `DK_Fx_<Key>_City` 不再被这款主城引用；是否删除同样要先全仓核实无引用。
6. **配置表**（新皮肤才有）：Skin / Item / Reward / 排行奖励档 / 多语言，走 `x3-config-edit`，范例 `AIDocs/xmas-evo-lab/cityskin/patch_config.py`。
7. **提交**：png 走 LFS；Git 提交一律由用户进行。
8. **上线前补验**：真机 ASTC 观感、性能、新 shader 随 DLC 下发是否正常（工程 shader 不在 GraphicsSettings 的 Always Included 里，按理随 AB 走，未打包验证）、远景是否要关动画；
   道具 / 皮肤界面里的新图标 12-07 只做了静态核对，没进界面截图。
