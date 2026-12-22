import json,subprocess,hashlib
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).parent
old='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';new='fcccf1a7872883ff388c3e57d8c1086ad17d4259'
args=['git','-C',r'C:\x3-project']
def git(*a):return subprocess.check_output(args+list(a)).decode('utf-8')
diff=git('diff','--unified=1',old,new)
(ROOT/'final_branch_delta.diff').write_text(diff,encoding='utf-8')
changed=git('diff','--name-only',old,new).splitlines()
assert len(changed)==5
assert not any(x.startswith('client/') for x in changed)
assert not any('HeroSkin' in x or 'HeroClub' in x or 'Item__' in x for x in changed)
e={'checked_at':datetime.now().isoformat(),'analysis_df':old,'final_remote_df':new,'audit':'4c1d969709cb2ee037d57feeeb3fc64450700851','changed_paths':changed,'resource_and_hero_configuration_unchanged':True,'review':'仅每日礼包P3切换老虎机物资，新增奖励为1057/3791001/1002/2022；没有皮肤道具。文本仅每日礼包命名拆分，不涉及皮肤名或互动对白。原两款缺资源的投放链不变，结论沿用锁定版本。','delta_file':'final_branch_delta.diff'}
(ROOT/'final_branch_check.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')
c={'task':'全量HeroSkin俱乐部资源盘点','type':'design-doc','result':'pass','passed':8,'blocking_failures':[],'warnings':[],'checks':['全量200行/144换装/56原皮及1/141/2统计','新旧互动规格区分','两款无专用资源及合法原皮回退','静态投放引用链准确','HCI合法复用解释','75DK/12解锁道具/70QTE收集白名单','基础视频与原皮无同字节替代','版本范围及未验包体边界'],'source':'source_report_check 本轮独立验收回报及持久handoff','html_sha256':'c0ea0edc14af26d767e62a72f24421d4215be82bd252d0f1db456fd5fbc0a2e6'}
(ROOT/'checker_result.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
v=json.loads((ROOT/'validation.json').read_text(encoding='utf-8'))
assert v['failed']==0 and v['passed']==41
page=ROOT.parent/'俱乐部互动_皮肤资源盘点_20261119.html'
assert hashlib.sha256(page.read_bytes()).hexdigest()==c['html_sha256']==v['html_sha256']
readme='''# FINAL · 俱乐部互动皮肤资源盘点

负责人最关心：哪款连基础互动都缺，哪些只是未升级新版互动，以及优先补谁。

## 结论与处理建议（可调）

- HeroSkin 全200行：144换装为主统计，56原皮保留逐项矩阵。换装按阿米娜102004严格样板：1齐全、141部分、2没有。
- 优先核补103603拉拉队长·哈妮（史诗黑金染色，黑五礼包链已配）；其次101705窖藏侍酒师·赛米拉（猜酒杯50级奖励，实际排期待核）。两款均无专用基础九支和遮罩，运行时会回原皮。
- 其余142款基础九支及遮罩齐。部分不等于坏图：12款现有两层可用，耳语QTE仅102004；104703/104404有第三层亲密QTE，不能误判成完全无QTE。是否普遍升级新互动属于制作选择。
- HeroClubInteract合法复用基础行不算缺配置；仅有原皮回退不算换装专用资源齐全。品质按CollectTxt，103603不是实际黑金品质；103405才是黑金且基础资源齐。
- 以静态道具、奖励、礼包、活动引用判断投放线索，没有查询iGame实际开服。圣诞104704/104405只是返场候选；103001为2025存量，不当2026定稿。

## 可直接交付

- 上一级同名.md/.html：负责人结论、缺件清单及全200行逐项矩阵；HTML可搜索和筛选，单文件离线可用。
- inventory.json：整合记录；scan_df.json/scan_audit.json：两版逐项原始证据。
- runtime_build_evidence.json、unlock_items_check.json：代码收集与12解锁道具；75相关DK随scan明细，70个QTE JSON/OGG白名单已覆盖。
- validation.json：41项自验通过；checker_result.json：独立8项通过。report_*.png和isolated_*.png为桌面/手机及隔离副本截图。

## 版本与复用方法

分析锁定dev_festival cbd7ba2d50adb6aafcdc7830934383e3f6c528c9；audit-2026-11-18 4c1d969709cb2ee037d57feeeb3fc64450700851。
交付时dev_festival已前进至fcccf1a7872883ff388c3e57d8c1086ad17d4259。只读差分仅5表的每日礼包P3老虎机物资与礼包命名，不涉及任何皮肤、俱乐部资源或互动文本；final_branch_check.json与final_branch_delta.diff保留证据。audit未变。

复查入口：scan_club_skins.py读取锁定Git对象，normalize_inventory.py区分合法回退和新扩展，build_report.py生成报告，validate_report.py核统计与页面。使用git show/ls-tree/cat-file，不切分支、不拉取、不写源仓。必须先核锁定版本再复用脚本。
本轮未运行Unity、正式AB/CDN或逐帧造型检查。源文件存在、注册和收集规则齐，不代替正式包与真机表现验收。无废弃现役报告；同目录过程脚本与证据保留，不自行删除。
'''
(ROOT/'README_FINAL.md').write_text(readme,encoding='utf-8')
print(json.dumps({'validation_passed':v['passed'],'checker_passed':8,'html_sha256':c['html_sha256'],'remote_delta_paths':len(changed),'result':'ready'},ensure_ascii=False))
