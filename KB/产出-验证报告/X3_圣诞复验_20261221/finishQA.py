from pathlib import Path
import re,json
D=Path('C:/ADHD_agent/KB/方法论')
doc=D/'活动程序开发/X3客户端预载与包体复审.md'
text=doc.read_text(encoding='utf8').replace('修订 3a984ad99ae，预期通过该检查。','第一次修订 3a984ad99ae 通过清单检查，但引用检查仍报 3 条。最终 32d813029f2 两项均通过。').replace('修订 169f5bfb2e6。','第一次修订 169f5bfb2e6，最终 7d3f5ce3256。')
text+="""
## 动画跨目录案例与重合 DF

- 给船皮单独目录标 DOWNLOAD 后，Unit/Animation 下的索引仍直引 attack、idle、walk，两个目标的静态检查都从 0 变成 3。把这份专用索引及其 .meta 同移到船目录 Anim 下，资源 GUID 保持 fdc0499ebe9d22b4fa5d24a3ca6d1576，复扫降到 0。不能为一条船把全局 Animation 改按需。
- 本例圣夜号目录 GUID 为 b58f8b121b9a4ae0bee8ac9a417b3c1c。预载期预期包名 x3.unit_worldmap_ship_ship_xmas26holynight__ondemand.ab。角色配置生效、切换外观布局时另看实际包名，运行时也有 x3.appearance_ 识别分支。
- DF 仍有旧目录资产和生成器模板。再合入或重出模型前先对齐 FestivalHeroShipBuilder 的 AnimAssetPath，保留目标新路径，不要同时放回旧索引和同 GUID 的 .meta。根据真实运行时加载机制决定迁移方案，不能仅靠重命名。
- 复查快照应涵盖每个目标的不同未改文件。只提供相同 diff 和 dev 收集器会遗漏 master 特有的校验。发现候选问题先找代码证据，再用负例、正例验证检查工具。脚本本身不改仓库。
"""
doc.write_text(text,encoding='utf8')
report=Path('圣诞客户端包体修复复核.md')
old=report.read_text(encoding='utf-8-sig')
report.write_text("""# 12 月 21 日 15:24 复审更新
[dev !7913](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7913) 7d3f5ce3256 与 [master !7914](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7914) 32d813029f2 取代下方旧方案。圣夜号移出 PackageSlim，改按独立目录 DOWNLOAD。动画索引连同 meta 迁入船目录。旧版清单和 TSV 仅作历史证据，源文件体积不代表实际下载量。两分支通过清单预检和增量静态引用检查。尚无移动端实际构建或真机数据。详见 [Claude 复查记录](Claude独立复查.md)。

---

"""+old,encoding='utf-8-sig')
msg="""# Claude Code 独立复查记录

复查范围为圣诞客户端 !7913 和 !7914。第一轮提供两份差异与 dev 源码快照，第二轮补入 master 特有收集器，第三轮使用修订后代码与差异。没有向 Claude 提供真实移动端构建产物。

## 交叉核实
- 原 master 清单未命中外观配置会阻塞。旧版复现 1 项错误，改为目录标记后清单通过，但出现 3 条跨目录动画静态引用，迁移后两边均 0 项。没有新增豁免或跳过守卫。
- 两条分支的 AddPopupGuard 定义均在 GameMainLogic 编译清单。CheckHasItem 已拥有英雄皮肤返回错误码，EffectDurationConfig.guid 是字符串。视频获取使用 AttachExternalCancellation，预览 Release 清空 mPreviewWait。下载超时与解码超时分别计时。
- 保留实机检查项：旧包首次下载时默认船与新船切换、立绘特效、抽奖迟回包重试和断线重连、构建清单与真实增量。没有因审查意见调整服务器或奖励业务。
- 再合 DF 时处理生成器输出旧动画目录与同 GUID 冲突，详见共享文档。
"""
for n,name in enumerate(['ClaudeReviewResult.json','ClaudeRecheck.json','ClaudeFinal.json'],1):
 v=json.loads(Path(name).read_text(encoding='utf8'))
 assert not v['is_error']
 clean=re.sub(r'(?i)https?://\S+|.*(?:password|secret|authorization|api[_-]?key).*','***',v['result'])
 msg+='\n## 第'+str(n)+'轮原评语（按当轮证据，未核项以交叉核实为准）\n\n'+clean+'\n'
Path('Claude独立复查.md').write_text(msg,encoding='utf-8-sig')
