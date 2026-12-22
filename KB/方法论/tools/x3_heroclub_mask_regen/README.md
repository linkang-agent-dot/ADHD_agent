# X3 俱乐部互动遮罩重生成（头/身/手分区）

**用途**：`client/Assets/Res/UI/Spirits/Club/images/mask/RoleF{hero}_{dress}_mask.png` 分区画错（方块/头被劈半）时，按皮肤 idle 视频首帧自动重画分区。
**颜色契约**：红=头 / 绿=身 / 蓝=手 / 黑=忽略（导入期 `CustomizeAssetPostprocessor.Texture.cs` 多数票写 R8；判定 `UIHeroClub.Interact.cs`，头15点/身5点）。

## 用法
```
cd <scratch>; copy 本目录 *.py 进来
python batch.py RoleF1020_102003 RoleF1013_101301 ...   # 从 origin/master 拉 idle 视频+旧遮罩 → batch/<名>/new.png + tri.png(原画|旧|新)
python verify.py <worktree>\client\Assets\Res\UI\Spirits\Club\images\mask   # 新图只 4 纯色 + 外轮廓与旧图逐像素一致
```
逐张看 tri.png 再复制进 sparse worktree 提 MR。

## 算法（gen.py）
- 头 = SegFormer 人体解析(帽/发/墨镜/脸) **只留与脸关键点连通的块**（否则露腰会被判成脸）∪ 脖子线以上与脸连通的轮廓（帽子/头盔/兔耳/头冠）。
- 手 = ViTPose 肩→肘→腕→(腕外延 45%) 带宽 0.24×肩宽；解析的 arm 标签只在手臂线 2.2r 内采纳（否则开衩腿会被判成手）；脖子线以上挨着手的不连脸块（彩球/扛的武器）归手。
- 外轮廓沿用旧遮罩，仅重分区。

## 模型（本机缓存，HF 下载需 `curl --ssl-no-revoke`）
- `C:\Users\linkang\.cache\segformer_clothes\model.onnx` ← Xenova/segformer_b2_clothes
- `C:\Users\linkang\.cache\vitpose\model.onnx` ← onnx-community/vitpose-base-simple

## 已知小瑕疵
扛在肩上的武器横杆算身体（1022）；握剑贴身手臂可能漏标（1009）。

## 历史
2026-11-25 首用：21 款觉醒皮肤遮罩(88de15c7230 chenxiaoran)全部重画 → MR !6205(master)；对比图 `KB/产出-本地化与美术/X3_俱乐部互动遮罩审查_20261125/`。
☠ sparse worktree 提交须把 `/scripts/` 加进 sparse（pre-commit 视频校验找不到脚本会静默 exit1 不报错）；MSYS_NO_PATHCONV=1 下 `git commit -F` 要用 Windows 路径。
