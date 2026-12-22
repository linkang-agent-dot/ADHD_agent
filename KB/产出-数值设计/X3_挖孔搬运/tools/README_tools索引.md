# tools/ 脚本索引（挖孔数值线）

> **接管须知：这里 22 个脚本口径不统一，别随手挑一个跑。** 现行口径 = **1 USD = 1000 钻**
> （★与官方充值 500 钻/USD 不同，见 memory `reference_x3_roi_valuation.md` §一·五；这条已错过两次）。
> 数据源 = `snap/` 里 25 张 tsv 快照，**2026-09-21 已刷到 `origin/dev_festival @ 27e9d7e7`**（含 MR !806/!827）；
> 旧快照归档：`snap_e7bab065/`、`snap_27e9d7e7/`。**快照指纹存在 `snap/_REF.txt`，由 `dig_sheet_level_block.py --refresh-snap` 写**
> ——☠ 禁止在出数/写表时现取 `git rev-parse origin/dev_festival`：数据读的是本地快照，别的会话中途 fetch 一下指纹就和数据对不上（2026-09-21 实摔，表里写了 @483494d9 而数据是 @27e9d7e7）。实测两版对挖孔数值**零差异**（奖励行逐字相同，
> Shape 只改了缺角方位、格数不变）⇒ `23_`/`25_` 的结论继续有效。

## ✅ 现行（FINAL，认这三个）

| 脚本 | 干什么 | 对应产物 |
|---|---|---|
| `dig_budget_1000.py` | **付费深度主脚本**。「$N 能买多少铲、推到第几关」全渠道贪心分配器（BP 2263 + 成就 121 + 连锁 859 + 累充 8503）。`--no-pack-gem` 切到「不计礼包搭售钻」口径 | `21_全渠道铲子成本与1000刀预算_20260918.md` |
| `dig_level_table.py` | **逐关明细主脚本**。import 上面那个复用 `NEED`/`LGEM`，输出 1-100 关成本/价值/ROI + 10 关分段 + 路标。双成本锚（直售 $0.20 / 有效 $0.1324）。`--md` 预留 | `23_逐关成本与价值明细_20260918.md` |
| `dig_sheet_milestone_block.py` | **刷页签累计里程碑表**（行 90-103）。☠ 改了口径：原表「累计消费」是**标价**（铲×$0.20），不是玩家真花的钱；现在并列「实付（最优买法模拟）」与「标价」，倍数以实付为准（满100关 实付 $1,790 vs 标价 $3,079） | 页签行 90-103 |
| `dig_merge_preview_snap.py` | **两条未合入分支的合并预览**（行级 3-way，key=RewardID+ItemID：A 改过取 A、否则 B 改过取 B、都改报冲突），顺带同步 B 侧 `Item__Item.tsv`（不然页签显示裸 ID）。刷页签前先跑它。☠ 不是 git merge 的替代，真落地仍按 先合 tiamat → atlas rebase | 页签第七/八节 |
| `dig_sheet_ach_block.py` | **刷页签第七节成就礼包**（行 183-199，含新增的「紫夜迷航（纪念卡）」列）。`--write` 才落表 | 页签第七节 |
| `dig_memcard_apply_plan2.py` | **把 31_ 方案甲落到 Reward 表**：22 处改量/改铲（带旧值断言）+ 15 行删卡 + 5 组新增卡行（走 `reward_group_migrate.py` 保 seq 连续）。`--dry-run` 先空跑 | `31_` 第七节 |
| `dig_memcard_path.py` | **纪念卡付费路径核算**：卡分几级、每级要多少张、$X 能拿几张、集满要多少刀；`--replan` 出「压低价档+非卡档补铲+关卡侧前移」的改造试算。`--repo` 可指到**未合入的分支 worktree** 读投放。☠ 评估必须用「集卡玩家买法」，默认的铲/$ 贪心会跳过带卡但铲效率低的档 | `31_紫夜迷航纪念卡投放核算_20260921.md` |
| `dig_token_curve_flatten.py` | **逐关投放曲线平滑器**（总量守恒、只改数量、分轨）：A 全拉平 / B 双轨各拉平 / C 双轨+保序回归单调。换 `--item` 和 `MILESTONES` 即可复用。☠ 与 `seg_roi_retune.py` 分工：那个是**抬档**(改总量)，这个是**平滑**(不改总量) | `30_万能信物曲线平滑方案_20260921.md` |
| `dig_page_audit.py` | **体检回扫**：把页签第二节 30 条逐条拿当前 snap/ 重判（仍成立 / 已修 / 已变 / 看实值），出 `29_页签体检回扫_20260921.md`。加新条目=在文件里加一个 `say(#, 判定, 实值)` | `29_页签体检回扫_20260921.md` |
| `dig_sheet_level_block.py` | **刷 GSheet 第八节主线关卡明细**（行 201 口径说明 + A202:Q302）。复用 `dig_level_table` 同口径，双成本锚各占一列；写前自动 `backup_tab`。`--write` 才落表，裸跑=只打印。★无锚项**按「GEM 里没有价格锚」动态判**，不写死 ID（54001/54002 已被 180058 纪念卡 / 5301702 返场皮肤替换） | GSheet `X3-挖孔(异星探索)` gid=1340526752 行 201-302 |
| `box_roi_pure_item.py` + `box_roi_sensitivity.py` | 周年福箱（ActvCrafting 1518/1519）纯道具 ROI + 勋章定价口径自证（离散度法）。第二个脚本 import 第一个做敏感度 | `22_福箱纯道具ROI_20260918.md` |

