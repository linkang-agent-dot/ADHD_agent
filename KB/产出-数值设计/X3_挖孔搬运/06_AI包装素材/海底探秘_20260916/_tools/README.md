# 批量出图工具

## `gen_batch.py` — 批量生成 media-worker task json
第 1 批（12 件）用它生成的，**第 2/3 批直接改 `items` 列表复用**，别重写。

**结构**：
- `STYLE` — 全批共用的画风+配色+绿幕段（**口径改动只改这里一处**）
- `anti(forbid)` — 通用「参考图只作渲染语言、禁止继承原件元素」否定段
- `items` — 逐件数据：`(id, 中文名, EN描述, 目标bbox句, 锚图, 禁止元素, shape标注)`
  - 锚图填 `T + r"\<原件DK>.png"` = 用被替换的现役原件当锚
  - 锚图填 `ANCHOR_CHEST` / `ANCHOR_TRIDENT` = 用同批已通过的海洋件当锚（**识别符强的件必须走这条**）
- 逐件的「禁止元素」取自 `..\..\16_批量出图_逐件禁止元素清单_20260916.md`

**跑法**：`python gen_batch.py` → 打印 task_id 列表 → 主 agent 按列表逐个 `Agent(media-worker, run_in_background=true, model=sonnet)` 派发。
☠ 写 json 和派发必须同一动作块完成（x3-media Gotcha 17：写完不派会无限躺尸）。

☠ **别用 bash heredoc 写这类脚本**：prompt 里含单引号/反斜杠，heredoc 会解析失败（2026-09-16 实测炸过一次）。用 Write 工具落文件再 `python <file>`。

## `poll_all.py` — 批量接管 worker 交还的轮询
media-worker 按协议只提交不等待（x3-media Gotcha 15b/15l：轮询归主 agent），派 12 个就得手起 12 次
`poll_grfal.py`。本脚本扫 tasks 目录并发接完，主 agent 只起一个后台进程。

```
python poll_all.py --prefix 20260916-164547 --dry      # 先看会接谁
python poll_all.py --prefix 20260916-164547 --workers 6 --tries 40
```
- **幂等**：目标文件已存在就跳过 ⇒ worker 陆续交还时反复跑即可，不会重复下载
- **区分两种失败**：`_grfal_task_id` 为空 = 提交都没成功（Gotcha 15e，该按 resume 协议重派 worker，**不是**轮询）；
  有值 = 图在服务端跑，轮询即可。这两种 task json 外观相同（status=running、saved_to 空）但处置相反
- 每个任务独立 subprocess、按 task_id 隔离，不共用日志（Gotcha 15n：共用日志会张冠李戴下错文件）

### 锁机制（2026-09-16 补）
worker 是**陆续**交还的，所以 `poll_all.py` 必然要反复跑。这里有个容易漏的缺口：
**幂等 ≠ 互斥** —— 「目标文件已存在就跳过」只挡得住**已下载完**的，挡不住
**另一个 poll_all 进程正在轮询同一个任务**，两个进程会抢同一个 grfal_task_id、重复下载。

⇒ 已加按 `grfal_task_id` 的锁文件：`<x3-media>\state\poll_locks\<grfal_id>.lock`
- 开跑前写锁、结束（含异常）在 `finally` 里删锁
- 锁带 **1 小时 TTL**：进程被杀时锁会残留，超时视为过期自动清理，不会永久卡住任务
- ⇒ **可以随时重跑**：worker 每交还一批就跑一次，已在轮询的会被跳过并打印「另一进程轮询中（锁 N 秒前）」

### ☠ GBK 崩溃坑（2026-09-16 实测，已修）
`poll_grfal.py` 的输出里带 `✔`(U+2714)，父进程 print 到 Windows GBK 控制台会
`UnicodeEncodeError` 直接 exit 1 —— **但子进程其实已经把文件下载成功了**，
崩的只是汇总打印。连收 3 个「failed」通知时差点误判成轮询失败去重跑。
⇒ 脚本开头已加 `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`。
**判据**：报 failed 先看产物在不在，再看日志尾是不是 UnicodeEncodeError；产物齐＝任务成功，别重跑。

---

## 工具最终形态（2026-09-16 收敛）
| 工具 | 干什么 |
|---|---|
| `run_batch.py` | **派发用**。按「统一口径 + 各批数据段」生成 task json。口径（STYLE/否定段）写死在脚本里，各批只换数据段 ⇒ 批与批之间画风配色不会漂 |
| `batch2_items.py` | 第 2 批数据段范本。第 3 批照抄一份改内容即可 |
| `poll_all.py` | **收图用**。批量接管 worker 交还的轮询，带锁、幂等、UTF-8 |

