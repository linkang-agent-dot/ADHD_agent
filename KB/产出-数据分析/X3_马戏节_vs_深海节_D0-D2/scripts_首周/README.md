# 首周对比脚本 · 重跑说明

口径权威在上级目录 `数据口径统一.md` §B。本文件只讲**怎么跑**。

## 依赖

脚本全部 `sys.path.insert` 后 `import x3_circus_daily`（`C:\ADHD_agent\skills\x3-festival-monitor\x3_circus_daily.py`），复用它的：
`_CIRCUS_SERVERS`(87服) / `_DEEPSEA_SERVERS`(59服) / `REV_EXPR`(USD口径) / `utc_range_where()`(UTC日切) / `PACK_OVERRIDE`(包→模块)。
取数走 `..\ai-to-sql\scripts\_datain_api.execute_sql`，需环境变量 `DATAIN_API_KEY`。
🔴 **禁止在脚本里另起一套礼包 ID 或服段清单** —— 要改归类去改 `x3_circus_daily.py` 的 `PACK_OVERRIDE`。

## 执行顺序（有依赖，按序跑）

| # | 脚本 | 产出（落 scratchpad） | 作用 |
|---|---|---|---|
| 1 | `w1_query.py` | `w1_raw.json` | 两期**各自实际服段**的 D0-D6 总览 / 族 / 子模块 / 逐日 / 基线 / DAU |
| 2 | `w1_half.py` | `w1_half.json` | 前半周 H1、后半周 H2 的族级拆分（两期各自服段） |
| 3 | `w1_srv59.py` | `w1_srv59.json` | **马戏限回共同 59 服**（主口径来源，稳健性检验） |
| 4 | `w1_srv59_half.py` | `w1_srv59_half.json` | 马戏@59 的半周 + 子模块 + 逐日 + 基线 + DAU |
| 5 | `w1_final.py` | `report_data.json` + `final.txt` | 汇总成渲染用数据，`final.txt` 是人读核对表 |
| 6 | `gen_report.py` | 上级目录的 HTML | 渲染单文件自包含报告（inline SVG，无外链） |
| — | `patch1/2/3.py` | — | 2026-08-07 验收整改补丁，**已并入 `gen_report.py` 与 `input_data_首周.json`，重跑时不要再执行** |

脚本里的 `B = ".../scratchpad/"` 是临时目录常量，换机器要改成本地可写路径。

## D13 收官回归怎么改（唯一待办）

马戏 W2（扭蛋机 / 拓荒者之城 / 星光巡演 / 周卡 / 寻宝线）D7 才开，首周切片看不到。收官时：

1. **改窗口**：`w1_query.py` 的 `PERIODS[*]["d6"]` → 马戏 `2026-08-13`、深海 `2026-07-16`；
   `w1_half.py` / `w1_srv59.py` / `w1_srv59_half.py` 里硬编码的日期同步改（搜 `2026-08-06` / `2026-07-09`）。
   半周切分建议改成 W1(D0-D6) / W2(D7-D13)，比前后半周更贴排期。
2. **补 W2 族**：`CIRCUS_FAM` 要加进 W2 才开的付费件 —— 扭蛋券礼包(`13029-13038`)、寻宝豪礼阶梯(`81302-81306`)、
   寻宝门票特惠(`81320-81322`)、星光巡演BP(`820011/820012/820099`)。归族口径先跟用户确认（首周这套族定义是 2026-08-07 用户拍的）。
   深海侧无对位件的，按「马戏独有」单列，别硬凑对位。
3. **周卡解禁**：首周马戏周卡为 0 是排期（W2 起），全周口径下就不再是 0，报告里那句「W2 才开」脚注要撤。
4. **服段照旧**：主口径仍用共同 59 服 + 87 服实际盘子双报（原因见口径文档 B2，这是本案头号坑）。
5. 跑完对 `final.txt` 肉眼核一遍再渲染；收工派 `task-checker type=data-analysis`。
