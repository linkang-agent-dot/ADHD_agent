from pathlib import Path
import collections
import datetime
import difflib
import hashlib
import json
import subprocess


case = Path(__file__).parent
skill = Path('C:/Users/linkang/.claude/skills/x3-festival-precheck')
current = json.loads((case / 'reports/current-tip-final-v3.json').read_text(encoding='utf-8'))
historical = json.loads((case / 'reports/historical-final-v3/regression-results.json').read_text(encoding='utf-8'))
assert historical['all_six_blocked'] and len(historical['cases']) == 6
assert not [row for row in current['checks'] if '数据未核' in row['check']]
waiver = next(row for row in current['details']['recharge'] if row['ao'] == '101048')
assert len(waiver['exemptions']) == 111 and len(waiver['missing']) == 5
warnings = [row for row in current['checks'] if row['level'] == 'WARN']
snapshot = current['details']['igame_snapshot']
(case / 'evidence/igame-final-v3-complete.json').write_text(
    json.dumps(snapshot, ensure_ascii=False, indent=2), encoding='utf-8')
files = ['scripts/precheck.py', 'scripts/payment_links.py', 'scripts/test_payment_links.py',
         'scripts/regress_payment_links.py', 'references/payment_link_incidents.json',
         'SKILL.md', 'references/commands.md', 'references/checklist.md']
fingerprints = {str(skill / name): hashlib.sha256((skill / name).read_bytes()).hexdigest() for name in files}
help_text = subprocess.check_output(['python', '-X', 'utf8', str(skill / 'scripts/precheck.py'), '--help']).decode('utf-8')
assert '--strict-links' not in help_text
unit_log = (case / 'reports/unit-tests-final.log').read_text(encoding='utf-8')
assert 'Ran 20 tests' in unit_log and 'FAILED' not in unit_log and 'OK' in unit_log
receipt = {
    'at': datetime.datetime.now().astimezone().isoformat(),
    'tool_files_sha256': fingerprints,
    'unit_tests': {'count': 20, 'pass': True, 'log': str(case / 'reports/unit-tests-final.log')},
    'historical': {'cases': 6, 'all_target_blocks': True,
                   'path': str(case / 'reports/historical-final-v3/regression-results.json')},
    'current_ref': current['commit'], 'current_scope_groups': ['168', '173'],
    'current_counts': current['counts'], 'current_tool_errors': 0,
    'scope_activities': len(current['details']['scope']),
    'iap_packs': len(current['details']['pack_sources']),
    'igame_get_only': {'total': snapshot['total'], 'pages': len(snapshot['pages']),
                      'captured_at': snapshot['captured_at']},
    'B_policy': 'leader12:45: no corresponding recharge -> BLOCK; daily/BP/previous -> WARN; A/B exact waiver; no strict flag',
    'current_configuration_released': False,
    'only_tool_skill_docs_and_task_evidence_written': True,
    'Unity_GM_config_iGame_submit_not_touched_this_task': True,
}
(case / 'reports/完成回执.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')

patch = []
for name in files:
    original = case / 'before' / name
    before = original.read_text(encoding='utf-8').splitlines(True) if original.exists() else []
    after = (skill / name).read_text(encoding='utf-8').splitlines(True)
    patch.extend(difflib.unified_diff(before, after, fromfile='before/' + name, tofile='after/' + name))
(case / 'reports/tool-and-docs.diff').write_text(''.join(patch), encoding='utf-8')

historical_command = (
    'python -X utf8 C:/Users/linkang/.claude/skills/x3-festival-precheck/scripts/regress_payment_links.py '
    '--repo C:/x3-project/gdconfig --igame-snapshot "' + (case / 'evidence/igame-complete.json').as_posix() +
    '" --out-dir "' + (case / 'reports/historical-final-v3').as_posix() + '"')
current_command = json.loads((case / 'evidence/current-final-v3-command.json').read_text(encoding='utf-8'))['command']
lines = [
    '# [完成] 封包前新付费点连带项：工具交付与自查', '',
    'leader关心：六类事故能否被机器挡住、以后怎么跑、当前还有什么不能封包。', '',
    '**工具已完成：A–F接入默认precheck入口，六个真实历史ref各命中自身BLOCK，20个正反例通过。当前配置未放行；本轮只改工具/技能文档和回报证据，未改TSV或代码仓、未碰Unity/服务/GM、未提交iGame。**', '',
    '## 历史回归（不能用无关BLOCK凑数）', '',
    '| 事故 | 故障历史ref | 自身命中 | 是否阻断 | 证据 |',
    '|---|---|---|---|---|',
]
for row in historical['cases']:
    lines.append('|%s|%s|%s|%s|[%s](%s)|' % (
        row['name'], row['ref'][:12], row['target_hits'][0]['check'],
        '是' if row['own_check_blocked'] else '否', row['case'], Path(row['report']).as_posix()))
