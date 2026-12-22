# 构建与复跑

在含本技能 SKILL.md 的目录执行，使用 Python 3.10+。输出路径必须为新目录。随包案例可用 Python 3.12 和 NumPy、SciPy、Pillow、Numba、OpenCV。优先使用项目已有环境。新环境可执行 `python -m pip install numpy scipy Pillow numba opencv-python-headless`。静态截面模式只需 NumPy。

## 新角色的基础形体

```sh
python -B scripts/build.py loft assets/blockout.json --out runs/base
```

复制并改写 assets/blockout.json。每个 part 为一个独立闭合件，id 唯一。axis 选 x、y、z。segments 为 4 的正整数倍，color 为 sRGB 十六进制。各环依轴坐标递增，单行字段按下列顺序排列。

```text
[环名, 轴向位置, 横向中心, 半宽, 后缘, 前缘, 幂指数]
["jaw", 1470, 0, 54, -42, 88, 0.86]
```

长度以毫米输入，前缘大于后缘，半宽和幂指数为正。y 轴对应横向 x、深度 z；x 轴对应横向 y、深度 z；z 轴对应横向 x、深度 y。保持环名稳定。将 jaw 半宽从 54 改到 50 后另建目录，比较两份 manifest.json 的 parts。应只有 head 的 geometry_sha256 改变，顶点和三角面数不变。几何散列不含材质，完整文件散列另见 sha256。

结果包括 blockout.glb、recipe.json 和 manifest.json。该入口只生成基础放样、端盖、法线和常量材质。它不解析原画，不自动制作五官、UV、骨骼或动画。拟合、弯曲路径、局部细节和接缝由当前任务的生成程序继续完成。不要把练习件交作完整角色。

## 复跑 Round 4 案例

```sh
python -B scripts/build.py r4 --motion --out runs/r4
python -B scripts/build.py r4 --fit runs/r4/fit.json --out runs/repeat
```

项目内从 analyses/2026-12-16-llm-3d-code-modeling 读取生成代码，参数默认来自 E:/x3-artifacts/llm-3d-code-modeling/round4/repro。下载包自动使用 assets/r4 内的案例代码和参数，无需原项目或 E 盘。可用 --root 指向包含 round4/repro/fit.json 和 spec.json 的其他根目录。只复跑确定的参数，不重新求解原画。不要直接运行案例内部的导出主程序。

- 静态输出包括带骨骼的 character.vrm、character.glb 和 turntable_mesh.json。案例默认 11,992 三角面。
- --motion 会另外输出 motion/mika-motion.glb 和 motion/turntable_mesh.json。动作版经过裁片调整和缝合，默认 11,920 三角面。两套转台数据不能互换。动作版保留五段骨骼动画，未烘入网页实时布料。
- 迭代时复制 fit.json，按目标调整 sections、surface 或 eye 中实际存在的键，传入 --fit。保持 preserved 中无关参数不动。每个新版本记录变更、旧值、新值、作用区域和复验结果。更换骨架、顶点顺序、服装结构或角色时重新建立映射。
- 只有命令正常退出且生成 manifest.json 才说明构建完成。清单记录输入副本、程序及导出件散列。复测先核实相同参数与工具版本能否重现。源码与示例仅用于技术复现，使用资产时保留原有授权限制。

## 独立复验

若两个技能装在同一父目录，在本技能目录执行 `python -B ../character-qa/scripts/glb_geometry.py runs/base/blockout.glb`。该脚本只检查基础几何，完整验收按 character-qa 的计划执行。仅需使用本技能时可独立构建。缺依赖先核对 Python 环境，环无效先查顺序和半宽，构建中断保留现场并改用新输出目录。
