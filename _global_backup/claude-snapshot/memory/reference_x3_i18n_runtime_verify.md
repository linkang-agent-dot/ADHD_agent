---
name: reference_x3_i18n_runtime_verify
description: X3 i18n 改动「导表→客户端→运行时」验证固定姿势——不重启 Play 逐语言热重载断言，全程 DebugUtils 桥
metadata: 
  node_type: memory
  type: reference
  originSessionId: b1394e45-ee3b-414f-bc83-acdb02f650bd
---

X3 i18n 文案改动的三层验证固定姿势（2026-07-16 兵种术语统一案实测跑通，L1+L2 各 47 断言全绿）：

**L1 · 导表产物断言（不碰 Unity）**
- 建 detached worktree（别动主仓分支）：`git worktree add C:/X3/gdconfig-dev-l1 origin/dev --detach`，跑 `Tools/table_exporter/ExportTable.py`（cwd 必须是 table_exporter 目录），产物落 `<worktree>/temp_dev/ProtoGen/i18n/*.bytes`。
- bytes 格式 = 简版 protobuf repeated Entry{key=1,value=2}，现成解析/断言/热重载扫描脚本在 `KB\产出-本地化与美术\X3_兵种术语统一验证_20260716\scripts\`（l1_assert.py 产物断言 / l2_runtime.py 运行时扫描 / patch_md5.py md5清单同步 / gen_report_html.py 出图文报告，改期望值表即可复用；该目录同存 任务书+报告md/html+6张截图 全案范本）。
- **语言码映射坑**：文件名 `zh`=繁体(策划口径 tw)、`po`=葡语(pt)。16 语言=cn de en fr id it jp kr pl po ru sp th tr ua zh。
- **头号假阴性**：客户端 `client/Assets/Res/Config/ProtoGen/i18n/*.bytes` 时间戳很新 ≠ 内容是目标分支——主仓可能在别的分支（如 dev_festival）导的。必须对客户端 bytes 也跑一遍断言确认「吃没吃到」。

**喂客户端**：只 copy `i18n/*.bytes` 16 个文件（别整目录覆盖 ProtoGen——可能有别的案子在途改动），并同步 patch `AllTableDataMd5.txt` 里 i18n 16 行（**分隔符坑**：worktree 产物清单用 `\`、客户端清单用 `/`，按文件名归一化匹配）。动手前备份原 16+1 个文件。

**L2 · 运行时全语言扫描（不重启 Play！）**
- `TFW.Localization.LocalizationMgr` 有 Editor-only 静态方法 `Update(lang)`：**强制从磁盘现读** `Assets/Res/Config/ProtoGen/i18n/{lang}.bytes` 并设为当前字典（只换 sCurLangDict 不动 sCurLanguage/不广播 OnLanguageChanged→UI 不闪）。配合 `Get(key)` 即可逐语言断言，扫完 `Update(原语言)` 恢复。
- 全程 DebugUtils 桥 Bash 调（不需要 unity-mcp MCP 注册、不需要在 x3-project 目录起会话）：
  `python C:\x3-project\.claude\skills\DebugUtils\scripts\client.py invoke --type TFW.Localization.LocalizationMgr --member Update --kind call --args kr`
- 查当前语言用私有字段 `eval --code "TFW.Localization.LocalizationMgr.sCurLanguage"`（公有属性 CurLanguage 反射 GetMember 取不到）。
- Console 异常面：`invoke --type UnityEditor.LogEntries --member GetCount` 可拿条目数；FormatException 扫 `%LOCALAPPDATA%\Unity\Editor\Editor.log`。
- 反射桥 **string.Format 多重载解析不动**，别用它验占位符——exact-match 期望值本身就证明 `{0}`/`<color>` 完好。

**L3 · UI 截图（2026-07-16 实测全自动跑通，en/kr/jp×2界面）**：feval 会话（`DebugUtils/scripts/feval_runtime_debug.py start/exec/stop`，`--skip-lint --no-console-fallback`，`--cwd` 必须绝对路径）可以：`new UI.UIHeroInfoData()` 构造数据（**字段赋值是静默 no-op**，用 `typeof(T).GetField("x").SetValue(obj, v)`；SetValue 第一参不能是 null——null 会变 Missing 报 method not found）→ `UI.WndMgr.Show<UI.UIHeroInfo>(d)` / `Show<UI.UIRoute>()` 开窗 → `UI.WndMgr.Get<UI.UIHeroInfo>().SelectSkill(9037)`（feval 可直调私有实例方法）→ ScreenCapture 截图。**整 UI 切语言**用 client.py 属性 set：`invoke --type TFW.Localization.LocalizationMgr --member CurrentLanguage --kind set --args en`（注意属性名是 **CurrentLanguage** 不是 CurLanguage；feval 里属性赋值也是静默 no-op 不能用）。切完 Hide+Show 重开窗才重渲染。测完恢复 zh。
- 坑：英雄技能页第三技能可能是**皮肤技能**（9037 挂皮肤 103405 而非英雄 1034 本体）——GM 加英雄/满级/满星都不出，要 `unlockheroskin`。
- UIRoute（航线先锋）在 beta 330 直接 `Show<UI.UIRoute>()` 能开（无需活动 GM），六路线名直出。

相关：[[reference_x3_unity_mcp]] [[reference_x3_tsv_export_migration]]

## ☠ 2026-09-03：「新 key 加了 tsv，界面上却是空白」——完整链路与两个根因

现象：新增 i18n key，代码 `LocalizationMgr.Format(key, v)` 赋给 TFWText，**界面上什么都不显示**（不是显示 key，是**空串**）。

### 根因一：改 tsv ≠ 客户端能用。客户端读 bytes，不读 tsv
**一句话判据**（别猜，直接问运行中的客户端）：
```bash
client.py invoke --type "TFW.Localization.LocalizationMgr" --member Get --kind call --args "<你的key>"
# 返回 ""   = bytes 里没有这个 key（拿一个既有 key 做对照，它应该返回真文案）
```
`Get` 返回空串 ⇒ 必须补 bytes，路径 = **导表 → 拷 `i18n/*.bytes` 到客户端 → 热重载**。

**★ 取 bytes 必须与客户端基线对齐**：i18n bytes 是**整包**（所有 key 一起），
拿 dev_festival 基线的 bytes 盖到 qa 基线的客户端 = 把整包文案跨基线换掉。
✅ 正解 = 在**与客户端同基线**的 gdconfig 上临时加那几行 → `ExportTable.py` → 只拷
`temp_dev/ProtoGen/i18n/*.bytes`（16 个语言文件）→ **还原临时改动**。
拷完 `git status` 只该冒出这 16 个 bytes；别整个 `ProtoGen/` 一起拷（会带走配置）。

### ✅ 热重载入口：`LocalizationMgr.Update(language)`，**不用重进 Play**
```bash
client.py invoke --type UnityEditor.AssetDatabase --member Refresh --kind call
client.py invoke --type "TFW.Localization.LocalizationMgr" --member Update --kind call --args cn
```
`Update(lang)` 内部就是 `Load(lang, true)` 强制重载（`LocalizationMgr.cs:412`）。
调完再 `Get` 一次确认取到 —— 省掉重进 Play 的 ~75s 引导 + 不丢现场。
（属性名是 **CurrentLanguage**；`CurLanguage` 不存在，eval 它返回 null，别据此以为没在跑。）

### 根因二：bytes 修好了界面仍旧 —— 界面实例是「旧 prefab + 旧文案」时建的
两类一次性绑定会把你锁在旧状态，**必须关掉界面重新打开**（不是重进 Play）：
1. **节点抓取的一次性守卫**：如 `UIHeroClub.InitInteractLayers` 开头 `if (mInteractLayerBound) return;`
   —— 界面早于 prefab 改动打开过，那次抓的引用数组全 null，之后再刷也是 `null?.` 静默 return。
2. **已 Format 好的成品串**：`txt.text = LocalizationMgr.Format(...)` 是一次性求值，
   i18n 重载不会回头重刷已显示的文本，得让刷新方法再跑一遍。

**⚠️ 别急着重进 Play 排查代码**。先用这条判据分清「代码没重载」还是「界面实例旧」：
```bash
client.py eval --code "GameCommon.HeroClubUtils.InteractLayerAffixVal"   # 取你新加的常量
```
取到新值 = **代码已重载**（Play 中 Unity 也会重载 hotfix 程序集），问题只在界面实例 ⇒ 关窗重开即可。
取不到 = 才是真没重载。本轮就是靠这条，一步把「要不要重进 Play」问到底。

### ⚠️ 无静态入口的界面，agent 自己开不了
`UIHeroClub` 这类只能 `WndMgr.Push<T>()` 泛型开，而 DebugUtils 表达式解析器**不支持泛型**、
`GameObject.Find` 又只按场景根路径找（找不到 Canvas 下的 UI 根）⇒ **这一步只能请用户手动关窗重开**。
`UIHelper.*` 有静态包装的界面（如 `OpenActivityPanel`）才能自己驱动。
