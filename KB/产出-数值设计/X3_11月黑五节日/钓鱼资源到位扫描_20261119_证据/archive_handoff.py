import json,hashlib
from pathlib import Path
from snapshot import ROOT
result={'task':'黑五钓鱼11-25资源到位扫描','type':'design-doc','result':'pass','checks':[{'rule':x,'passed':True} for x in ['43项计数准确','皮肤25项与QTE20行覆盖','233DK及音频QTE证据','25条29键物理行缺译核实','3处内层引用保留不确定性','10072110正确排除','报告一致及验收边界明确']],'summary':'7/7 客观项通过','blocking_failures':[],'warnings':[],'human_review':['补25条29键的15语译文','程序确认结果页1处引用是否闲置或需修复','程序确认鲸船2处引用是否闲置或需补齐'],'actual_changes':'验收员无业务文件或仓库改动','verification':'验收员交叉核对机器证据，并git show抽查资源对象及全部缺译物理行','html_sha256':'fabc42e56c8f6fd7c2cb29d2a49a217c57604a5bc9effb8a253d3bc734bde6be','source':'/root/source_report_check final，主会话持久化'}
(ROOT/'checker_final.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# 钓鱼资源到位扫描 · FINAL证据入口

本轮只读扫描已完成，不代表三组上线待办已修复。面向策划负责人查看父目录同名MD/HTML。

- 锁定分支：dev_festival `7c4186d89370596fa5693d71cb3559e8befe1563`；audit-2026-11-18 `4c1d969709cb2ee037d57feeeb3fc64450700851`，开工与交付前两次读取远端一致。
- 最终清单：inventory.json，43项=33到位/10部分/0整项缺；10部分=7旧稿已被新版替换+2内层引用待确认+1多语言缺口。
- 三组接管事项：补25条物理记录（29键）缺少的15语；确认结果页1处、鲸船2处内部GUID引用是否闲置或需修复。两个模型槽渲染模式字段均为0，不断言实际坏图。
- 已到仓：233个DK，103条直接/名称加载路径，779个内层依赖文件；皮肤二层QTE为11-18 v3五语整片，勿按旧HTML重做。
- 参考源：skin_checklist.json、progress_checklist.json，保存源HTML路径及SHA。
- 原始核查：scan_df.json / scan_audit.json；dependencies_df.json / dependencies_audit.json；puzzle_reference_closure.json补充Puzzle1846→1117/117→奖励→Item，全部DK已在主扫描，无新增缺口。
- 验收：validation.json 32项；checker_final.json 独立7/7；report_desktop/mobile.png和isolated_desktop/mobile.png是最终HTML新鲜渲染。
- 可复跑入口：intake.py → audit_resources.py（使用snapshot.py的Git只读类）→ localization_finish.py → dependencies.py → normalize_scope.py → build_report.py → validate_report.py。固定ref，不fetch/checkout；更新版本先重新只读核实远端与本地对象。其它probe/patch脚本仅保留过程证据，不作为复跑入口。
- 机制要点：Path的keys/values按下标对应；配置DK核白名单，代码DK核常量，不要求二者同时出现；按命名加载的皮肤文件无需额外DK；翻译别名共用行须去重，物理行号不可用CSV记录序号替代；泰语分隔符单空格不是缺译。
- 范围：10072106/07/08/09/11。10072110已核实为关闭的陨潮争夺，排除；历史额外Dialogue10101/10102与钓鱼纪念卡1010101—1010208不是同组，已排除。

本轮无源码/配置仓修改、无Unity操作、无提交、无推送、无删除。所有本轮产物在KB，派单回报在CodexDispatch。
'''
(ROOT/'README_FINAL.md').write_text(text,encoding='utf-8')
print('Saved checker and handoff',hashlib.sha256((ROOT.parent/'钓鱼资源到位扫描_20261119.html').read_bytes()).hexdigest())