**关键实现约定（改脚本前先看）**
- 铲子需求是**期望值** `K(N+1)/(K+1) x CostNum`，K 来自 `ActvDigKeysTreasure.Shape` 按 `;` 分段计数、TreasurePool 有权重则加权平均；N = `BoardRows x BoardCols - len(BlockedCells)`。不是保底、不是最坏情况。
- 奖励里出现的**打捞铲不计价**（消耗品，价值已由关卡奖励体现），否则自循环虚高。
- 表头**不在第 1 行**：一律用 `hdr(rows, '某列名')` 在前 12 行里找，返回 `(colmap, 数据起始行)`。硬编码行号必翻车。
- 无钻锚项（缚饰自选匣-紫 4800020、外显 54001/54002、福箱外显、1230、2022 VIP）**单列不并入**（§一·六裁定）。
- 货币定价一律**先跑「兑换店全档折算 + 看离散度」**取最低离散那套，禁从投放文档标称 ROI 反推（福箱 2.38x 就是这么错的）。

## ⚠️ 已废 / 早期快照（别拿来出数）

| 脚本 | 为什么废 |
|---|---|
| `dig_roi_by_level.py` | **口径错**：文件头写 1 USD=500 钻。已被 `dig_level_table.py` 取代 |
| `dig_level_roi.py` | 早期逐关版，产物是 `levelroi.json`/`levelroi.txt`。功能已并入 `dig_level_table.py`，只作为 `levelroi.json` 的生成器留着 |
| `dig_roi_full_account.py`、`dig_depth_analysis.py`、`dig_plan_ab.py`、`dig_pay_path_sim.py` | 09-16 A/B 方案期的分析件，读 `levelroi.json`。**方案 B 系数需按订正后的分段 ROI 重算**才能再用 |
| `dig_roi_recheck.py`、`roi_recheck.txt`、`dig_extract_build.py`、`built.json` | 一次性核对/中间件 |
| `dig_sheet_rows.py`、`dig_sheet_write.py` | **整页重刷**用（读 `built.json`/`levelroi.json` 老口径，页头还写着 @ed6578d6）。☠ 别拿它刷第八节——只刷那一块用 `dig_sheet_level_block.py`；要整页重刷得先把这两个脚本的口径也迁到 1000 钻 |
| `bp_clone_levels.py`、`bp_clone_track_rewards.py`、`bp_retune_track_to_target.py` | BP 2263 建轨/调轨，已落表 |
| `seg_roi_retune.py` | **段 ROI 抬档求解器（通用·可复用）** | 「把某段 ROI 调到 X」的解法：case 化配置(levels 洼地关候选档 / keep 不动关 / span / before)，强制两条约束——①只抬数量不换道具 ②段内各关抬后 ROI 收敛在窄档(--lo/--hi)，避免「拿 1.9x 的关补 0.2x 的关」。跑 `python seg_roi_retune.py dig71_80 [--target 1.4]`；新任务照抄一份 case 别现写脚本。判据与坑见 memory `reference_x3_roi_valuation.md` §十九 |
| `chain_add_free_tiers.sh`、`recharge_build_tiers.sh`、`reward_append_rows_to_existing_groups.sh` | 配置写入重放脚本，已执行 |
| `sim_actv_window_packs.py`、`dig/` | 窗口/货架模拟中间件 |

