---
name: x3-i18n
description: X3 配置中 TXT_ 字段从配置写入→扫描→翻译→Text.xlsx/GSheet 全流程，含 i18n key 命名规则和触发占位符现象
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9fa379f1-8095-4bed-9a37-401c299ba495
  modified: 2026-08-03T06:17:24.129Z
---

## ★★ X2 搬来的文案落 X3（2026-08-03 限时抢购 34 条实战，**新链路，有专用工具**）
🛠️ **工具**：`KB\方法论\活动程序开发\tools\x2_i18n_to_x3.py`（`check` 体检 → `land --go` 落表；所有坑已内置断言）。配套资产搬运工具 `x2x3_asset_port.py`。
**来源**：X2 Editor `Tools ▸ X2 ▸ Prefab Asset Export` 勾「导出 TFWText 本地化 TSV」→ `localization_keys.tsv`（key + 17 语）。

**九个坑（都实际踩过或差点踩）**：
1. **X3 Text 表接受 `lc_*`/`LC_*` key，不强制 `TXT_*`** —— 表里本就有 `lc_ui_guaranteed`/`lc_ui_tap_blank_close`/`LC_MENU_congratulations_cap`。⇒ **X2 的 key 原名直接录，不改 prefab**（改 prefab 才是真风险）。备注列沿用已有格式 `<模块>迁移-X2;X2:<原key>`。
2. **键值列是 `|` 分隔多 key 行**（27269 行里 4299 行多 key，展开 65782 key）⇒ 判 key 存在必须 `split('|')`，否则重复录。
   ⚠️ **反向症状同样致命（2026-08-24 周年庆实证）**：用 `grep -cP "^KEY	"`（行首精确匹配）查覆盖率，会漏掉所有多键行 → 得出**「i18n 全缺」的假结论**，然后去补一批本来就存在的 key。当时误判了大富翁三期的 ActvName/ActvDesc「一条都没有」，实际是齐的（打包在多键行里）；真缺的只有 IslandGroup 5 的 24 格岛屿名/介绍。⇒ **查覆盖率和查存在性是同一件事，都必须先按 `|` 拆分再判**，别用行首 grep。
3. ⛔ **写 tsv 禁用 `utf-8-sig`** —— X3 的 `Text__Text.tsv` **无 BOM**，用 utf-8-sig 写会加 BOM，首行表头被 git 判「删1加1」污染 diff。读用 utf-8-sig 无妨（剥 BOM），**写必须 utf-8**。校验 `head -c 3` 应为 `6f7074` 不是 `efbbbf`。
4. ⛔ **官方 `i18n_leak_audit.py` 两个盲区，必须自己再按行审**：①`--changed` 在增删行后打印「行数与HEAD不一致→退回全表审计」，报出几百条全表历史问题（`Text_ErrCode*` 本就不翻）淹没你的改动；②`--grep <主题词>` **圈不到 key 里不含主题词的行**——限时抢购 30 条里 5 条（`lc_ui_get_now_cap`/`LC_IAP_scene_limit`/`LC_IAP_vip_super_sale`/两条 `box_botton`）逃过 `--grep flashsale`，**真泄漏恰好就在其中**。
5. ⛔ **别默认 X2 译文干净——它自己就带泄漏**：`LC_IAP_vip_super_sale` 的 sp/fr/id/de/zh/ru/po/tr/th **9 列照抄英文 `SUPER SALE`**；`LC_IAP_flashsale_value_promotion` 的 cn/zh 是英文 `VALUE PROMOTION`（其余 14 语都译了⇒本该译）。搬 X2 译文＝把 X2 的泄漏一起搬过来。
6. **X2/X3 术语冲突，游戏专名要按 X3 改写**：「商会」X2 用 Syndicate 系（Sindicato/Syndikat/신디케이트/Синдикат/シンジケート），X3 用 Company 系（参照 `TXT_ActvOnline_ActvName_103701` 商会征召令）。⚠️ X3 自己也不完全统一（Company/Aurum/Guild 都有），取主流 Company。
7. **语言覆盖：X2 给 15 语，X3 要 16 语，只差 `ua`（乌克兰语）** —— X2 多出 `ar`/`vi` 是 X3 不用的。ua 按 X3 现有术语翻（宝箱=Скриня / 大奖=головний приз / 分享=Поділитися / 拥有数量:{0}=У власності: {0} / 开启=Відкрити / 限购=ліміт）。
8. ⚠️ **X2 tsv 表头 `id` 出现两次**：第 0 列是 key 的 `id`，第 15 列才是印尼语。`header.index('id')` 会取到 key 列 ⇒ **必须按位置取列**。
9. **直写 tsv 的新 key 别再跑 CompositeI18n**（skill 陷阱 6）——会标回「新增」，译文下轮被重翻。走「场景 A：直接改语言列」。

**分支**：写 gdconfig 前必 `git branch --show-current`。旧的 `feature/flashsale-tables` 是空壳（独有 0 提交、落后 dev_festival 259 个），别在上面接着干 ⇒ 从最新 `origin/dev_festival` 切新分支。X3 隔离闸门若拦，先核对「未收尾改动确实是本会话产生的」再建放行标记 `~/.claude/.x3_gate/<sessionId>.ok`。

## 已接入 quality-gate 自动验收（i18n 类）
跑 i18n/生成多语言**开工时建标记** `~/.claude/.pending_verify/<任务>.json` = `{"task":"<名>","type":"i18n","text_table":"<Text表ID或路径>","data_dir":"<跑CompositeI18n的data目录>","status":"pending"}`；
**收工被拦时**派 `task-checker`(type=i18n) 跑验收（清单见 `C:\ADHD_agent\.claude\quality-gate\i18n-checklist.md`：key命名规范/`_backup_*.xlsx`未移出 等客观项 + 重复key warn）；全过删标记，有 blocker 列给用户定。