```
python run_batch.py --items batch3_items.py --batch 3 --dry   # 先看
python run_batch.py --items batch3_items.py --batch 3          # 落盘，然后立刻派 worker
python poll_all.py --prefix <批次时间戳> --workers 6 --tries 40 # worker 交还后收图（可反复跑）
```
> 早期的 `gen_batch.py`（数据写死在脚本里）已被 `run_batch.py` 取代并删除——
> 数据与口径分离后才能保证「换批不换口径」。

### `--watch` 守望模式（2026-09-16 补，**第 3 批直接用这个**）
worker 是**陆续**交还的，所以原本每收到一个完成通知就要手跑一次 `poll_all.py` ——
第 2 批我为此重复了 8 次，纯手工调度。加了 watch 模式后一次起够：

```
python poll_all.py --prefix <批次时间戳> --watch 25 --interval 90 --workers 6 --tries 45
```
- 循环「扫描 → 把当前可轮询的全收掉 → sleep → 再扫」，最多 25 分钟
- **退出条件**：本轮没收到任何新图 **且** 没有「worker 尚未提交」的任务 ⇒ 整批已收完
- 那个「尚未提交」计数就是判断还要不要再等的依据：
  `_grfal_task_id` 为空 = worker 还在提交路上，等下一轮；全为 0 才算真收完

☠ 派完一批就起一个 watch，别再手动一个个接——这是本案最值得改的一处流程浪费。

## `finish_all.py` — 批量走完透明链，产出可落库成品
**为什么需要它**：worker 交还轮询后那一轮就结束了，`poll_all.py` 只负责**下载**；
后处理本来要逐个 SendMessage 唤醒 worker 做 —— 派 12 个就要唤醒 12 次，我漏了整整两批
（盘点才发现「原图 31/40、成品只有 8/40」）。这条链步骤完全固定、不需要 agent 判断，脚本化更可靠。

```
python finish_all.py --dry                 # 列出会处理谁
python finish_all.py --workers 4           # 全跑
python finish_all.py --only 850214,850215  # 只跑指定件
python finish_all.py --native-alpha        # 强制按原生透明处理
```
- **自动分流**：图已有有效 alpha（gpt 原生透明）⇒ 跳过抠图与去绿溢，只做验证＋缩放；
  绿幕实底 ⇒ 走完整链 `remove_background → verify → despill → 复验 → 缩放`
- **幂等**：成品已存在就跳过，可反复跑
- 缩放一律等比进 350×350 居中，**绝不拉伸**

☠ **批量出图收工前必须对账「原图数 vs 成品数」** —— 只看 worker 报的 success 会漏，
那只代表它那一轮结束了，不代表产物完成。

### ☠ 两条实战判据（2026-09-16 收尾时踩到）

**1. `finish_all.py` 报 remove_background FAIL，先手动单跑一次再下结论**
砗磲、鲨齿王冠两件在并发跑时报 FAIL，**手动单独调用同一张图却一次就成功**
⇒ 是并发瞬时问题（服务端限流/抖动），不是图有问题。
`python finish_all.py --only <ID>` 重跑即过。**别因为一个 FAIL 就去重新生成那张图**。

**2. `--watch` 可能静默失效，收工前必须对账**
第 3 批起的 watch 进程跑完退出码 0，但**日志 0 字节、一张图都没收**。
而那 8 张图**在服务端早就生成好了**，直接跑一次普通 `poll_all.py` 全部拿到。
⇒ **watch 是省事的手段，不是可信的完成信号。**
收工前一律自己数一遍：
```
# 三层对账：有没有原图 / 有没有成品 / 差在哪
python -c "import glob; ..."   # 或直接 finish_all.py --dry 看还剩谁
```
同源判据（本 README 上文 GBK 段 + memory 第 7 条）：**报 failed / 没动静时，先看产物在不在，
再决定是重收还是重生成** —— 重新生成一次就是白烧一次 gpt。

## `shape_overlay.py` — 异形件占格核对（实机翻车后补的）
把成品图按 `FitIconToFootprint` 同规则叠在**真实格子分布**上，肉眼核「空格区是不是真的空」。