## 未闭环（接手要知道）
- 🔴 `18_ROI横比与AB方案` 的横比行「福箱 2.38x > 弹弹乐 1.22x > 挖孔 1.04x」**已作废**，福箱那格要用 `22_` 的数重算。
- 🔴 方案 B 系数（关卡奖励 x1.725）建立在旧分段 ROI 上，需按 `23_` 的订正分段重新推。
- 🔴 71-80 关塌陷段（0.60x）尚未拉平；断点是 72/77 关只给打捞币、79 关纯无锚匣，改这三关即可，不用整段重配。
- 🔴 4302 养成材料自选宝箱仍未定价，横比表里那格照旧空着。
- ~~累充白名单决策未落~~ ✅ **2026-09-21 实查已落**：AO 101040 的 `RechargePointPackWhitelist` 共 161 个，**24 个挖孔礼包全部在内**。
  `dig_budget_1000.py` 的 `RECH_COVERS_DIG` 已从写死 `False` 改成**按白名单读表现算**（同批把 `FREE_SHOVEL`/`FREE_GEM` 也改成读 ActvTask 图鉴里程碑现算，原来三个常量全写死、已过期两次）。
  现行 $1000 = **8,830 铲（付费 7,950）/ 第 84 关 / 有效单铲 $0.1257**（旧的 8,080/第81关/$0.1388 是「累充不生效」假设下的，作废）。

## 口径约定
- **打捞币 8501002 = 0.4 钻/币**（兑换店自证 500币=1铲=200钻 @1USD=1000钻）。☠ 2026-09-18 前所有脚本写的 0.2 都是踩了 500钻/USD 老坑；现行两个脚本已改 0.4，⚠️已废那几个没改，别拿来算数。

## 2026-11-18 参数化版本（黑五 W2 累充核查）
- `dig_budget_param.py`：同 `dig_budget_1000.py`，但快照目录、累充、天数都用环境变量传：`DIG_SNAP=<tsv目录> DIG_RECH=<累充ContentID 8503|8505> DIG_RECH_AO=<白名单AO 101040|101048> DIG_DAYS=<活动天数 周年8/黑五7> [DIG_DAILY=5]`。累充档位从 ActvTask 读表计算；每日豪礼按「每天 5 铲 × 天数」计入；连锁每日刷新的上限从写死 14 天改成 DAYS。tsv 快照用 `git show <commit>:gdconfig/tsv/X.tsv` 导出到临时目录，**不要**用 snap/（那是合并预览，不是 df 实况）。 11-18 新增 `DIG_EXTRA_FREE=<铲>`：挂机打捞币兑换铲（每 6 小时最多领 360 分钟；4500 币换 10 把限 20 次、500 币换 1 把限 200 次）和拼图 101845 的 40 把，口径见 `X3_11月黑五节日\挖孔W2_累充投放核查_20261118.md` 第 9 节；`dig_score_target_min_cost.py` 同步读取。
- `dig_budget_param_plans.py <目标通关$> <目标ROI>`：求解 A（关卡奖励等比缩放）和 B（铲需求等比放大）。`dig_budget_param_costnum.py`：B 的整数版，CostNum+1 按段试。
- 报告：`KB\产出-数值设计\X3_11月黑五节日\挖孔W2_累充投放核查_20261118.md`
- 11-18 补：`DIG_RECH=none` 表示没有累充，`DIG_DAILY=0` 表示没有每日，`DIG_NOBP=1` 表示买不到通行证（用于「第一版」这类渠道还没挂上的快照）。`dig_budget_param_clear.py [预算...]` 一条命令出「打通 100 关成本 + 各档推进/ROI」。
- `dig_score_target_min_cost.py <分数...>`（11-18）：106031 这类「每耗 1 铲 = 1 分」阶段奖的最低花费穷举。福利关铲按推进关数逐步解锁（窗口表 `dig_welfare_windows_8501.txt`），累充 / 每日也算进去。☠ 工具里 `FREE_SHOVEL=600` 默认 580 福利铲一次到手，小预算下会高估，算小额路径必须用这个脚本。
- `dig_budget_param_cut.py <目标ROI> [--all]`（11-18）：方案 A 砍关卡奖励的整数解（默认只砍 52003）。
- 11-18 `dig_apply_cut_52003.py <Reward__Reward.tsv路径>`：把 `dig_budget_param_cut.py` 算出的逐行结果落进 tsv。按表头英文名 RewardID / ItemID / MinNum 定位列，断言旧值、要求 25 行全部命中，只改那一格并按原字节写回。PLAN 字典＝11-18 黑五 W2 ×0.76 那版（!5856 / !5857）；换系数就把 cut 输出抄进 PLAN。☠ `dig_budget_param.py` 只模拟 $1000 预算，打通 100 关的 ROI 只有 `dig_budget_param_cut.py` 那一行（k=… clear $…）会给；验改后的 tsv 时，用 DIG_SNAP 指向 worktree 跑 `dig_budget_param.py` 对 $1000 的数。