## ★补单个缺失i18n key走skill的实战坑（2026-06-29·补TXT_ActvOnline_ActvName_106103实录）
跑 x3-translation-automatic 补「某AO/配置漏的单个TXT key」时连环踩：
1. **CompositeI18n只读xlsx不读tsv**(`gen_i18n_imp.py:74` 只认.xls/.xlsx)→xlsx已下线gitignore→**必先`python scripts/sync_xlsx_tsv.py --from-tsv --all`重建全部xlsx**(本地throwaway·不提交)喂扫描器。
2. **重建的xlsx把数字id列写成文本**→`gen_i18n_imp.py:118` 对Research表做`value%100`(取模)→`TypeError: not all arguments converted`崩(只Research做取模·别的表id用作字符串拼接没事)。**修=`openpyxl`把`data\Research.xlsx`数据行(row7+)col1文本id转int**(本次5362个)再重扫。
3. **不能"移走崩溃表绕过"**:`writeFinalExcel`(`gen_i18n_imp.py:279`)对**现有Text里、本轮没扫到的key标FieldStatus.Deleted**→移走Research会把它全部key误标删除。**必须全表扫完**。
4. **扫描会标一堆"已修改"噪音**(本次1600个·重建漂移/历史未译gap·jp缺/zh未转繁)。补单key时**别同步整个Text.xlsx→tsv**(会带进1600噪音)→**只把目标key一行手写进`tsv/i18n/Text__Text.tsv`**(克隆同主题已译行如`TXT_Pack_Name_211016`「深海居所/Abyssal Abode」16语言术语·改key+把"特惠"换"装饰"逐语言)。验证=`git diff --stat`只1行 + `i18n_leak_audit.py --grep <key>`✅无泄漏(注:`--changed`是全表口径会刷屏预存噪音·别被吓到)。
5. **翻译skill的SKILL.md流程含`git checkout dev`**→工作目录被切到dev分支→commit误落dev(`[dev xxx]`)→**cherry-pick回dev_festival**(`git checkout dev_festival && git cherry-pick <hash>`)。补深海i18n务必确认在dev_festival提交。
6. i18n表16语言列:key/status/note/**cn,en,sp,fr,id,de,kr,zh,ru,ua,jp,it,pl,po,tr,th**(skill旧doc写10语言已过时·实际16)。

## ⚠️ 合并后 i18n 的「打包串 vs 独立行」形式会变，核 key 要按出现次数查重（2026-09-09 实证）

我把期2 的 key 挂进期1 那行的打包串提了 MR（`...Label_134602|...Label_134702`），
合最新 qa 时对方也在补同批角标 key ⇒ **driver 把我挂进串里的那两个 key 合成了「独立成行」**。
`git diff --stat` 显示 `i18n/Text__Text.tsv | 2 ++`（纯新增、无删除），跟我提交时的 `2+/2-` 不一样。

**⇒ 结果对不对，别看形式，按「每个 key 出现几次」查**：
```python
# 按 | 拆开数每个 key 出现次数，>1 就是重复行（会踩「重复key取首条」）
cnt = Counter(k.strip() for ln in open(tsv, encoding='utf-8')
              for k in ln.split('	')[0].split('|'))
```
本案核完：4 个 key 各出现 1 次、零重复、16 语齐 ⇒ 合并结果正确，只是形式变了。

☠☠ **改某个 key 的值时，先查它在单键行还是打包行——搞错会造出重复 key**（2026-09-09 又踩）。
我批量改 18 个 `TXT_Pack_Name_*` 的值，脚本逻辑是「已存在就改、不存在就新建」，
但对多键行 `TXT_Pack_Name_211143|TXT_Pack_Name_211144` 打了「跳过（需人工）」，
**然后又走到新建分支**给这两个 key 各建了一行 ⇒ 两个 key 各出现 2 次，会踩「重复key取首条」。
⇒ **改值的正确姿势**：打包行要**改行内那 16 语的值**（整行共用一份值，行里所有 key 一起变），
不能新建单键行；只有该 key 完全不存在时才新建。改完必按出现次数查重：
```python
cnt = Counter(k.strip() for ln in open(tsv,encoding='utf-8') for k in ln.split(chr(9))[0].split('|'))
assert all(v==1 for v in cnt.values())
```
⚠️ 推论：**打包行里的 key 无法单独改名**——同行所有 key 共用一份译文。
要给其中一个起不同名字，得先把它从串里摘出来单独成行（本案 211143/211144 恰好同名，改行内值即可）。
🔵 **顺带一个有用的结论：独立行比挂打包串更抗冲。**
打包串是**整行重写**，任何基于旧基线的合并/重建都可能把串里后加的 key 挤掉
（见下一段 `TXT_Pack_Tag_130070/071` 的实证）；独立行只影响自己那一行。
⇒ 手工补少量 key 时，**独立成行比挤进大打包串更稳**（别挂进那种 68 key 的巨串）。

## ☠☠ 你加的 i18n key 会被别人「旧基线分支」的合并静默冲掉——合了之后必须复查（2026-09-08 亲身实证）

**事故**：MR !618 往 qa 补的 `TXT_Pack_Tag_130070/130071` 挂进 Tag 打包串，合进 qa（`ad94ab8d`）**确认存在**；
两小时后再查 **key 又没了**。沿 `git rev-list --first-parent origin/qa` 逐个 `grep -c` 找断点，定位到
`68d51746 Merge branch 'qa' into feature/hero-interact-affix-qa-20260907` —— 那个 feature 分支是**旧基线快照**
（同批的 `5052cf66` 提交信息自己写着「原分支是旧基线快照，直推会丢 **277 个 key**」），合进来时把后加的 key 一起冲没了。

**为什么静默**：`Text__Text.tsv` 的 col0 是「同 CN 多 key 用 `|` 打包」的**整行字符串**。
任何基于旧快照的分支合并/i18n 重建都是**整行重写**⇒ 后加的 key 从串里消失，
**行还在、值还对、零冲突、零报错**，丢行审计也查不出（那一行的其它 key 都在）。

**⇒ 铁律：改过 i18n 的 MR 合掉之后，隔一段时间/在下一批合并之后，必须回查自己的 key 还在不在。**
只看「我提交了、MR 合了」＝可能已经被回滚而不自知。

**查法（两个，都用得上）**：
```bash
# ① 单点复查（注意按 | 拆，别用行首精确匹配）
git show origin/qa:tsv/i18n/Text__Text.tsv | grep -c "TXT_Pack_Tag_130070"

# ② 全量集合对比：一次看出两分支「谁缺谁多」，能抓静默回归
python - <<'PY2'
import subprocess
def keys(rev):
    raw=subprocess.run(["git","show","%s:tsv/i18n/Text__Text.tsv"%rev],capture_output=True).stdout.decode("utf-8","replace")
    s=set()
    for ln in raw.split("
"):
        if ln:
            for k in ln.split("	")[0].split("|"):
                k=k.strip()
                if k.startswith(("TXT_","Text_")): s.add(k)
    return s
a,b=keys("origin/qa"),keys("origin/dev_festival")
print("df有qa缺:",sorted(b-a)[:40]); print("qa有df缺:",len(a-b))
PY2
```
**判读**：差集里要分三类，别一股脑当丢失——①**对侧新功能**（连配置表主行都没有⇒正常分叉，等同步）；
②**主干正常内容**（qa 独有 278 个属这类）；③**曾经有过又没了＝真回归**（用 `--first-parent` 链找断点坐实）。
本案 qa 缺 9 个里只有 2 个是第 ③ 类（我那两个），6 个罗盘累充 key + 1 个 ERRCODE 是第 ① 类。
修回归＝在 qa 上重新挂回，**形态要和对侧逐字节相同**（省得下次合并又冲突）。参见 [[feedback_fix_regression_on_all_branches]]。

## ⚠️ worktree 里跑 i18n_leak_audit 必带 --tsv（2026-07-03 实证）
`i18n_leak_audit.py --changed` 的 tsv 路径**默认写死 `C:\x3\gdconfig\...`**，在 worktree（如 `C:\x3\wt_i18n_dev`）里 cd 过去跑不带 `--tsv` 会**静默审计主仓** → 报「改动行: 0 / ✅无泄漏」的**假通过**。必须 `--tsv <worktree>\tsv\i18n\Text__Text.tsv`。判据：改了 1 行却报 0 改动行 = 审错了仓。

## 客户端如何读 i18n（来源：CfgProtoTextEx.cs）

配置表（TaskType.xlsx 等）里的 EventTxt/Name/Desc 等 **TXT_** 字段，**配置表里写的中文只是母版**——运行时客户端通过 i18n key 查多语言字典。

i18n key 命名规则（在 `Tools/table_exporter/CfgProtoTextEx.cs` 生成）：
- `TaskType.EventTxt` → `TXT_TaskType_EventTxt_{ID}`
- `TaskType.EventTxt2` → `TXT_TaskType_EventTxt2_{ID}`
- 其他表同模式：`TXT_{TableName}_{FieldName}_{ID}`
- **活动/礼包/规则常用(2026-06-17世界杯竞猜反复踩4轮)**：活动标题/描述=`TXT_ActvOnline_ActvName_{活动ID}`/`TXT_ActvOnline_ActvDesc_{活动ID}`；礼包名/描述=`TXT_Pack_Name_{礼包ID}`/`TXT_Pack_Desc_{礼包ID}`；规则弹窗=`TXT_RuleTips_Tab/Title/Content_{规则ID}`。**界面文本全空的头号嫌疑=没建对应自动key**(配置表ActvOnline col2/col3、Pack col35/col36、RuleTips的Tab/Title/Content列里填的字面值/key 客户端统统不读,只是编辑器备注)→去 `CfgProtoTextEx.cs` 搜该字段getter确认key名→Text表建。想"多包共享一个文案key"做不到(getter拼死per-ID),除非改客户端读shared key那行。

### 失败现象

字典查不到 key 时客户端显示占位：`{key}_is_null`，例如 `task_type:902_event_text_is_null`。**触发原因**：i18n 多语言表（`data/i18n/Text.xlsx`）里没有这个 key 的翻译。

## ⚠️ Text 表实际是 16 语言（2026-06-17 实测，skill 文档写的 10 种已过时）
`Text__Text.tsv`/`Text.xlsx` 列序（0-indexed）：col0=key(同CN多key用`|`合并) / col1=状态(AI/新增/已修改/已校对) / col2=中文修改备份 / **col3~18=16语言** / col19-22空 / col23-26=各语种校对情况。
16 语言列序：`col3 cn, 4 en, 5 sp, 6 fr, 7 id, 8 de, 9 kr, 10 zh(繁), 11 ru, 12 ua, 13 jp, 14 it, 15 pl, 16 po(pt), 17 tr, 18 th`。补一条新文案要把 col3-18 全填齐（对齐其它 AI 行的填法），col19+ 留空。
**术语锚**：「周卡」X3 统一译 **Weekly Pass**(非 Weekly Card)、繁中=**週卡**；要对齐术语就先拉个已校对的同类 key 全语言行抄句式(如 `TXT_Pack_Name_30002 加速周卡`=Speedup Weekly Pass/加速週卡/加速週間パス…)。

## 缺失 key 在共享分支上「精准补 tsv N 行」优于跑全局扫描（2026-06-17 周卡4名实测）
新 key 在 Text 表完全不存在(且 CN 各异无需合并)时，**别在 dev_festival 这种多人分支上跑全局 CompositeI18n**——它会把别人所有 pending 待译文本一并卷进你的提交。改走精准追加：直接往 `Text__Text.tsv` append N 行(col0=key/col1=AI/col2=空/col3-18=16语言)，`git commit` 时本地 pre-commit hook 会 `direction=tsv->xlsx` 把新行同步进 Text.xlsx(实测 21k 行表加 4 行 mismatch=0 一步过，Text 表纯字符串无公式，openpyxl 重存无缓存丢失风险)。前提：key 形如 `TXT_Pack_Name_<id>` 必须与 `CfgProtoTextEx.cs` getter 拼出的名完全一致(见上节)。

## ★「裸文本缺 i18n key」扫描的正确判读法（2026-07-02 批量查 219 条 dev 状态实证）
某 bug-scan 会报 `<表>__<sheet>.tsv | <id> | 裸文本缺 i18n key（<字段>）：<中文>`。**判读铁律**：
- **这条 scan 只是说「配置单元格里写了中文字面值」——本身不是问题**（X3 所有 TXT_ 字段的单元格中文都只是编辑器母版，客户端运行时不读，见下节机制）。真问题是「该行的**自动 key 建没建**」。
- **自动 key = `TXT_{Sheet}_{Field}_{ID}`，Sheet = 文件名 `__` 后半段**（=proto message 名，如 `ActvScore__ActvScoreTask.tsv`→`TXT_ActvScoreTask_TaskDesc_{id}`；`Pack__PackTypeInfo.tsv`→`TXT_PackTypeInfo_Name_{id}`，**不是** `TXT_Pack_...`）。批量判定=对每行拼 key → `grep -F "<key>"` 查 `tsv/i18n/Text__Text.tsv`（-F 兼容 `|` 合并行）。
- **key 不存在 = 漏建 = 游戏该字段显空白/`_is_null`（全语言含中文都空，因单元格cn只是母版）**；key 存在=再看语言列判空缺/泄漏（走 i18n_leak_audit.py）。
- ⚠️**别用 `_{Field}_{ID}` 后缀模糊匹配兜底**：不同表会撞同后缀（如 `ActvLogin.Name 455` 会撞到无关的 `TXT_ChainPack_Name_455`、`Pack.Name 211001` 撞 `TXT_UnitConfigWonder_Name_211001`）→ 假阳性误报"已存在"。**只认 `TXT_{Sheet}_{Field}_{ID}` 精确 key**。
- **先验 prefix 存活**：对每个 `TXT_{Sheet}_{Field}_*` 全表 `grep -c`，若>0 说明命名对、只是这些具体 id 缺；若=0 才怀疑命名/该字段不走自动key。（219 条实测：16 个 prefix 全存活，命名规则确认无误。）
- **补 key 前先挑「重复通用词」复用现成译文**（免费礼包/金币/专属/永久/排名奖励/世界杯冠军抽奖券/航海罗盘/48国队名`wc_country_table.json`）——只有长句描述才真需新翻。整节日体检用 `festival_i18n_completeness.py`（母版门控，见文末）；给定任意 scan 清单查 dev 状态=上述 grep -F 法。
- **主仓脏时纯只读查 dev**：隔离闸门会拦所有主仓 Bash（含只读），走 `git worktree add ../gdconfig-<名> -b <tmp> origin/dev`（闸门放行此命令）抽干净 Text tsv 查，查完 `worktree remove --force`。

## ★两层模型 + 漏建vs漏翻（2026-07-02 兑换商店角标实操提炼，判缺key先套这个）
X3 文本有**两层**，判「缺 key」先分清动的是哪层：
- **第一层=配置母版格**（如 `ActvExchange.tsv` Label 列填「专属」）：决定「这个投放**要不要**这段文本/角标、填什么」。**这是产品/策划判断**（尤其可选装饰角标：不是每个投放都要角标），不是 agent 能替拍的。母版格不下发客户端、不显示（proto 剥离，见下节）。
- **第二层=Text 本地化表**（`Text__Text.tsv` 的 `TXT_{表}_{字段}_{id}` key 行，存全16语言）：真正下发显示的。**一旦第一层说"要"，补 key+译文是机械执行、直接改**（同 cn 常有现成兄弟译文整行可复用，零翻译成本）。
- **漏建 vs 漏翻（表现不同、补法不同）**：
  - **漏建**=Text 表**连 key 行都没有**（`grep -F <key>` hits=0，含 `|` 合并行展开后仍无）→ getter 返回空串 → **全语言含简中都空/隐藏**。中文只在第一层母版格里（不显示）。这不是"填了cn漏外语"。
  - **漏翻**=Text 表**有 key 行、cn 填了、外语列空**（状态"新增"）→ 简中显 cn、**海外显 cn 或空**。
  - 判哪种：`grep -F` 精确查该 key 在不在 Text（合并行也算在）。在=漏翻(补外语列)；不在=漏建(整行建，先过第一层产品判断决定要不要建)。
- **典型误判**：把「第一层母版格填了中文」当成「cn 已就绪、只差翻译」——错。母版格 ≠ Text 表；母版填了但 Text 没建 key = 漏建 = 全语言都不显示。

## ★★「裸文本缺 key」的真实失败模式=空白，不是"海外显中文"（2026-07-02 proto实证，纠正常见误判）
有 bug-scan 会把这类报成「XX列直接写死中文没走翻译key→海外语种原样显示这段中文」。**这个失败模式判断是错的**，证据链：
- **配置文本列在导表时被剥离，根本不进 client config bytes**：proto 生成类（`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/<表>.cs`，如 `CActvExchangeCfg`）里**没有** Label/Name/Desc/ObtainTips/Tag/RankName 等文本字段的原始 string 成员——只有 int/bool/数组等非文本字段。单元格里的中文（"专属"/"金币"）客户端**拿不到**，谈不上"原样显示"。
- **文本的唯一访问器 = `CfgProtoTextEx.cs` 生成的 key-getter**（`TXT_{Sheet}_{Field}_{ID}`）→ `CfgHelper.CheckAndConvertCfgTxtToEmpty(key)`（`CfgHelper.cs:90`）：客户端分支 `IsNullOrEmpty(LocalizationMgr.Get(key)) ? "" : key`。**key 没建 → getter 返回空串**。
- UI 消费点是 `TFWText.text = getter结果`；`TFWText.text` setter（`TFWText.cs:312`）**空串→直接显空、无兜底**，非空才当 key 去查译文。
- **∴ 缺 key = 该位置空白，且影响所有语言（含简中/母语），不是"只坑海外、中文没事"**。（若某字段 UI 压根不读 getter=废字段，则无害，见下）。
- **推论**：判「裸文本缺 key」的真实影响要两步——①`CfgProtoTextEx.cs` 确认该字段是 TXT key-getter 字段（几乎都是）→ 缺 key 会空白而非漏中文；②扫客户端 UI 有没有真读这个 getter（`CRankCfg.I(id).RankName` 之类）+ 有无 RankType/条件门槛 → 读了才真空白，没读=假警报。别停在"配置层缺 key"就下"海外显中文"结论。
- 实证字段（均确认 key-getter、无原始 string 字段）：ActvExchange.Label / ActvLogin.Name / ActvScoreTask.TaskDesc / Item.{Name,Desc,ObtainTips,Subtitle} / ItemObtain.{ObtainName,ObtainDesc} / Pack.{Name,Desc,Tag} / PackTypeInfo.Name / RankCfg.{RankName,RankRewardTitle,RankRewardTab}。

### ★缺 key 的三档真实影响（2026-07-02 四路 UI 消费扫描实证，"隐藏≠无害"）
「缺 key」的表现分三档，**别一律当空白、也别把"隐藏"当无害**（隐藏=策划写在单元格、想显示的角标/描述对**全语言含简中**都没显示=设计意图静默丢失）：
- **① 真空白（渲染破损·必修）**：UI 直接 `TFWText.text=getter` 无保护 → 空标题/空框。
  - `Item.Name`（ItemUnitView 详情/tooltip，无兜底）、`ItemObtain.ObtainName`/`ObtainDesc`（获取途径面板条目，ObtainDesc 功能未解锁分支会被 FunctionUnlock.Prompt 覆盖）、`ActvScoreTask.TaskDesc`（积分任务列表标题，无兜底且不走 UIHelper.GetTaskDesc 的 TaskType 回退）、`RankCfg.RankName/RankRewardTitle/RankRewardTab`（UIRank/UIRankList/UIRankReward/UIActvKvkRank；RewardTitle 仅榜有奖励按钮时显、RewardTab 仅多榜合一时显；国王之路榜用通用key不读RankName）、`PackTypeInfo.Name`（商城页签/弹窗标题，无兜底）、`Pack.Desc`（无别的源，fallback 只是空串）、`Pack.Name`（多数无兜底空白；**例外**：阶梯/机甲阶梯礼包首档 Name 空时回退 `CChainPack.Name`=`TXT_ChainPack_Name_{ID}`，故阶梯类 Pack.Name 缺 key 未必空白，需按 id 核 ChainPack key 建没建）。
- **② 内容静默丢失（不崩但该显示的没了·取舍）**：UI 有 `if(!IsNullOrEmpty) SetActive(true) else SetActive(false)` → 空则**隐藏该元素**（不是空框）。缺 key = 角标/副标题/描述对所有人都不显示。
  - `ActvExchange.Label`（兑换项角标 GoodsTips 隐藏）、`Pack.Tag`（礼包价值角标"限定/120倍"隐藏；仅组合/三选一/多档累充/成就礼包 widget 才有此角标；周特惠"%折扣"角标走 `CPackWeek.Tag` 数值 int、不吃 TXT_Pack_Tag）、`Item.Subtitle`（隐藏）、`Item.Desc`（描述整行 SetActive(false)）、`Item.ObtainTips`（**不是**获取面板的源；面板读 ItemObtain 表；ObtainTips 只在"无可用途径"时弹 toast，空则 fallback 到通用 `Text_Item_Not_Enough_Quantity`+道具名）。
  - ⚠️**营销角标（Pack.Tag/ActvExchange.Label）虽属②但商业上该修**——价值钩子不显示=变现损失；低价值文本（48国表情 Desc、宝箱 ObtainTips）可放最后。
- **③ 真零影响（误报·可忽略）**：客户端根本不读该 getter。
  - `ActvLogin.Name`（登录奖励格显示的是奖励道具自身 `CItem.Name`，全客户端零消费；这是死字段）。
- **★scan 盲点：某字段可能整个没进扫描（2026-07-02 ChainPack.Name 实证）**：bug-scan 未必覆盖所有文本字段。修某字段缺口时**连带查同功能的关联文本字段**——如阶梯礼包一套有 `Pack.Name`(各档名)+`ChainPack.Name`(链头/组标题)+`PackTypeInfo.Name`(商城页签)，原 219 扫描只含 Pack.Name/PackTypeInfo.Name，**整个 ChainPack.Name 字段没进扫描**→修完 Pack.Name 211001-011 才发现其链头 `TXT_ChainPack_Name_678` 也缺、组标题空白。收尾对某功能做 i18n 完整性=列全该功能的所有文本字段逐个查覆盖（用 `festival_i18n_completeness.py` 的母版门控思路），别只信 scan 给的字段。
- **排查 SOP**：拿到「裸文本缺 key」清单 → 每字段先按上表定档（新字段查 `CfgProtoTextEx.cs` 确认是 key-getter + grep 客户端消费点看有无 `IsNullOrEmpty` 保护/替代源）→ 只①必修、②按价值取舍、③划掉。**别停在配置层就报"海外显中文"或"全是空白漏建"**。
- **★②档"补不补"别拿"有多少行有值"当理由；覆盖率也只是参考，装饰性角标最终是策划取舍（2026-07-02 两轮纠正）**：
  - 错误指标：「该字段全表有 N 行有值」（有值行多≠这几条该补）。
  - 参考指标：**同字段所有"有母版值"的 id 里 `TXT_{表}_{字段}_{id}` 已建 key 的占比**（查法=配置 tsv 取该字段非空 id 集 ∩ Text 该 prefix 已建 id 集，Text 按 `|` 合并行展开）。如 ActvExchange.Label 实测 167 个有值 id 中 156 个=93% 已建。
  - ⚠️**但覆盖率高 ≠ 这几条必补**：像兑换商店角标(Label)、礼包角标(Tag)、道具副标题这类**逐投放可选的装饰元素**——"填本地化才出角标、不是每个投放都要角标"。这几条 cell 填了值只代表"当初有人想给角标"(intent)，key 没建=没生效(render)；**要不要这个角标本身是策划取舍**，不是本地化完整性 bug。正确姿势=**别当"必补"自动建，把"这些投放要不要显示角标"抛给 owner/策划定**（要→补 key，同 cn 大量现成译文可复用；不要→保持现状/清 cell 都行）。真正"必补"的是①档渲染破损(空标题/空框)和②档里**功能性文本**(如 ObtainTips 无途径提示、Subtitle 时效信息)，不是可选装饰角标。
  - **★判"漏建疏忽 vs 有意省略"的最强信号=同容器内一致性（2026-07-02 兑换所实证）**：看同一容器（兑换所/礼包组/同 ContentID）内**同类角标**的建 key 是否一致。若同所里别的角标项 key 已建、正常显示，唯独这几个精品项没建（如兑换所里 50%/83% 折扣标都显示、"专属"外观精品标却掉了；甚至同值"50%"一个所显示一个所不显示）→**同容器一半显示一半不显示=漏建疏忽，该补**（不是策划有意不给）。反之全容器都没角标=可能有意省略。评估时先解析这几条属哪个活动/容器、标在什么上（外观精品 vs 大宗材料），再看容器内一致性。兑换所实证：荣耀兑换所(1339)/深海宝藏集市(1340)/深海珍宝集市(1341) 三个 ActvType=13 兑换活动，"专属"专标头像框/纪念卡/英雄皮肤等外观精品，规律一致=刻意设计，缺的是漏建。
- **★ObtainTips 类"兜底字段"要查替代源覆盖再定（2026-07-02 实测）**：`Item.ObtainTips` 只在道具"无可用获取途径"时弹 toast；道具详情"获取途径"面板真源是 **ItemObtain 表**（由 `Item__Item.tsv` 的 ItemObtain 引用列=col8 的 int[] 挂载）。判 ObtainTips 缺 key 要不要补=查该道具 col8 有没有 ItemObtain 引用：**有引用→面板走 ItemObtain 显真实途径、ObtainTips 死路径不触发=跳过**（世界杯头像框80300-80347/表情15700-15747 实测 100 条都有引用可跳）；**col8 空→ObtainTips 是实际 toast、缺则退化通用"数量不足"=补**（如珍珠贝1150、大富翁道具1202/1204）。

## 完整工作流（必走 8 步）

> ⚠️ **导入只认 tsv**（2026-05-29 迁移，见 [[reference_x3_tsv_export_migration]]）。i18n 扫描工具链是**唯一**仍读/写 xlsx 的场景，但导表读的是 `tsv/i18n/Text__Text.tsv`——所以改完 Text.xlsx **必须重生成那一个 tsv 并提交**，否则翻译不生效（X3NEW-734 踩过：翻译进了 xlsx 没进 tsv，俄服仍显中文）。也可跳过 xlsx 直接改 tsv 语言列。

| 步 | 动作 | 工具 |
|----|------|------|
| 1 | 改配置表 TXT_ 字段写中文母版 | tsv_edit.py（或 xlsx，仅扫描需要时）|
| 2 | 跑 CompositeI18n 扫描（monkey patch updateFile） | `Tools/gen_i18n/gen_i18n_imp.py` |
| 3 | 检查 Text.xlsx 状态：新文本=`新增`，CN 变了=`已修改` | openpyxl |
| 4 | AI 翻译 10 语言（参考同表同类 key 的历史翻译做术语对齐） | — |
| 5 | 写回 Text.xlsx 对应行，status 改 `AI` | openpyxl |
| 6 | 写 Google Sheet 当前季度 sheet（当前 `2025Q4`） | gws CLI / Python+node |
| 7 | **重生成 tsv**：`python scripts/xlsx_to_tsv.py --files data/i18n/Text.xlsx` | xlsx_to_tsv.py |
| 8 | git commit `data/i18n/Text.xlsx` + **`tsv/i18n/Text__Text.tsv`** 一起 push → 导表 | git |

skill 入口：`Skill: x3-translation-automatic`

## 关键坑 / 实战补充

### 1. CompositeI18n monkey patch
扫描脚本内部调 `updateFile()` 想 svn update，git 仓库下会失败。**调用前必须 patch**：
```python
import gen_i18n_imp
gen_i18n_imp.updateFile = lambda path: ('', '')
```

### 2. gws.js 入口路径
skill 文档写的 `run.js` 不存在，**实际是 `run-gws.js`**：
```python
GWS_JS = r'C:\Users\linkang\AppData\Roaming\npm\node_modules\@googleworkspace\cli\run-gws.js'
```

### 3. Key 合并机制
扫描器会把 CN 内容相同的多个 key 合并到 Text.xlsx 同一行，存为 `TXT_A|TXT_B|TXT_C` 形式。查找定向 key 时用 `marker in key_str` 而非 `==`。例：902 的 EventTxt 与 EventTxt2 CN 一样 → 合并为 `TXT_TaskType_EventTxt2_902|TXT_TaskType_EventTxt_902`。

### 4. 复用 vs 差异化文案
- 默认：通用类 TaskType（如 902 通用累充任务）EventTxt **可复用同类 ID 的文案**（直接抄 900）→ 扫描器合并到同 key 行，无需新增翻译。
- 差异化：单一活动想显示自己文案 → 在 `ActvTask.CustomTaskText` 填，不要去改 TaskType.EventTxt。

### 5. Text.xlsx 性能
~2 万行 ~7 MB。完整 load_workbook 7 秒、save 7 秒。批量写入时一次 load 一次 save，不要反复读写。

### 6. 翻译术语对齐
翻译前在 Text.xlsx 搜同道具/同任务结构的旧翻译做基线，**不要直接机器翻**。
- "充值积分" → `purchase points / 충전 포인트 / очков покупок`（来源：900）
- "礼包" → `pack / paquete / lot / paket / Paket / 패키지 / пакет`（来源：901）
- "活动" → `event`（多语言项目标准）

### 7. `_backup_*.xlsx` 污染扫描器（重坑）

`gen_i18n_imp.py` line 73-78 只跳 `~$` 临时文件，**不跳 `_backup_` 前缀**。如果 `data/` 目录有 `_backup_Text_*.xlsx`（Text 主表的本地备份）或类似 i18n 主表副本，扫描器会把它当成普通配置表扫，i18n 主表的合并 key (`TXT_A|...|TXT_Z`) 被读成 row 4 annotation，造成同 key 不同中文冲突 → 在 `addKeyAndChinese` 第 185 行 raise。

**症状**：扫描报错形如
```
key = TXT_Text_TXT_IntelligenceTask_TXTTitle_xxx|...|TXT_TaskType_EventTxt_NNN
chinese = TXT_TaskType_EventTxt2_XXX|TXT_TaskType_EventTxt_XXX
Key2ChineseDict[key] = <乱码>
```
key 长得越离谱（含 `|` 拼接 + `TXT_Text_` 双 TXT 前缀），越说明是 i18n 主表自指污染。

**临时解法**：把 `data/_backup_*.xlsx` 全部送回收站或移到 `data/_backups/` 子目录（扫描器用 `os.listdir` 不递归）。`_backup_Text_*` 是核心污染源；其他 `_backup_ActvScore_*` / `_backup_Rank_*` 等是真正配置表的备份，扫描不会爆——但留着也容易混淆，统一移走更干净。

**长期解法**：PR 改 `Tools/gen_i18n/gen_i18n_imp.py` line ~76：
```python
if file.startswith('_backup'):
    continue
```

## Text.xlsx 表结构 & 状态列（2026-05-29 实测）

`data/i18n/Text.xlsx` 唯一 sheet 名就叫 `Text`（导表生成 `tsv/i18n/Text__Text.tsv`）。列布局（openpyxl 1-based）：

| col | 含义 | col | 含义 |
|-----|------|-----|------|
| 1 | key（`TXT_{Table}_{Field}_{ID}`，可能 `\|` 拼接合并） | 9 | de |
| 2 | **状态列** | 10 | kr |
| 3 | optional（多为空） | 11 | zh（繁体） |
| 4 | cn（简体母版） | 12 | ru |
| 5 | en | 13 | ua |
| 6 | sp | 14 | jp |
| 7 | fr | 15-18 | 校对子标记（已校对行填 `已校对`） |
| 8 | id | | |

**10 个翻译语言** = en/sp/fr/id/de/kr/zh/ru/ua/jp（col 5-14），cn 是母版不算翻译。
> ⚠️**更新(2026-06-15)**：tsv 真源 `tsv/i18n/Text__Text.tsv` 实测**15 个语言列**=en/sp/fr/id/de/kr/zh/ru/ua/jp/**it/pl/po/tr/th**(col5-19,意/波兰/葡/土/泰)，列序: col1=key/col2=状态/col3=opt/col4=cn/col5-19=15语。补新行要填全15语,只填10语会缺意波葡土泰。(xlsx 列布局可能与tsv不同,以tsv为准)

### 状态列语义（col 2）
- `新增` = 扫描器收录了 key、只写了 cn 母版，**翻译还没补** → 游戏内显示中文母版。
- `AI` = AI 翻译已填（写回时用这个）。
- `已校对` = 人工校对过。

### 「换皮 clone 漏建 key」故障模式（2026-06-23 深海节实证·与漏翻不同）
**漏翻**=key 建了（扫描器收录）但语言列空→显 cn 母版（中文）；**漏建 key**=换皮 clone 新建活动/礼包/道具的**新 id，i18n key 根本没建**→客户端查不到→标题/名称显**空白**（或 `{key}_is_null`）。换皮最易漏：客户端不读配置表的 cn（只是母版），读 `TXT_{Table}_{Field}_{新id}`；搬配置时只复制配置行没建 i18n key；**导表不校验 key 存在**（导表绿但标题掉）。**复用活动也要建**（新 id≠模板 id，key 不继承）。深海一次扫出缺 22 条（6 活动标题+描述/4 礼包名+描述/2 道具名）。**换皮收尾必做 i18n 审计**：列全换皮 id → 扫 `TXT_{Table}_{Field}_{新id}` 是否在 Text 表 → 缺的按新 id 建（复用同 cn 现成译文）。详见 [[x3]] 深海换皮清单「四之补」。

### 「新增任务漏翻」故障模式（高频）
新增 TaskType/ActvScoreTask 等带 TXT_ 字段的任务后，只 commit 了配置表（如 ActvScore.xlsx），**没补 Text.xlsx 翻译** → CompositeI18n 扫描把 key 加进 Text.xlsx 标 `新增`，但 10 语言全空 → 客户端查不到、回退显 cn 母版。
- **症状**：活动面板里个别行是中文、其余正常翻译。
- **定位**：Text.xlsx 按 `状态==新增` 或「col 5-14 全空」过滤即漏翻行。
- **修复**：找**同结构已翻译兄弟 key**抄术语（见下表），填 col 5-14、状态改 `AI`，commit Text.xlsx → push → jolt 导表。改已存在行的空单元格，openpyxl 直接 load/save 安全（Text.xlsx 非公式 Table，~7s load/~7s save）。

### 信物/稀有度术语对齐表（最佳酒馆等通用）
| 中文 | en | ru | sp | fr | de | kr | jp |
|------|----|----|----|----|----|----|----|
| 信物(token) | token | жетон | ficha | jeton | Token | 증표 | 証 |
| 稀有 | rare | редкий | rara | rare | selten | 희귀 | レア |
| 史诗 | epic | эпический | épica | épique | episch | 영웅급 | エピック |
| 传奇 | legendary | легендарный | legendaria | légendaire | legendär | 전설급 | レジェンダリー |
| 兑换(动作) | exchange | для обмена | canjear | échanger | eintauschen | 교환 | 交換 |

## 实战案例

| 任务 | Commit |
|------|--------|
| 902 EventTxt 从"累计获得活动充值积分{0}"改"通过节日礼包获取充值积分{0}" + 10 语言 | `3b6d072` |
| RuleTips 拆分 15013/15014 + ActvOnline 100594/595 引用切换 + 10 语言（含 backup 污染绕过：手动 append） | `88ca9da` |
| 删除 `_backup_Text_X3NEW-738_and_735.xlsx`（送回收站）让扫描恢复正常 | 本地操作，未 commit |
| X3NEW-734 收尾：734 新增 ActvScoreTask 208/209/213(稀有/史诗/传奇信物兑换)只有 cn、10 语言全空，俄服显中文。对齐升星兄弟 201/202/203 补全 | `5e738e7`(master_fix_fes_pack) |

## 相关

## ⚠️ 换皮 clone i18n 的"多语言残留"坑(2026-06-17 世界杯连锁礼包名实证)
clone 节日活动时若用"字符串替换"换 i18n(如 尼罗→世界杯),**只在 cn/en 上替有效是不够的**：Text 每个 key 的**16语言列各有该节日名的本地化译法**(如"尼罗之辉"=sp"Resplandor del Nilo"/fr"Radiance du Nil"/jp"ナイルの輝き"/**繁中"尼羅之輝"(繁体字!)**…),你的 swap 只匹配了简体"尼罗之辉"和英文"Nile"→**其余14语言(含繁中,因简繁字不同)全残留原节日名**。游戏按玩家语言读→非简中/英玩家看到旧节日名。
- **症状**:配置/cn 都对,但用户(或某语言客户端)说"还叫旧节日名"。排查=`csv` 读该 key 全语言列,扫各语言的节日译法残留(英Nile/西Nilo/繁尼羅/日ナイル等)。
- **修法**:别靠 swap,**逐语言重新翻译**(每语言用该节日的正确本地化译法)。范式脚本 build_wc_i18n_translate.py(唯一文本→15语言表)。clone 时最稳=直接给目标节日的16语言译法,不做源节日文本的字符串替换。

## ⚠️ x3-translation-automatic skill 假设已过时(2026-06-17 实证,翻译少量已知key时绕开它)
该 skill(gongliang)按**旧环境**写,三处对不上当前,改少量已知 key 时**别套它的 xlsx 流程,直接翻 tsv**：
- **路径**:skill 默认 `E:\x3gdconfig`,实际 = `C:\x3\gdconfig`。
- **语言数**:skill 只管 **10 语言**(到 col13 UA),当前 Text 表实际 **16 语言**(cn + en/sp/fr/id/de/kr/zh/ru/ua/jp/it/pl/po/tr/th)。
- **真源**:skill 走 `data/i18n/Text.xlsx`(CompositeI18n 扫描),当前**导入只认 tsv**。
- **Text tsv 列布局(0-indexed,权威)**:`0=key 1=校对结果(状态AI) 2=中文修改备份 3=cn 4=en 5=sp 6=fr 7=id 8=de 9=kr 10=zh(繁) 11=ru 12=ua 13=jp 14=it 15=pl 16=po 17=tr 18=th`。
- **少量已知 key 翻译法(推荐)**:不跑扫描,python 直接改 `tsv/i18n/Text__Text.tsv` 这些 key 的 col5-18(en已有则校),状态保持 AI,提交走钩子同步 Text.xlsx(见 [[reference_x3_tsv_export_migration]])。范式脚本 `C:\Users\linkang\build_wc_i18n_translate.py`(唯一文本→15语言表+key→cn映射,保留【】/{0}标签,繁中=简繁转换)。skill 的"AI自译+比对历史保术语"原则仍照用。
- skill 适合**全表扫描批量**新增 key;手上就几个已知 key 直接翻 tsv 更快更稳。

## ⚙️ 节日大批量 i18n 补译工具链(2026-06-17 世界杯 183→0缺口实证, 可复用)
节日活动(尤其含**N国队伍**的世界杯/奥运类)i18n 动辄 100~400 条缺口,纯手翻不现实。固化工具在 `C:\Users\linkang\`(数据确定性,备份被 git-clean 也能重生):
- `apply_wc_i18n.py` — 主应用脚本,4级填充(优先级递进):①Title合并行**拆分**(某key混在多key合并行、需独立不同译时,从合并key摘出+新增独立行)②单条 IND 按完整key填 ③**模板族**(头像框/表情/Cfg名等同句式)按 cn **正则解析国家名→查表填** ④**CN-MAP**(同cn重复行,如竞猜分场次73个活动都是"胜负预言·32强"等9个去重cn→按cn值复用译文)。
- `wc_country_table.json` — **48国×16语种**标准译名表(世界杯队名),复用核心资产。坑:①刚果民主共和国(DR Congo)≠刚果(Congo)②简称别名(沙特↔沙特阿拉伯)③**表情和头像框国家顺序可能不一致→必须从每行cn解析国家,不能按ID索引位置硬套**。
- `wc_individual_translated.json`/`wc_supplement.json` — 单条/新增唯一文本(规则正文等)16语译文。
- **★fill-missing 模式(should_fill)**:只在 **空 / 中文泄漏(列值==cn) / 旧节日残留(天马等)** 时填,**保留并发 agent 已翻好的真译文不覆盖**——多 agent 并行改同一 Text 表时安全。
- **★i18n 审计必查三类**(`audit_wc_i18n.py`):缺语种(空) + **中文泄漏**(en/其他列含汉字=没翻,**en列=中文是最易漏判的"伪完整"**) + **英文泄漏**(2026-06-24世界杯抽奖券1146实证:cn之外14语列**全等于en英文原文**=只翻了中英、其余照抄英文,空缺/中文泄漏审计都查不出,看着"15语已填"其实伪完整)。**坑**:①jp(日语汉字)/zh(繁中)是中文检测假阳性必须排除;②英文泄漏审计必须排"符号/数字/短码"假阳性(`21倍=21x`/`VIP{0}`/`-40%`/罗马数字/语言选择器Français…本就各语言相同)→只认**成句en**(含≥6字母且有空格或长>12)且≥多数列==en。圈定 = 新增ID段 ∪ 主题词 ∪ **key前缀(如 `_WC_`)**(cn像"胜负预言·32强"无主题词、key又不在ID段,只靠主题词会漏)。修英文泄漏=从**同义已正确翻译的兄弟行**(如券名去`ActvDesc`里摘【…】现成逐语言译名)抄术语。
- 用法:`python apply_wc_i18n.py <目标tsv>`(默认作用备份副本验证→0缺口后再传live)。

## ⛔ 提交前泄漏审计脚本(2026-06-24 固化, 替代肉眼检查)
**起因**:世界杯抽奖券1146(名+描述14语全照抄英文)、深海节16行(13语照抄英文+zh未转繁)都是"伪完整"——单元格非空、看着15语已填,实际只中英。空缺审计和肉眼都漏判,所以做成**确定性脚本**:
- 脚本:`C:\Users\linkang\.claude\skills\x3-translation-automatic\scripts\i18n_leak_audit.py`,退出码0/1(供hook/CI)。
- 三类 block:`EN_LEAK`(cn之外列==en英文原文) / `CJK_LEAK`(非中日列含汉字,已排zh繁/jp假阳性) / `EMPTY`(空缺);`ZH_RAW`(warn)=zh==cn简体疑未转繁。
- 自动排假阳性:符号/数字/标签/百分比/`union_language_`语言选择器/`ServerName_`等"各语言本就相同"的;EN_LEAK只判"成句en"(≥6字母+有空格或长>12)。
- 用法:`--changed`(只审 git diff HEAD 改动行,**按行号位置对比**绕开空key/重复key塌缩坑,行数变了退回全表) / `--grep <词>` / `--prefix <key前缀>`。提交前必跑(SKILL第5.9步)。
- **未接 git pre-commit**:gdconfig 钩子走 `core.hooksPath=git-hooks`(仓库内共享、全队生效),擅改属动在途共享仓→改走我自己的 quality-gate(Stop hook `pending_verify_gate.py`→task-checker type=i18n→`i18n-checklist.md` 已写"泄漏审计走此脚本")兜底 + skill 自觉跑。

## ★换皮残留语义检查 = leak_audit 的 `--reskin-residue` 模式(2026-06-29 世界杯规则本地化复查固化)
**洞**:换皮 clone 复用源活动的带文本ID(RuleTips/Title/Content/Pack名)时,i18n 译文**完整但节日主题错**——EN_LEAK/CJK_LEAK/EMPTY 三类完整性审计**全部漏判**(单元格非空、非泄漏、各语言都译了,只是写的是源节日名)。实证:世界杯**累充 15013** 全16语言译好却写"尼罗之辉/Nile Radiance/니로의 빛";**开箱 16031** 乌克兰语整段还是元旦"Скриня Фортуни Астри/旧年终结"。
- **新模式**(已加进 `i18n_leak_audit.py`):`--reskin-residue --src-festival <nile/newyear/spring/valentine/deepsea/summer> --grep/--prefix <新ID范围>`。内置 `FESTIVAL_RESIDUE` 多语言源节日词表,扫范围内每个 key 的全16语言 cell 是否含源节日名→命中=RESIDUE(block,exit1)。或 `--source-terms "词1,词2,..."` 自定义。
- **换皮收尾SOP**:①列全部复用的带文本ID(RuleTips ID=ActvOnline col13;Pack名=新Pack ID段)→②按范围 `--grep/--prefix` 跑 residue→③命中的逐语言重写为目标节日(从干净兄弟key抄各语言标准译法)。已挂进 `i18n-checklist.md`(换皮任务才查·block) + SKILL 第5.9b步。
- **★规律**:换皮活动若复用源活动RuleTips/Reward等带文本ID,**正文每条逐语言核语义**(光换道具名不够,获取途径/玩法描述/节日名会留源活动);**多语言别只信中英**(本例累充全语言错、开箱独漏乌克兰语)。同根因坑见 [[project-x3-worldcup-activity]] 开箱16031段。

## 世界杯规则本地化复查结论(2026-06-29·commit 26125af→rebase 509c045·导表#1361 SUCCESS)
逐活动查 RuleTips(客户端读 `TXT_RuleTips_Title/Content/Tab_{规则ID}`):开箱101516→16031 / 累充100597→15013 / 签到101403=无规则 / 兑换101339=无规则 / BP102243→1017 / 竞猜73个→全用1190。**3处已修**:①累充15013 Content 全16语言尼罗→世界杯 ②竞猜1190 Tab 全语言中文"规则"泄漏→各语言Rules ③开箱16031 乌克兰语整段元旦残留→世界杯。**RuleTips ID 在 ActvOnline col13(0-idx)**;RuleTips表单元格只是母版备注不进客户端。

## ★节日全量 i18n 体检工具 = `festival_i18n_completeness.py`(2026-07-01 深海节固化·补 leak_audit 查不到的洞)
`i18n_leak_audit.py` 只审「Text 里已有的行」(空缺/英文泄漏/中文泄漏/换皮残留),**查不到「config 引用了 key 但 Text 根本没这行→游戏空白」的漏建**。新脚本 `~/.claude/skills/x3-translation-automatic/scripts/festival_i18n_completeness.py` 补这个:
- **母版门控**:收集深海 AO(组140/141)名/描述 + RuleTips + Pack(深海ID段)名/描述 + Item + ActvGroup 的全部 TXT key → 逐个查 Text tsv → **只在「配置母版非空」时才报漏建**(母版空=本就无该字段=正常,不误报)。② 对存在的 key 跑简版泄漏检查(空缺/英泄/中泄)。
- **复用**:改脚本里 `DEEP`(Pack ID段) + `AO 组号` 即可换节日。跑法 `python festival_i18n_completeness.py`(默认指主仓,改 ROOT)。
- **深海实战**:一轮扫出真缺口=大富翁/装饰 desc、藏宝图/宝珠 desc、深海节名(组140)、周卡 desc、队友规则16040-42 只cn。排除 207201-211(ChainPack677「成就礼包版」·staged未挂AO)。

## ★★并发孤儿坑:基于旧 worktree 视图重复造修复(2026-07-01 深海累充/转盘残留亲踩)
**现象**:我在 worktree 里审计出「累充100598 rt=15013 写世界杯 / 转盘101025 rt=16032 写尼罗」残留,回主仓 clone 独立规则 15018/15019 + repoint。但**主仓 dev_festival 上队友早已把同一残留修好了(建 16040累充/16041转盘,已 repoint)**→我的 replace('15013'/'16032') 在主仓是**空操作**(主仓 AO 早不指 15013/16032)→我白造了 15018/15019 = **孤儿(没 AO 指向)**。
- **根因**:worktree 是 dev_festival 某旧时点的快照,**shared 分支上别的 agent 的修复不会自动进你 worktree**。你按 worktree 的「残留态」去修,实际主仓已不是那个态。
- **铁律**:**在 shared 分支(dev_festival)上做「修复类」改动前,先在主仓最新态复核问题还在不在**——`git fetch` + 直接查目标字段现值(如 AO col13 现在指哪个 RuleTips),别信 worktree/旧审计的「问题快照」。残留/漏建这类,队友可能已修。
- **收尾**:发现孤儿→删干净(RuleTips 母版行 + Text 的 Content/Title 行 + 撤合并行挂),别留(会有两套深海累充规则让后人懵)。队友的 repoint 没被我破坏(空操作没改 AO)是走运,不是设计。
- **正确姿势**:这种「shared 分支 + 可能并发」的修复,能直接在主仓最新态干就别在旧 worktree 干;真用了 worktree 要先 `git pull --rebase` 拉平再审。

## ★i18n 结构损坏坑:多语言写成"无键转置行"(2026-07-01 深海RuleTips16040实证)
症状:Text__Text.tsv 里某 `TXT_RuleTips_Content_XXXX` 行**非中文列只剩标题、缺正文**,紧随其后夹着 **16 行没有 key 的坏行**(col0 直接是各语言正文、col1 是错位一格的标题),再接 `TXT_RuleTips_Title_XXXX`。=本该是 Content 行的 16 个语言列,被写成了 16 行、**行列转置**。Excel/WPS 打开就是"一坨"错位。
- **检测**:扫 col0 不以 `TXT_`/`Text_` 开头的行(=无键坏行);或对着本地化清单 HTML 跑「present+16语完整」核对(csv 解析要处理 `|` 合并key + 多行单元格)。
- **修复**:16 坏行的 col0 **按语种顺序正好=列序**(cn,en,sp,fr,id,de,kr,zh,ru,ua,jp,it,pl,po,tr,th)→依次回填进 Content 行 col3..18 + 删掉 16 坏行。用 csv QUOTE_MINIMAL 重写、diff 只该动 ~17 行(上千=重排全表了要回退)。
- **完整性核对法**:拿本地化清单 HTML 抽全部 TXT_/Text_ key,比对 tsv 查①缺失②某语言列空。范例:深海清单 130 key→119全/11缺(补)/1损坏(修)。

## ★Text 重复 key 的空行后覆盖事故（2026-08-19·merge `a5930d3da` 实证）
- `Tools/table_exporter/gen_i18n.py` 按 TSV 行序写 `dictInfo[key] = val`，所以**同 key 后行必覆盖前行**；后行 16 语全空时，cn/en fallback 也为空，最终客户端显示空白。
- `a5930d3da` 的两个 parent 各自 `shadowed_by_blank=0`，merge 结果变成 **123 keys / 15 个空行组**；后续 `ce4f35517f` 只是从 remote parent 原样带入，`a2c0d24df` 未新增但只修掉 2 key，现 `origin/dev` 仍有 **121 keys / 14 组**。
- **审计铁律**：不能只查 `text_new_dups=0` 或 key 是否丢失；合并后必须全表按单 key 展开，检查「同 key 多行且最后一次出现为空、此前非空」并 block。`pre_push_check` / `ExportTable.py exit 0` 都不会抓到这类语义覆盖。
- `88139863` 只删除“传说/Legendary”这一组 13-key 空副本，且截至 2026-08-19 只在 `origin/dev_X3NEW-2970_wheel2`，尚未进 `origin/dev`；其余 108 key 仍需按 14 组整体清理，不能把单点修复当全表收口。

- 触发 skill：`x3-translation-automatic`
- 配套 push 自动跑 jolt 导表：[[workflow_x3_auto_jolt_export]]
- 配置改动走 tsv 不碰 xlsx：[[reference_x3_tsv_export_migration]]
- TaskType ParamCount 不在 Excel：[[reference_x3_recharge_isolation]]

---

## ★ 换皮 i18n 审计的扫描面 = 「本次涉及的所有 ID」，不是「本次新建的 key」（2026-08-26）

做过一轮"全量本地化审计"仍漏了两条，两条各代表一类**不在"新建 key"扫描面内**的漏网：
| 类型 | 例 | 为什么漏 |
|---|---|---|
| key **已存在但内容是源节日的** | `TXT_Pack_Name_211142` 十六语全是「马戏庆典之约」 | 克隆 Pack 时只改了 **tsv 的中文源列**，i18n 那整行照搬没动。**运行时读 i18n bytes，不读 tsv 中文列** ⇒ 界面上就是马戏 |
| key **压根没建** | `TXT_ActvVisitPack_DailyRewardDesc_5608`（5607 有） | 不在"新建清单"里，扫描器不看它 |

⇒ 审计入口改成：**把本期涉及的所有 ID（活动/礼包/子表/道具）列出来，逐个反查它该有的 key 是否存在且内容已换**。

## 🪤 屈折语的「字面替换」必失败 ⇒ 用**结构定位**
想把 5607 的句子里"马戏邀请函"换成"周年邀请函"，按**道具名字面替换**，8 个语言当场断言失败：
句子用的是**变体说法**而非道具名原形——
西 `Invitación al Circo` vs 道具名 `Invitación del Circo`／俄 `Приглашение в цирк` vs `Цирковое приглашение`／
波 `Zaproszenie do cyrku` vs `Cyrkowe Zaproszenie`／法 `Invitation au Cirque` vs `du Cirque`。

⇒ 改**结构定位**：该句固定两个 `<color=#5C9729>` 标签（**第一个=道具名、第二个=装扮名**），
`re.sub(..., count=1)` 只换第一个。16/16 一次过，第二个标签零误伤。
语法安全性要**逐语核一遍**（目标名为主格，坑位吃主格/宾格同形、冠词性数对得上）再动手。

零新翻译的两条取数路径（优先用，别让模型现翻）：
- 同义句已存在 ⇒ 直接搬那条 key 的十六语（例：`TXT_Pack_Name_211142` ← `TXT_ActvOnline_ActvName_105607`）
- 只换句中一个名词 ⇒ 从 `TXT_Item_Name_<新道具>` 取该语言值，按结构定位塞进去


## ☠ 改 i18n 前必查两件事（2026-08-26 周年 W1 收口实证）

### 1. 目标行是不是 `|` 打包多 key 行 —— 是就禁止整行改
`Text__Text.tsv` 首列有 4000+ 行是「多个 key 用 `|` 打包共享同一份 16 语」。
整行改 = 连带改掉同行其它 key。实例：`TXT_ItemObtain_ObtainName_100129`（拼图入口名，深海遗留）
与 `TXT_ActvOnline_ActvName_1018091` + **`TXT_MemorialCard_Name_41`** 同行，
想把入口名去深海化就会把纪念卡 41 的名字一起改错 ⇒ 只能先把 key 从打包行拆出来单独建行。
⇒ 写入脚本里一律加断言 `assert '|' not in row[0]`。

### 2. 先按「中文源精确匹配」找既有译文，能抄就别翻
动手翻译前扫一遍全表，按 cn 列精确相等找**16 语齐全**的既有行，命中就整行抄。
周年 W1 补 38 个 key，26 条这么解决 —— 术语零漂移、零翻译风险、零成本。
（钥匙名抄 `TXT_Item_Name_1226`／榜名抄马戏 `2003`/`2006`／"专属"抄 `TXT_ActvExchange_Label_210036`／
链式礼包名抄 `TXT_ChainPack_Name_750`「活动豪礼」／存钱罐抄常驻版 `TXT_Pack_Name_280007`。）
剩下真要新译的，也优先**基于克隆源译文做删/换限定词**，别整句重写。

### 3. 审计入口用 `KB\方法论\tools\x3_activity_audit.py`，别自己 grep
只扫 ActvOnline 主表会漏掉 Pack / ChainPack / ActvLogin / RankCfg / RuleTips / ActvExchange 这些二三层子表 ——
周年做过两轮"全量体检"仍漏 38 条，就是这么漏的。工具按外键递归到底，并自带误报剔除。

## 🔧 工具：`x3_i18n_key_audit.py`——「填了中文母版但没建 key」全表体检（2026-08-26 固化）

`python KB\方法论\tools\x3_i18n_key_audit.py [--tables Item PlayerTitle ...] [--ids ...] [--all]`

**判据不靠猜**：从库里学「该表哪些字段是本地化字段」（扫已建 `TXT_{Sheet}_{Field}_*` 反推字段名）
＋按「该字段有中文母版的 id 里已建 key 的占比」当覆盖率，只报覆盖率 ≥50% 字段的缺失
（低覆盖率字段本来就只有少数 id 要文本，全报会刷屏）。替代了以前每次现写的一次性扫描。
☠ 配置表前 6 行可能含跨行 cell（Item/ActvOnline/Pack），**必须 csv-aware 读**——
直接 `split('\t')` 会把表头行认错（实测 Item 表头读成 `3=原材料`，结果一个字段都识别不到）。

**配套判据**（详见 `C:\ADHD_agent\docs\ops_auto_bugfix.md` 三节该案例）：
- **同批同字段不一致 = 漏配**：同批 4 件里 1 件 key 齐全、3 件全缺 → 定性为漏配，不必怀疑代码。
- **道具名必须复用外显本体译名**：`TXT_Item_Name_<itemid>` 与 `TXT_PersonalizeAvatarFrameCfg_Name_<id>` /
  `TXT_PlayerTitle_Name_<id>` 同中文时，仓里的既有做法是**打包进同一行**（如
  `col0=TXT_Item_Name_80203|TXT_PersonalizeAvatarFrameCfg_Name_10203`）；新建独立行也可，但译文必须取本体那份。
- 模板替换法要**加断言**：`assert 参照名 in 参照句`，否则某语言用词不同会静默错位。
- 属格语言（RU/UA/PL/TR）替换套装名后要补结构词（`облика/образу/ze skórki/kostümünün`）；
  波兰语 `z` 在 s+辅音前作 `ze`。

## Text 表正确但客户端回显原始 `Text_*` key（2026-08-28 大富翁实证）

先分层检查：①目标分支 `Text__Text.tsv` 该语言列是否非空；②从正确 worktree 的
`Tools/table_exporter` 运行 `ExportTable.py`，确认 `InputPath` 指向该 worktree 且生成的目标语言
`temp_dev/ProtoGen/i18n/<lang>.bytes` 含 key/value；③检查当前 Unity 工程同名 bytes 是否含 key。
若①②有、③没有，根因是**本地客户端语言包陈旧/导入漏项**，不是翻译层 bug，也不应重复改 Text 行。

脏工程里禁止整包覆盖别人的 i18n bytes：只补目标语言缺失项，并验证「修复前全部字节前缀 SHA256 不变 +
目标 key 恰好出现 1 次」。AssetDatabase 导入后切换/重载该语言，再用
`TFW.Localization.LocalizationMgr.Get(key)` 验运行时返回真实译文；只看 TSV 或二进制字符串不算最终生效。

## ☠ 语种是 16 列不是 10 列 + 审计要按 key 限定（2026-09-01 实证）

**列位（0-based）**：`[3]`cn `[4]`en `[5]`sp `[6]`fr `[7]`id `[8]`de `[9]`kr `[10]`zh `[11]`ru `[12]`ua
`[13]`jp `[14]`it `[15]`pl `[16]`po `[17]`tr `[18]`th ⇒ **新增行 `[3]`~`[18]` 十六列全填**。
`x3-translation-automatic` 的 SKILL.md 原本只写 10 种（col4-col13），照它填会漏 jp/it/pl/po/tr/th
（本次第一遍就漏了 tr/th，被 `EMPTY` 审计抓出来）。**该文档已就地改正。**

**`i18n_leak_audit.py --changed` 在多 worktree 环境不可用**：即便带 `--tsv`，它的 `git diff HEAD`
仍跑主仓，会把别人在途的改动当成你的（实测报出 478 条别人的 block）。
⇒ **按自己的 key 用 `--prefix` 限定**。

**技巧**：新文本与已有行同文时，把新 key 追加进那一行的 `TXT_A|TXT_B|...` 串
⇒ 16 语种直接复用，零翻译风险、零新增行。只有真不同的文案才新建行。

## ★直写 tsv 建 16 语新 key 的完整姿势（2026-09-07 周年表情礼包实操，可照抄）

**何时用**：新 key 是随配置一起手工落进 `tsv/i18n/Text__Text.tsv` 的（批量克隆活动 / 新建模块）。
**☠ 别跑 CompositeI18n 扫描**（会把这些行标回「新增」下一轮重翻，见 skill 陷阱 6）。

**列位（27 列，0-based）**：`[0]`keys `[1]`校对结果 `[2]`中文修改备份 `[3]`cn `[4]`en `[5]`sp `[6]`fr `[7]`id
`[8]`de `[9]`kr `[10]`zh `[11]`ru `[12]`ua `[13]`jp `[14]`it `[15]`pl `[16]`po `[17]`tr `[18]`th，19-26 留空。
`[1]` 新行填 `AI`。

**四条实操要点**：
1. **同文的 key 打包进一行**：`[0]` 支持 `TXT_A|TXT_B|TXT_C`。本案活动名与三个礼包名同文 ⇒
   `TXT_ActvOnline_ActvName_103105|TXT_Pack_Name_81326|81327|81328` 一行搞定，**16 语只写一遍、零重复翻译风险**。
2. **含英文双引号的 cell 要按表内既有 CSV 转义写**：整体加引号 + 内层引号翻倍
   （`"Use to unlock the chat emote ""Toast""."`）。fr/ru/ua/jp 用 « » 和「」不需要转义。
3. **术语必须抄兄弟行**，别自己编：本案抄了 `TXT_Item_Name_1226`(周年庆典钥匙 = Anniversary Celebration Key)、
   `51043`(信物-凌霜 = Token - Ling Shuang)、`15476`(喝彩表情，整套描述句式)、`81323`(礼包名句式)。
4. **审计必须用 `--prefix` 列全自己的 key**（`--changed` 在多 worktree 环境审到别人头上，见陷阱 9；
   `--grep` 按主题词圈会漏，见陷阱 8）：
   `python i18n_leak_audit.py --tsv <worktree>\tsv\i18n\Text__Text.tsv --prefix K1,K2,...`

## ★表情/称号这类「同家族短名」新增前必须查撞名（2026-09-07 新增）

聊天表情 `TXT_Emoticons_Name_*` 全是 `[两三个字]` 的短名，**同义词在某些语言会撞上已有表情**，
中文看着完全不同、外语却一模一样 —— 玩家面板里出现两个同名表情。

本案实测撞了三处（新增 `[干杯]` vs 已有 `110 [举杯]` / `250 [喝彩]`）：
| 语言 | 已被占 | 本案改用 |
|---|---|---|
| en | Cheers(喝彩) / Raise a Glass(举杯) | **Toast** |
| kr | 건배(举杯) | **위하여** |
| jp | 乾杯(举杯) | 仍是 乾杯 —— **未解决，已知同名**（要严格区分需再调） |

**做法**：新增前把该前缀下**所有已有行的对应语言列拉出来做集合查重**，别只看中文。

## ☠ 跨分支同步「合并 key 行」：**必须现查目标分支的实际 key 串，禁止照抄源分支**（2026-09-09 弹珠锚点包实证）

多个 key 共用一份翻译时，`Text__Text.tsv` 的 col0 是 `|` 分隔的 key 串（新 key 直接追加进去即可复用
现成 18 语，零新增行——这是省事姿势）。但 **dev_festival 与 qa 双向分叉，同一份翻译的 key 串顺序可能相反**：

```
df : TXT_ItemObtain_ObtainName_100563|TXT_Item_Name_1214
qa : TXT_Item_Name_1214|TXT_ItemObtain_ObtainName_100563      ← 顺序反的，内容完全一样
```

⇒ 在 df 上改完、把同一条命令搬到 qa 执行，`--id/--old` 会**匹配不到**。
本次 `tsv_edit.py` 的断言直接拦下（`[断言失败] 这些ID没找到…未写盘`）——**断言机制救了一次**；
若用裸 sed/python 替换则要么改错行、要么静默无效果（i18n 不生效在运行时才暴露，极难查）。

**正确姿势**：每次到新分支先查实际 key 串再改：
```python
for r in rows:
    if r and '<某个已知key>' in r[0]:
        print(r[0])   # 拿到该分支真实的完整 key 串，用它当 --old
```
同源规律见 [[feedback_x3_branch_strategy]]（qa 与 dev_festival 是双向分叉，同步单条改动＝在目标分支基线重做）。

**顺带**：GitLab API 的 `cherry_pick` 对 df→qa 这类分叉分支**大概率直接返回 `error_code: conflict`**
（本次实测：`Sorry, we cannot cherry-pick this commit automatically`）。改动小就别跟它较劲，
按 [[workflow_x3_protected_branch_mr]] §127 在目标分支基线重做一遍，20 行以内的改动比解冲突快得多。

## 🔴🔴 判「某条文案对不对」必须查两层：tsv 单元格 ≠ 玩家看到的（2026-09-09 周年表情 ObtainTips 实证）

文本列（`Item.ObtainTips` / `Pack.Name` / `ActvOnline.ActvName` 这类 row4 标 `TXT_` 的列）
**单元格内容不进客户端**——运行时写死拼 `TXT_{表}_{字段}_{行ID}` 去 i18n 取值
（`CfgProtoTextEx.cs`，如 `CItemCfg.ObtainTips` → `TXT_Item_ObtainTips_{ID}`）。
⇒ **i18n 里没有那个 key，玩家看到的就是空白，tsv 里写什么都无所谓。**

**这不是个例，是普遍状态**（全表实测）：
```
Item 表填了 ObtainTips 单元格的道具 : 812 个
i18n 里真有 TXT_Item_ObtainTips_* key : 619 个
=> 194 个 (24%) 玩家端完全空白
```
缺 key 的包括马戏福箱 81152-81156、世界杯头像框 80300-80302、周年 5 枚表情 15477-15481 等一大批。

### 由此定三条纪律

**① 报「文案写错了」之前，先判它在哪一层。** 两层影响面完全不同：
| 层 | 症状 | 玩家影响 |
|---|---|---|
| tsv 单元格错、i18n **无 key** | 策划表里看着不对 | **零**（玩家本来就看不到） |
| tsv 单元格错、i18n **有 key** 且同错 | — | 真误导，要修 |
| tsv 对、i18n 有 key 但译文错 | — | 真误导，改 i18n 即可（场景 A） |
本次实例：一份审查报告说 qa 的 `15478 ObtainTips` 漏改会「误导玩家」——
tsv 差异确实存在（df 已改 / qa 没改），但**两边 i18n 都没这个 key**，所以当时对玩家零影响。
报告没错，但**严重程度被高估了**；反过来真问题是「这 5 条获取途径玩家一直看不到」。

**② ☠ 补 i18n key 之前必须先审 tsv 文案是否玩家向。**
无 key 期间没人管文案质量，内部术语和错字会长期潜伏；**一补 key 就直接顶到玩家脸上**。
本次补 key 前审出两类问题：
- 内部术语：`周年庆 星光集结W2(挂弹珠) 至尊档Lv1 获取` —— `W2`/`(挂弹珠)`/`Lv1` 全是内部说法
- 错字：`周年巡**游**通行证` vs 活动 i18n 实名 `巡**航**通行证`(Voyage Pass) —— 玩家按提示找不到那个活动
⇒ **定文案时去查「该活动 ActvName 的 i18n 实际值」，以它为准**，别照抄配置表里的备注名
（配置备注名常带期次/挂载关系，见 [[feedback_x3_timecycle_name_legacy]] 同源）。

**③ 查覆盖率的一句话**（判某批道具的文案到底显不显示）：
```python
# 取 Item 表填了 ObtainTips 的 ID 集合，与 i18n 里 TXT_Item_ObtainTips_\d+ 的集合求差
# 注意 i18n 首列可能是合并 key（TXT_A|TXT_B），要按 | 拆开 + 正则全文扫
```
固化在 `KB\方法论\tools\x3_i18n_textcol_coverage.py`（任意「表.文本列」通用）。

### 顺带：同文案多 key 打包，省行又零风险
15479/15480/15481 三条文案完全相同 ⇒ 只建 **1 行**、首列写
`TXT_Item_ObtainTips_15479|TXT_Item_ObtainTips_15480|TXT_Item_ObtainTips_15481`，
16 语共用。比建 3 行少 2 行冗余，且**天然不会出现三行译文不一致**。
（这就是扫描器自己合并同值 key 的机制，手写新行照抄即可。）

## ☠☠☠ 「i18n key 被合并冲掉」事故的四条判据（2026-09-10 弹弹乐界面显示 key 原文实证）

### 症状分两种，直接指向 key 的类型 —— 这是最快的分诊
| 界面表现 | 说明 | key 类型 |
|---|---|---|
| **显示空白** | 配置表文本列的自动 key（运行时拼 `TXT_{表}_{字段}_{ID}`）i18n 无值 | `TXT_*` |
| **显示 key 原文** | 代码 `LocalizationMgr.Get("LC_xxx")` 直引的自定义 key 查不到，返回 key 本身 | **`LC_*` / `lc_*`** |
实例：330 实机庆典弹弹乐界面中部直接显示 `LC_EVENT_2025anni_marble_gacha_tip1`
⇒ 看到「界面上出现一串 LC_/lc_ 开头的英文」= **自定义 key 丢了**，不是没翻译，去查 Text 表 key 在不在。

### ① 数 key 丢失必须**拆 `|`** —— 按首列整串比会虚高 2~3 倍
Text 表首列是 `TXT_A|TXT_B|TXT_C` 打包形式，**扫描器会按 cn 值合并/重组同值 key 到不同行**。
按「首列整串」做集合差，一次正常重组就被算成大批丢失：
- 本次实测：整串口径 **丢 112 串 / 增 102 串**；拆 `|` 后 **真丢 43 个，另 2042 个只是搬了行**（虚高 2.7 倍）
- 虚高部分的前缀特征：`TXT_UnitConfigMonster` 990、`TXT_Pack` 571、`TXT_ActvVoyageIsland` 240…
  **都是大批量同值行**（"免费礼包"、怪物名之类），一改一批 —— 看到这种量级就该怀疑口径。
☠ **危险后果**：按虚高数字去"恢复"，会把两千多个 key 的合法重组覆盖掉，制造比原事故更大的问题。

### ② 判 cell 级损失必须用**真 3-way**，不能用「现值 == 对方旧值」
我先用了错判据（`现值 == 功能分支旧值 ⇒ 被回退`），得出 797 个 cell 丢失 —— **错的**：
它分不清「错误地取了对方值」和「**正确地**取了对方的新值」（功能分支本来就是那些文案的作者，
`缚饰材料包→缚饰蜜露包` 这类是它自己的迭代改名，本该采用）。

正确判据（O=merge base，A/B=两侧父，M=合并结果）：
```
丢了 B 侧改动:  O[c] == A[c] != B[c]  且  M[c] == A[c]     # B 改了却没进来
丢了 A 侧改动:  O[c] == B[c] != A[c]  且  M[c] == B[c]
两侧都改了(真冲突) / 谁改了取谁 ⇒ 不计损失
```
同一次合并：错判据 797 → **正确判据 13**（784 个是正常的"谁改了取谁"）。

### ③ 判「这次合并是不是批量选边」：**合并结果 blob == 某一侧父的 blob**
```bash
M=$(git rev-parse <merge>:<path>); P2=$(git log -1 --format=%p <merge> | awk '{print $2}')
[ "$M" = "$(git rev-parse $P2:<path>)" ] && echo "整表取了父2 = 批量选边"
```
本次 `bb8cda00` 就是这样（结果 blob 与功能分支侧完全相同）。
同判据在 client 仓资源丢失场景也成立，见 [[workflow_x3_client_merge_asset_loss]]「判据=合并树==父树」。
⚠️ 注意分层：**丢失可能发生在更早一层**——本次真正丢行的是 `3dd77e17`（功能分支合 qa，
结果 42780 ≠ 任一侧 42774/42797，是真 3-way 但 union 没做够），`bb8cda00` 只是把它原封带进 qa。
所以别只看"合回主干"那一笔，要顺 first-parent 链逐笔验（`git show <ref>:<file> | grep <探针key>`）。

### ④ 🔴 仓库里**已有**兜底闸，但对 i18n 主动关掉了 —— 这是复发的制度性原因
`scripts/server_merge_audit.py` 就是为这个事故模式写的（注释原文：「同事没装 tsv3way merge driver、
手动/agent 选一方丢了另一方改动的事后兜底告警」），配套 `merge_audit_webhook.py` 挂 GitLab push webhook。
**实测它能抓到本次事故**（`--commit 3dd77e17 --include-i18n`），连根因都自己诊断出「多半是没装 tsv3way driver」。
但它默认排除 i18n：
```python
# i18n 默认排除：i18n 文件冲突走「条目齐全 + 人工逐条裁决」约定，无需丢失告警
if not args.include_i18n:
    excludes.append("i18n/")
```
⇒ **排查这类事故时一定要手加 `--include-i18n`**，否则报"无异常"是假绿灯。
⇒ 这个"人工逐条裁决"的约定 **两天内失效两次**（09-08 `5052cf66` 丢 277 个 / 09-09 `3dd77e17` 丢 43 个），
   建议至少让「key 集合净丢失」这一项不豁免（零歧义、不需人工裁决）。**改动影响所有人的告警，需用户拍板。**

### 恢复姿势（本次已验证）
1. 恢复源选**丢失前的同血缘 commit**（qa 的取 qa 自己丢失前那笔），并与 `origin/dev`/`origin/master` 交叉验内容一致
2. 只追加「整行 key 全丢」的行，**先验零混包**（没有一行同时含丢失 key 和存活 key）——混包行不能整行追加
3. 追加的 key 与现存**零重复**（重复 key 取首条，会静默覆盖，见 [[feedback_x2_i18n_duplicate_key]]）
4. `numstat` 必须是纯 `+N/0`（有 deletion = 污染了别的行）
5. 逻辑行重组时**必须认 `LC_`/`lc_` 前缀**，只认 `TXT_`/`Text_` 会把 LC 行并进上一行（见本文「陷阱7」同源）

### ⏳ 这次事故留下的**两个待拍板的制度性动作**（2026-09-10 已报用户，未执行）
数据已修（gdconfig MR **!699**→dev_festival / **!702**→qa），但根因没堵，第三次还会发生：
1. **把 i18n 从 `scripts/server_merge_audit.py` 的默认排除里拿出来** —— 至少让「key 集合净丢失」
   这一项不豁免（零歧义、不需人工裁决）。**改动影响所有人的合并告警，需用户拍板，我没动。**
   判定内核可直接用 `KB\方法论\tools\x3_i18n_keyset_diff.py`（退出码 1=有净丢，能当卡口）。
2. **让 `dev_X3NEW-2674` 的提交人装 tsv3way driver**（仓库根目录 `setup.bat`）——
   该分支仍活跃，09-10 14:50 又合过一次（那次侥幸无损）。不装下次照丢。
⚠️ 合并顺序坑：qa 侧 **!702 与 !692 都往 Text 表尾部追加** ⇒ 先合的没事，
**第二个在 GitLab 上会 CONFLICT 点不了**（服务端无 driver），需本地用 driver 重做后提新分支。

## ☠ 新增行**按表头 19 列补齐**，别照抄锚点行的宽度（2026-09-18 挖孔 6 个占位文案实证）

Text__Text.tsv 的行宽是**杂的**：27 列 38732 行（主流）/ 28 列 4924 / 19 列 79 / 26 列 18 / 24 列 6。
我按「插在哪就跟哪」的直觉，采锚点行 `TXT_ActvDigKeys_IdleFull`（28 列）把 6 个新行 pad 到 28 列
——上下邻居也全是 28 列，看起来天衣无缝，但 `pre_push_check.py` 立刻报：

```
[软告警] tsv_structure_damage tsv/i18n/Text__Text.tsv:
  数据行字段数超过表头的行数 4918 → 4924（新增 6 行）；
  多列 = 多行 cell 被错误展开或表头错位，按合并前 parent 恢复该文件
```

**闸门口径 = 拿表头列数（19）当基准**，超出一律计数，不管邻居长什么样、不管那 4918 行早就存在。
裁回 19 列后重跑 → `未检测到配置表冲突`，0 硬拦截 0 软告警。

### 纪律
1. **新增行一律 pad 到表头列数**（Text 表 = 19：optional/optional/optional + 16 语种）。锚点行更宽是历史遗留，不是范式。
2. 裁宽前先断言 `第19列及以后全是空串`，全空才是无损裁剪；有内容说明表头错位，那是另一个问题，停手。
3. 别拿「上下行也这么宽」「表里已有 4918 行这样」当放行理由 —— 闸门不看相对一致性，只看绝对宽度，你新增的 6 行就是它报的那 6 行。
4. 软告警（0 硬拦截）虽然能推，但它点名的正是你刚加的行 ⇒ 不该带着走，5 分钟能修的别留给 review。

另：我最初用朴素 `split('\t')` 自查「超宽行数」得 43677，跟闸门的 4918 差一个数量级
—— 闸门是**引号感知**解析（多行 cell 算一行），别拿裸 tab 切分去对它的数，要判就直接跑 `pre_push_check.py --dry-run`。


### 🔁 复发一次（2026-09-20 提亚马特纪念卡 92，19 行文案）

**同一个坑又踩了**，说明上面这条纪律写了不等于会用。这次的路径：

- 我照**卡 88 的邻居行**把 19 个新行 pad 到 **27 列**——和 2026-09-18 那次一模一样的推理（「插在哪跟哪」）。
- 写的时候没报错，`ExportTable.py` exit 0，我自己的 audit 脚本也全绿（因为脚本里写的期望值就是 27）。
- 真正逮到它的是**收工自检里的「写新沉淀前先 grep memory」**：grep 到本节，才发现自己刚干的正是本节禁的事。
- 修法同上：断言第 20 列及以后全空 → 裁到 19 列 → 复验前 43766 行逐字节未变 → `pre_push_check.py` 里 **`tsv_structure_damage` 消失**（只剩 251 个 `LC_UNION_IPO_*` 坏 key + 2 个 HeroUpRoute 缺引用，都是别人的存量）。

**两条加固：**
1. **自查脚本里的期望列数必须来自表头实测，不能写字面量。** 我的 `audit_i18n.py` 硬编码 `!= 27`，于是脚本忠实地为错误答案背书——自查脚本抄错前提，就是一台全绿的复读机。正确写法：`ncol = len(header.split('	'))`，再拿它判。
2. **收工自检的顺序有用**：先 grep 相关 memory，再写新沉淀。这次不是「沉淀了新知识」，是**沉淀动作本身把已交付的缺陷照出来了**——所以别把自检当成事后写作业。

相关：[[workflow_x3_protected_branch_mr]] · [[feedback_gsheet_write_rules]]

---

## ☠ 两条会话各自往 Text__Text.tsv 末尾 append ⇒ 合并后同 key 两行（2026-09-22 实证）

现象：两个人/两个会话同时给同一个新界面补文案，各自在**文件末尾**追加行。
git 对「两边都在 EOF 追加」不报冲突，**两段全留下** ⇒ 同一个 key 出现两行。
而 i18n 加载**重复 key 取首条** ⇒ 界面静默用了先写那条的译文，谁也不报错。

本次实例：纪念卡预览界面，我在 MR!2608 补了 25 个 `Text_MemorialCard_Preview_*`，
另一条会话在 MR!2607 补了 17 个，**13 个 key 完全同名**。

**开工前必做**：往 Text 表补行之前，先扫一遍**其它在途分支**有没有人也在补同一批 key：
```python
# 取两边的 key 集合比一下；一行可能挂多个 key（a|b|c），必须 split('|') 再比
set(k for L in branch_lines for k in L.split('\t')[0].split('|')) - df_keys
```
**收拾办法**：后动手的那条分支以**当前 target** 为底重建该文件，只保留自己独有的行
（本次 17 → 4）。别指望合并时手工挑——46000 行的表，冲突根本不会触发。

---

## ☠ 2026-09-22：礼包/活动名「空白」＝ 自动 key 在 Text 表里压根不存在（填了配置单元格也没用）

**现象**：海底探秘「获取途径」窗 5 张直售卡标题栏整条空白，而同活动直售链的卡有名字。

**判据链（照这个顺序查，一次到底）**：
1. 界面取值处 → `UIItemObtain.GiftPack.cs:83` `mTextPackName.text = giftCfg.Name`；
2. `giftCfg.Name` 是 proto 运行时**写死拼自动 key `TXT_{表}_{字段}_{行ID}`**（`CfgProtoTextEx`）去 i18n 查的；
3. 去 `tsv/i18n/Text__Text.tsv` 搜 `TXT_Pack_Name_<PackID>` —— **没有这行 = 空串上屏**。

⚠️ **最容易误判的一点**：`Pack.Name` 单元格里那句中文**运行时根本不读**（只喂翻译扫描器）。
"配置里明明填了名字却不显示"就是这么来的 —— 别去查 UI/DK/prefab，直接查 Text 表有没有那个 key。
同族：`TXT_Item_Name_<ItemID>` / `TXT_ActvOnline_ActvName_<AO_ID>`（见 [[reference_x3_new_actvtype_playbook]] §5）。

**补法（零翻译风险）**：找**同族已翻译行**克隆 —— `tsv_edit.py clonerow --file tsv/i18n/Text__Text.tsv --from <已有key> --new-id <新key> --after <已有key>`，16 语直接继承。

## ☠ 同一批还暴露的两个普遍洞
- **换皮改了道具名、文案没跟着改**：道具早叫「打捞铲」，12 条礼包名 + 3 条储蓄罐 + 2 条 ActvDesc + 1 条 RuleTips 还写「能量铲」。
  扫法＝`cn 列 grep 旧词`（本次一把捞出 18 条）。改的时候**术语一律取该道具 `TXT_Item_Name_*` 的既有 16 语译名，不自造新词**；
  句子里的活动名同理取 `TXT_ActvOnline_ActvName_*`（本次 RuleTips 英文写 `Deep-Sea Expedition`、权威译名是 `Abyssal Expedition`）。
- **最外显的句子行常年只有 cn/en/zh**（ActvDesc / RuleTips 尤其），其余 13 语全空，`i18n_leak_audit` 一跑就是 `EMPTY` block。
  **改这些行时顺手补齐 16 语**，别只改中英。

**配置 CN 源要同步改**（`Pack.Name` / `ActvOnline.ActvDesc` 单元格）：不改的话下次 CompositeI18n 扫描会把旧词刷回来。
`RuleTips` 的 `Title`/`Content` 列存的是 key 本身，不用动。

---

## ☠ 2026-09-22：改某个 key 之前，先判「CN 源在哪」——三处 grep 定生死

改 i18n 最容易白改的一种：改完 Text 表，下次 `CompositeI18n` 扫描把旧值刷回来。判据只有一条——**这个 key 的 CN 源在不在别处**：

| grep 位置 | 命中的含义 |
|---|---|
| `tsv/i18n/LocalLanguage__配置.tsv` | 策划案文本，**那儿才是源**，必须一起改 |
| `tsv/i18n/CoderTID__CoderTID.tsv` | 代码 TID，同上 |
| 对应配置表的文本列（`Pack.Name` / `ActvOnline.ActvDesc` / …） | 自动 key，**配置单元格才是源**，必须一起改 |
| 三处**都没有** | 该 key 只活在 `Text__Text.tsv`（有人直写进去的）⇒ **直改 Text 表即可，扫描不会刷回** |

实例：`TXT_ActvDigKeys_IdleTitle`（挂机弹窗标题）三处命中 0 ⇒ 直改一行搞定（MR !2698/!2699）；
而同期改「能量铲→打捞铲」时，`TXT_Pack_Name_*` 是 `Pack.Name` 的自动 key ⇒ **Text 表 + Pack.Name 单元格两边都改**（MR !2660）。

批量改 16 语用 `KB\方法论\tools\x3_i18n_batch_rewrite.py`（别再现写一次性脚本）。

## ☠ Text__Text.tsv 一行多 key：查「有没有 key」必须按 `|` 拆第 0 列（2026-10-19 踩）
- 同文案的 key 合并在一行第 0 列，用 `|` 连（如 `TXT_Pack_Name_208551|..._208558|...`）。直接拿第 0 列整格当 key 查 ⇒ 大量假「缺 key」（X3NEW-3570 我先报缺 21 个，实际 13 个）。
- 列：0=key(们) 1=校对标记(AI) 2=中文备份 3..18=cn en sp fr id de kr zh ru ua jp it pl po tr th；表头 4 行，数据从第 5 行起。
- 补 key 惯例=**纯 append 新行**（同文案也可另起一行，导表允许重复 cn），别往现有长行里插 key（易冲突）。同族礼包有现成译文的整行抄 16 语。
- 新英雄皮肤卡片上方档位标签读 `HeroSkin.CollectTxt`，自动 key 是 `TXT_HeroSkin_CollectTxt_<皮肤ID>`；皮肤名 `TXT_HeroSkin_Name_<皮肤ID>` 已翻译不代表标签已翻译。2026-10-29 赛米拉皮肤 101705 的名称 16 语齐全，但缺 CollectTxt key，英雄卡「史诗」横幅空白；从同档位现成行复制 16 语，按上条在 Text 表尾独立追加（MR !4676）。


## 2026-11-04 TXT字段的bytes反查入口

`ActvOnline.ActvDesc`这类TXT字段可能不在生成proto里：实际属性在`CfgProtoTextEx.cs`局部类，按`TXT_ActvOnline_ActvDesc_{ID}`生成key。先读当前proto/生成属性，不能把TSV英文字段名直接当protobuf属性访问。反查文案要解码本次`gdconfig/temp_dev/ProtoGen/i18n/<lang>.bytes`，格式为`CustomMessage_pb2.CDictStringStringInnerMessage.Vals`，逐语检查目标key和值；同时核源ActvDesc→同key的cn一致。不要误读`Tools/table_exporter/protogen-csharp/win/temp_master`或`temp_qa`旧缓存。本例!5042把103912的16语最低价修正为$4.99及以上、保留Task119门槛，独立10/10，最新完整Export及19份bytes全量解码证据在`第3包_20261030/累充三项返工_20261104/`。WIP未合，不代表实机通过。