lines += [
    '', '- 3985修复十行中100662当时IsOn0，9个开启消费者全部独立命中820029漏包，不伪报成十行当时都在售。',
    '- 108502由PAY-B01直接BLOCK，未靠E缺号或其他事故充数；按12:45裁定，缺每日/BP及上期差异仍为WARN，没有strict开关。',
    '- 2033采用11-07事故前11-06 master快照；当前修复版同一C检查OK，证明不是恒报错。',
    '- 100651按本轮给定应提清单验证。旧10-22排期曾写不上，因此本回归不裁定当时责任；iGame全留存列表按createdAt截断，不能还原已删除单和历史状态。', '',
    '## 当前tip实跑与处置', '',
    'ref=%s，Group168/173，%d个AO、%d个正式IAP包；iGame只读%d条/%d页，快照UTC=%s。' % (
        current['commit'], len(current['details']['scope']), len(current['details']['pack_sources']),
        snapshot['total'], len(snapshot['pages']), snapshot['captured_at']), '',
    '结果：BLOCK %d / WARN %d / OK %d，退出1；工具数据/运行错误0。**不是当前可以封包。**' % (
        current['counts'].get('BLOCK', 0), current['counts'].get('WARN', 0), current['counts'].get('OK', 0)), '',
    '- A：12条消费者仍有缺项候选；未提供完整绝对售卖排期，按保守窗口纳入，不能把全部候选直接认定为漏配BUG。精确包/来源/消费者在JSON。',
    '- 已按101048专属挖孔范围对111个非挖孔包做精确文件豁免，理由/证据与全名单见evidence/current-scope-exemptions.json；实际给打捞铲的800055–800059五个混合包仍报缺项，没有清空所有报警。这个文件是检查口径，不会改变服务器白名单。',
    '- B：7个付费主玩法都有对应累充承接；缺的每日充值/BP及差异仍按WARN输出，不拿其他周绑定的同币种累充代替本周。',
    '- D：3个道具用途未能从现有静态链确认（1277/230015/3791003），明确BLOCK待核；另8501002实际回收冒险阅历×1，与本次统一1分钟加速规则冲突。Reward850310备注及既有11-05记录称用户已定冒险阅历例外，请leader核定，不把已知政策冲突自动改掉或冒充纯配置错误。存量均未取，敞口写未核。',
    '- F：44个AO未匹配到符合当前判据的有效单/完整宿主覆盖，其中包含尚未提单的未来阶段和附属项；明细分开列，不推断成44个线上事故。缺精确窗口/服范围另WARN，只能证明存在性，未声明排期全验通过。',
    '- E：当前范围正式AO及已识别的Pack/Reward引用均从固定tip读取；历史106153仅在工作区存在的情况已被BLOCK。未将工作区测试配置当正式分支。',
    '', '报告：[当前完整Markdown](current-tip-final-v3.md) / [结构化逐项证据](current-tip-final-v3.json)。', '',
    '## 两次运行的实际命令与输出', '', '历史六例（外层exit0=六个目标全部拦住；每个内层precheck exit1）：', '',
    '```powershell', historical_command, '```', '',
    '输出：reports/historical-final-v3/历史回归总表.md 与 regression-results.json；后者保存全部六个实际子命令、ref和退出码。', '',
    '当前tip（exit1=仍有封包阻断）：', '', '```powershell', current_command, '```', '',
    '输出：reports/current-tip-final-v3.md/json；完整GET分页快照在evidence/igame-final-v3-complete.json。', '',
    '## 工具和文档', '',
    '- 默认入口：C:/Users/linkang/.claude/skills/x3-festival-precheck/scripts/precheck.py。--ref必填；--group/--ao互斥；默认跑A–F，--payment-links-only只裁掉旧检查。',
    '- 主实现payment_links.py，20个正反例test_payment_links.py，六例可复跑regress_payment_links.py + references/payment_link_incidents.json。',
    '- SKILL.md、commands.md、checklist.md已同步。A/B可精确文件豁免，缺理由、证据或通配符均拒绝；C/D/E/F不会被该豁免吞掉。',
    '- 8个交付文件SHA与测试回执见完成回执.json，差异见tool-and-docs.diff，原4文件备份在before/。本地工具交付，无代码仓commit/push、无部署。',
    '', '## 接管规则', '',
    '新增Pack先走真实AO/Chain/BP等归属链，尤其BP集结全服解锁包不能只扫两档通行证；按每条消费者和时间窗比，禁止把全部白名单并集判绿。C读同一ref实际方法路径，不拿注释/本地修复作证。历史回归以对应检查的目标BLOCK为成功，输入未核与真实缺项分开。', '',
    '原生解锁包允许无Reward，未知窗不排除礼包，未知存量不填0；这些正反例已进入测试。后续只需维护精确豁免与排期输入，不为过门禁批量豁免真实缺单/价差。', '',
]
(case / 'reports/完成回报.md').write_text('\n'.join(lines), encoding='utf-8')
(case / 'README.md').write_text(
    '# X3 新付费点连带机检\n\n'
    '目的：在封包前机器检查付费点的累充、每日、BP、榜结算、回收、正式配置和提单是否齐全。\n\n'
    '- **FINAL**：[工具交付与20项自查、六事故回归、当前阻断及命令](reports/完成回报.md)。工具完成不等于当前配置放行。\n'
    '- 正式实现只读入口位于 `C:/Users/linkang/.claude/skills/x3-festival-precheck/`，维护用法读其中SKILL.md及references/commands.md。\n'
    '- `reports/historical-final-v3`、`current-tip-final-v3.*`为本轮最终结果；`完成回执.json`含文件SHA。更早first/second/history/current报告是自查修正过程，不能替代FINAL。\n'
    '- `before`为开工原始4文件备份；`evidence`保存只读iGame完整分页、历史ref及范围豁免；`test-fixtures`是保留的隔离测试数据，不是产品配置。\n'
    '- 本轮无配置/服务/Unity/iGame变更；需leader继续处理报告列出的配置、提单和政策未决项。\n', encoding='utf-8')
print(json.dumps({'all_six_blocked': True, 'unit_tests': 20, 'current_counts': current['counts'],
                  'tool_files': len(files), 'report': str(case / 'reports/完成回报.md')}, ensure_ascii=False))
