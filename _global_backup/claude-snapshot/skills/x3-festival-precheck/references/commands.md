# 机检命令册

> 全部对过 `--help`（2026-09-22 实测），可直接抄。
> `T=C:\ADHD_agent\KB\方法论\tools`　`GD=C:\x3-project\gdconfig`　`PRJ=C:\x3-project`
> ☠ 中文输出撞 GBK 控制台会崩，一律 `PYTHONIOENCODING=utf-8` 或 `-o` 写文件再看。

## 主入口

```bash
python C:\Users\linkang\.claude\skills\x3-festival-precheck\scripts\precheck.py \
  --repo %GD% --group 147,148 --ref origin/dev_festival \
  --prev-kw 马戏,深海 --prev-id 101028,102244 --client %PRJ% \
  --out 封包前机检.md
# 退出码 1 = 有 BLOCK
```

## 累充白名单辅助圈包（新PAY-A已集成正式链，旧RC-02并集法已替换）

```bash
python %T%\x3_recharge_whitelist_scan.py --repo %GD% --group 147,148 --diff <白名单活动ID>
```
- `--group` 会自动把该 hub 下所有 AO 的 ChainPackID 并进来 —— 专治「扫完之后又新建活动」的漏配。
- ☠ `--group` 会把**共享链**一起算进来（大富翁成就礼包 ChainPack 463 多数节日**不进**白名单），
  看到它报「漏配」先确认本节日口径。
- 其余入口：`--bps`(通行证/福箱BP) `--bpfund`(星光集结 82xxxx) `--visit` `--wish` `--dailypack`
  `--flashsale` `--voyage`(成就礼包+存钱罐) `--weekly-tier` `--ticket-item`。

## Reward 组体检（加行前/后都跑）

```bash
python %T%\x3_reward_group_fix.py --repo %GD%            # 只体检
python %T%\x3_reward_group_fix.py --repo %GD% --fix      # 实际挪号
```
查：同组行 id 连号 + DisplayOrder 重复 + DropType/DropPara 缺失。
☠ 新行追到文件末尾 100% 被导表拦。`DisplayOrder` 全表惯例＝该行自己的 col0。

## i18n

```bash
python %T%\x3_i18n_txt_gap_scan.py --ref origin/dev_festival --base origin/master   # ★封包必跑：全表 TXT_ 字段缺 key（precheck 的 I18N-01/PACK-07 只覆盖活动名+礼包名，2026-10-10 万圣漏报 202/222）
python %T%\x3_autokey_i18n_audit.py --repo %GD% --show 20        # 自动 key 覆盖率
python %T%\x3_i18n_key_audit.py --ids 101031 101032             # 指定 ID 的 key 缺失
python %T%\x3_i18n_keyset_diff.py --merge <merge-sha>           # 合并有没有净丢 key
python %T%\x3_i18n_keyset_diff.py --before <sha> --after origin/qa
```
☠ Text 表首列是 `TXT_A|TXT_B` 打包形式，**数 key 必须拆 `|`**，不拆会把正常重组算成大批丢失（虚高 2.7 倍）。

## DK / 美术资源

```bash
python %T%\x3_dk_registry_check.py --ns Activity Item Video --only-bad
python %T%\x3_dk_registry_check.py --file dk清单.txt --ref origin/dev_festival
python %T%\x3_dk_audit.py --grep anniv --only-bad        # 图/注册/白名单三层
python %T%\art_spec_check.py <png或目录> --slot 540x500 --preview-dir out
```
☠ `x3_dk_registry_check` 的 Display key **不带 `DK_` 前缀**，带了是假阴性。

## 活动四层体检（外键/DK/i18n/残留词）

```bash
python %T%\x3_activity_audit.py dump-client --help        # 先出 clientdump
python %T%\x3_activity_audit.py audit --repo %GD% --clientdump <dump> \
  --actv 101031:ActvCrafting:ContentID:1031:周年福箱 --groups 147 148 --badwords 马戏 深海
```
🔴 盲区＝只看配置，**查不出客户端代码里按 cfgID 写死的依赖**，必须另跑 CODE-01 那条 grep。

## 引用完整性 / 死窗口

```bash
python %T%\x3_ref_integrity_check.py --repo %GD% --table Pack --ids 81323,81324 --show
python %T%\x3_ref_integrity_check.py --repo %GD% --table TimeCycle --dead-window
```

## 兑换 SKU 同质化 / 货架

```bash
python %T%\x3_sku_homogeneity_audit.py --repo %GD% --whitelist-actv 100601 --price 115
python %T%\x3_festival_shelf_audit.py --monitor <监控脚本> --tickets 周年   # 上线后用
```

## 合并四层审计（发版前）

```bash
python %T%\x3_merge_lossaudit.py <base> <ours> <theirs> --merged <合并提交>   # 丢行
python %T%\x3_merge_serial_scan.py <qa合并前> <对侧> <合并结果> --now --repo %GD%  # 串列
python %T%\x3_merge_valueaudit.py <合并提交>                                  # 值级
python %T%\x3_merge_id_collide.py <合并前提交>                                # 撞号
```
☠ `valueaudit` / `id_collide` 把 `REPO` **写死在脚本里、没有 --repo**，在 worktree 里跑是假绿灯且照打 ✅。
复制副本改 REPO 再跑，并逐条核回显里的提交 SHA/日期是不是你自己那笔。

## 部署规划 / 提单