**为什么需要**：之前验收只卡包围盒长宽比，对矩形件够用；**异形件（格数≠行×列）还要卡缺角方位** ——
图的缺角必须和 shape 的缺角同侧。`850232 铁船锚` 就是栽在这：格子要 L 形（上宽下窄、右下空），
画成了左右对称的锚，用户实机一眼看出「应该 6 格却像只占 4 格」。

```
python shape_overlay.py     # 输出叠图到 scratchpad，逐件目检
```
改 `DK` / `NAME` 两个 dict 即可换一批件复用。

## `aspect_audit.py` — 宽高比体检（会不会在棋盘上超框）
```
python aspect_audit.py              # 退出码 1 = 有超框件
python aspect_audit.py --strict     # 连"偏瘦"也列出
```
客户端 `FitIconToFootprint` 按**包围盒长边**缩成正方形铺进格子 ⇒
**图比格子"方" = 短边撑出压邻格**（必修）；图比格子更极端 = 短边留白（显小，一般无害）。

☠ **判据别写成「图比 vs 格比谁大」**（我第一版就是，误报 11 件）——极扁件（1x4 铁链图比 14.7）
会被误判。正确是比**方度**：`squareness = max(r, 1/r)`，`squareness(格)/squareness(图) > 1.15` 才是超框。

**三条比例标准要同时卡**：长边方向 / 异形缺角方位（`shape_overlay.py`）/ 短边溢出（本工具）。
铁船锚就是修完缺角、比例又崩，被打回两次。

### ☠ `poll_all.py` 的幂等判据会跳过「同件重出的新图」（2026-09-17 踩到）
脚本按「目标文件已存在就跳过」实现幂等。但**同一件重出 v2/v3 时，目录里还留着上一版的
`<名>_raw*`**，脚本看到就跳过，**新图永远收不下来**，还报「整批已收完」。
⇒ 重出件**必须换文件名**（`--` 传 `<名>_v3_raw`），或直接用
`poll_grfal.py <grfal_id> <dir> <新文件名>` 点对点收。
判别信号：日志里写着「已存在 xxx_raw* → 跳过」但你明明在等新图。

### 💡 AI 出图「方向反了」时，翻转比重出可靠（2026-09-17 铁船锚实证）
铁船锚被打回三次：①缺角方位错 ②比例崩 ③比例对了但形状**左右镜像**。
第三次没再赌生成——**锚本身左右对称，直接 `Image.transpose(FLIP_LEFT_RIGHT)`**：
- 几何完全自然，看不出翻转痕迹
- **比例不变**（重出要同时赌中比例和方位两件事，翻转只动方位）
- 数字可验证：下半左右两侧的不透明占比正好对调（25.0% / 43.4% → 43.5% / 25.1%）
⇒ 判据：**物件左右（或上下）对称 + 只有方位错** ⇒ 翻转；形状本身错 ⇒ 才重出。

## `verify_deployed.py` — 「美术是不是被冲了」逐件 MD5 比对
用户怀疑美术被覆盖时跑它：把 `_FINAL_可落库_全量` 的 40 件定稿 × 客户端仓实际文件逐件比 MD5。

```
python verify_deployed.py     # 输出 一致/不一致/缺失 三类
```

### ☠ 「看着像被冲了」的头号原因不是被冲，是 **Unity 缓存**（2026-09-17 实证）
用户反馈「好像被冲了美术」→ 实测 **40 件 MD5 全一致、一件没少**。
真因：落库后我**只 reimport 了改动的 3 张**，其余 37 张从落库起就没在 Unity 里重新导入过，
Unity 认 Library 缓存 ⇒ 游戏里显示的还是旧图，看着就像被冲。

**排查顺序（先便宜后贵）**：
1. `verify_deployed.py` 比 MD5 —— 一致就**不是被冲**，直接跳 3
2. 不一致 → 查 `git log` 看谁动过、是不是合并/checkout 冲掉
3. 一致但界面还是旧的 → **整个目录强制重导**，不是只导改过的那几张：
```python
# 40 张宝物 + 2 背景全量 reimport（ImportAsset 第二参数 1 = ForceUpdate）
for p in paths:
    client.py invoke --type UnityEditor.AssetDatabase --member ImportAsset --kind call --args <p> --args 1
```
☠ **别用目录路径一次性导**——实测目录级 ImportAsset 只花 8ms（单文件要 581ms），等于没做事；
必须逐文件导。`AssetDatabase.Refresh()` 同样不可靠（38ms 空转）。
