from pathlib import Path
import re,json
D=Path('C:/ADHD_agent/KB/方法论')
assert not (D/'tools/x3_preload_review.py').exists()
src=Path('x3_preload_review.py').read_text(encoding='utf-8-sig')
(D/'tools/x3_preload_review.py').write_text(src,encoding='utf8')
doc=D/'活动程序开发/X3客户端预载与包体复审.md'
assert not doc.exists()
doc.write_text("""# X3 客户端预载与包体复审

适用场景为节日功能先合客户端，服务器与活动表稍后发布。2026-12-21 圣诞复盘。

## 交付前查什么

1. **分别查目标版本**。记录目标 SHA、merge-base、源 MR 最新 SHA。对 dev、master 各读 Context、NativeAppearanceLayout、BundleMarkConfig、AssetBundleCollect.Stats、运行时加载器与目录。即使业务 diff 完全相同，两边的收集器基线也可能不同。目标前进时看差异是否碰到这些文件。核对历史等效修复和源分支后续提交。自动评审须对上版本，先于最近 push 的评论不覆盖新提交。
2. **从使用者反查路径**。逐项串起配置或代码拼出的路径、DK 注册、Path 映射、文件与 meta、收集入口、实际加载方式。确认大小写和旧 GUID，查视频目录与 sync_raw_dirs.txt。旧安装包无法凭一次 DLC 得到新 Resources、StreamingAssets、AOT 接口、原生插件或裁剪掉的类型。沿用目标现有路径。
3. **先判加载方式，再选标记**。同步首屏、常驻预制体直引和共享图集保留原规则。异步加载的独立资源再检查 NativeUiOnDemand、PackageSlimOnDemand、Android 专属清单、目录继承与自动分组。清单只在特定构建路径生效。核路径存在、重复登记、最近祖先、子目录覆盖及场景依赖。脚本中的字符串 GUID 与 Unity fileID 对象引用应分开看。
4. **新船皮要查投放表**。若 NativeAppearanceLayout.Create 接收 packageSlimPaths 并校验 slimModels，则船皮进减包清单前先查 ShipSkin → UnitConfigTroop → DKPrefab，检查默认船、玩法船、常驻场景等限制。圣夜号原版 master 没投放行，列入 PackageSlimOnDemand 会触发“未匹配外观配置”。本例用单独同名文件夹，目录 GUID 同步写入 BundleMarkConfig 的 m_keys 与 m_values，DOWNLOAD=1。先确认父子标记、未禁标、无常驻直引、DK 能收集、旧运行时识别 IsSplitShipPrefab。不要照抄到其他模型。后续投放表接入后重新验证 x3.appearance_ 分包与默认船回退。
5. **旧包验证分开记录**。源码路径、静态引用、真实包清单、旧包实机分别给结论。源文件字节数不能当玩家下载量。查看主包与按需包清单、构建守卫、存续主包豁免和依赖实际归属。冷缓存覆盖下载中退出、弱网重进、遮罩点击和首帧。服务器活动先保持原状态。

## 只读检查

在同一个目标快照执行以下命令。把 TARGET、HEAD_SHA、DF_SHA 替换成实际引用，两个目标各跑一遍。

```powershell
python C:/ADHD_agent/KB/方法论/tools/x3_preload_review.py --target TARGET --head HEAD_SHA --source DF_SHA
python C:/ADHD_agent/KB/方法论/tools/check_ondemand_static_refs.py TARGET HEAD_SHA --repo C:/x3-project
python C:/ADHD_agent/KB/方法论/tools/x3_mr_effect_check.py --base MERGE_BASE --head HEAD_SHA --target TARGET --no-jenkins
```

第一条检查增量资源路径、meta、清单重复、源分支同路径规则差异、视频镜像、船目录和部分配置前置条件。ERROR 返回非零，REVIEW 需要核实替代机制。它不执行 Unity，不解析运行时编译表或所有间接调用，不证明必然收集。第二条只能模拟目录标记提升，另查单图清单和运行时动态路径。第三条用于 MR 增量生效判断。发布时按真实母包基线复核整段改动。

## 可回放案例

- master 旧提交 7427a0a8965，目标 b4973ab0307，预期拦截圣夜号缺少投放配置。修订 3a984ad99ae，预期通过该检查。
- dev 目标 04b01d63964，修订 169f5bfb2e6。原构建器没有同一个异常分支，不可据此推断 master 也安全。
- 丢回包按钮、三张互动图按需清单均是拆阶段时漏取的后续修复。提取功能时沿资源路径与故障关键词查后续提交，不把整笔混合提交搬入旧服批次。
""",encoding='utf8')
idx=D/'活动程序开发/X3客户端GUI知识.md'
data=idx.read_bytes()
pos=data.index('## 控件模式库'.encode())
nl=b'\r\n' if b'\r\n' in data else b'\n'
idx.write_bytes(data[:pos]+'> 节日资源预载、旧包和减包审查见 [X3 客户端预载与包体复审](X3客户端预载与包体复审.md)，包含双目标分支预检命令和圣夜号失败用例。'.encode()+nl*2+data[pos:])
print(doc)