```bash
python %T%\x3_actv_deploy_plan.py --keyword 周年庆 --groups 147,148 --audit       # 只读体检
python %T%\x3_actv_deploy_plan.py --keyword 周年庆 --groups 147,148 \
  --md "2026-09-11 00:00:00" "2026-09-17 23:59:59"                                # 出提单表
python %T%\x3_server_list_check.py --gd %GD% --file servers.txt --max-id 2600
```
★ `--groups` 强烈建议带上：只靠 `--keyword` 会漏掉备注为空的活动。
☠ `--md` 结束时间填整点 `00:00:00` 会被自动退 1 秒，同一份表别混用两种写法。

## 导表

```bash
cd %GD%\Tools\table_exporter && python ExportTable.py          # 本地，exit 0 才算过
python C:\Users\linkang\.claude\skills\x3-config-export\scripts\jolt_verify.py <分支名>
```
☠ 本地不跑 `tsv-schema-gate`，本地 exit 0 ≠ Jenkins 会过。
☠ 判成败别用 `| tail; echo $?`。


## 新付费点连带项：直接运行

```powershell
python -X utf8 C:/Users/linkang/.claude/skills/x3-festival-precheck/scripts/precheck.py --repo C:/x3-project/gdconfig --group 168,173 --ref origin/dev_festival --prev-group 149,172 --payment-links-only --out current.md --json-out current.json
# 也可 --ao 106153,108502,101048,103913,102278（替换--group，提供本次完整AO范围）
# 返回1表示本批配置/提单存在BLOCK，并非工具运行崩溃；返回2为参数/非法ref错误。
```

默认读生产iGame全分页，仅GET。想复用已保存的证据：`--igame-snapshot igame-complete.json`；该文件必须有source/captured_at/complete=true/total/orders，total必须等于完整去重订单数。认证配置沿用igame-x3-activity-deploy：prod ~/.igame-auth.json；dev ~/.igame-auth-dev.json，`--igame-env dev`才切dev。

### A/B 范围豁免和 D 已批准回收例外（文件）

```json
{
  "version": 1,
  "exemptions": [
    {
      "check": "A", "kind": "cumulative",
      "ao_ids": ["100652"], "pack_ids": ["1939301"],
      "reason": "示例：独立玩法礼包按已批准范围不计此累充；使用前换成真实ID和决策",
      "evidence": "批准记录路径或单号，不能留示例"
    },
    {
      "check": "B", "kind": "bp", "ao_ids": ["109330"],
      "reason": "示例：该主玩法设计不设额外BP；使用前核实",
      "evidence": "实际批准记录路径"
    }
  ]
}
```

用`--exemptions approved.json`。A kind=cumulative/daily；B kind=cumulative/daily/bp/previous。必须有reason+evidence，ao_ids（A另有pack_ids）只接受确切数字清单；`*`/空理由无效。可填expires_at限制有效期。未命中的豁免WARN提示清理审核，工具不替用户删除文件。**示例ID不构成豁免批准，不可为了清空BLOCK把所有缺项自动抄进去。**

A 自动遵循计分模式：累充白名单为空是全局900；每日充值读取`ActvKvkTask.Group=AO.ContentID`，只有包含902才消费白名单；只有901不参与A核包。每日任务组缺失报未核BLOCK，不能当成豁免。901+902仍查902白名单，空表也会报缺包。原先为10071708/103913登记的A豁免不再需要，保留输入会收到“未命中”WARN。

D 条目示例（加入同一exemptions数组，ID与原话均需实际核实）：

```json
{
  "check": "D", "kind": "approved_recycle", "ao_ids": ["108502"],
  "item_id": "8501002", "reward_id": "850310", "approved_unit": {"1008": 1},
  "reason": "用户指定打捞币回收冒险阅历×1，覆盖兑换币1加速通则",
  "evidence": "commit feb04194b29；d1_分诊_20261113.md",
  "approval_quote": "用户已定：打捞币回收选方案①，新建Reward内容冒险阅历1008×1",
  "approval_source": "2026-11-05T02:15Z，会话883fea42，leader linkang-c3给linkang-53"
}
```

`ao_ids/item_id/reward_id`精确匹配，`approved_unit`必须与当前确定性Reward的实际道具、数量完全相同；缺原话/出处或Reward涨价/改道具均不得豁免。输出仍列通则单价、实际单价、`rule_pass=false`及exemption批准记录。没有批准的折扣券、兑换币宝箱继续BLOCK。商城货币按`启用ShopItemCfg.ConsumeItem → 启用ShopCfg`识别兑换用途，名称、描述、TopResource不作为用途依据；实际抽奖消耗优先于兑换用途。

### 排期、总敞口与历史自查

```json
{"activities":[{"ao":"108502","start":"2026-11-23T00:00:00Z","end":"2026-11-30T00:00:00Z","servers":["3080"]}]}
```

传`--schedule-json schedule.json`，按每一期/每目标服核对；iGame结束秒和半开区间允许1秒差。仅有业务日/未定精确窗时，不要代填成已批准秒级排期；不传将明确WARN窗口未核。

```json
{"as_of":"2026-11-13T00:00:00Z","source":"余额查询回执路径","balances":{"1235":1000}}
```

传`--balances-json balances.json`，输出单价及总敞口min/max；无存量就是“未核”，不能写0。

```powershell
python -X utf8 C:/Users/linkang/.claude/skills/x3-festival-precheck/scripts/test_payment_links.py
python -X utf8 C:/Users/linkang/.claude/skills/x3-festival-precheck/scripts/regress_payment_links.py --repo C:/x3-project/gdconfig --igame-snapshot igame-complete.json --out-dir historical
```

六例历史ref来自git log/真实修复commit；F按完整留存列表createdAt回溯，不能证明已删单和当时状态。当前tip运行另存current.md/json，豁免前后保留差异。JSON中checks是机器判据、details含实际包归属、逐AO白名单、配套、回收、每个宿主/期/服的提单证据。
