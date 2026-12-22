"""Build the standalone OAP test report from the current case ledger and evidence."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import html
import json
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'OAP退款验证_完整用例与执行记录.html'
EX = ROOT / 'execution_20261106'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def esc(value):
    return html.escape(str(value), quote=True)


def inline(value):
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', esc(value)).replace('**', '')


def link(path, label=None):
    return f'<a href="{quote(str(path).replace(chr(92), chr(47)), safe="/:#")}">{esc(label or path)}</a>'


def evidence(paths):
    return '<ul class="evidence-links">' + ''.join('<li>' + link(x) + '</li>' for x in dict.fromkeys(paths)) + '</ul>'


def log_excerpt(name, path, predicate, limit=30):
    lines = path.read_text(encoding='utf-8-sig', errors='replace').splitlines()
    chosen = [line for line in lines if predicate(line)][:limit]
    return f'<details class="evidence-panel"><summary>{esc(name)} <span>{len(chosen)} 条节选</span></summary><pre>{esc(chr(10).join(chosen))}</pre><p class="source-line">原始记录：{link(path.relative_to(ROOT))}</p></details>'


ledger = read_json(ROOT / 'test_results.json')
cases = ledger['cases']
assert len(cases) == 18
counts = {k: sum(c['status'] == k for c in cases) for k in ('PASS', 'PARTIAL', 'BLOCKED', 'FAIL')}
assert counts == ledger['full_case_totals']
plans = {}
for line in (ROOT / '测试用例与判据.md').read_text(encoding='utf-8-sig').splitlines():
    if re.match(r'\|T\d+\s', line):
        cells = [x.strip() for x in line.strip('|').split('|')]
        ident = re.match(r'T\d+', cells[0]).group()
        assert len(cells) == 4, (ident, len(cells))
        plans[ident] = {'steps': cells[1], 'expected': cells[2], 'logs': cells[3]}
assert len(plans) == 18

labels = {'PASS': '完整通过', 'PARTIAL': '部分覆盖', 'BLOCKED': '待补齐', 'FAIL': '当前失败'}
groups = {'T1': '资金与追回', 'T2': '资金与追回', 'T3': '资金与追回', 'T4': '资金与追回',
          'T13': '资金与追回', 'T18': '资金与追回', 'T5': '开关与时间', 'T6': '开关与时间',
          'T7': '开关与时间', 'T8': '开关与时间', 'T9': '开关与时间', 'T15': '开关与时间',
          'T17': '开关与时间', 'T10': '可靠性与回归', 'T11': '可靠性与回归',
          'T12': '可靠性与回归', 'T14': '可靠性与回归', 'T16': '可靠性与回归'}

cards = []
for case in cases:
    ident = case['id']
    plan = plans[ident]
    status = case['status']
    cards.append(f'''<details class="case" id="{ident}" data-status="{status}" data-group="{groups[ident]}">
<summary><span class="case-id">{ident}</span><span class="case-title">{esc(case['name'])}<small>{groups[ident]}</small></span><span class="pill {status.lower()}">{labels[status]}</span><span class="chevron" aria-hidden="true">＋</span></summary>
<div class="case-body"><div class="actual"><strong>实际执行与结论</strong><p>{inline(case['reason'])}</p></div>
<div class="case-columns"><div><h4>前置与操作步骤</h4><p>{inline(plan['steps'])}</p></div><div><h4>完整用例的通过判据</h4><p>{inline(plan['expected'])}</p></div></div>
<div class="log-guide"><h4>核对日志与数据</h4><p>{inline(plan['logs'])}</p></div>
<details class="source-details"><summary>原始证据路径 · {len(set(case.get('evidence', [])))} 项</summary>{evidence(case.get('evidence', []))}</details></div></details>''')

cfg = read_json(EX / 'config_changed_12_rows.json')['after']
config_rows = ''.join(f'<tr><td>{esc(row[1])}</td><td>{int(row[3]):,}</td><td>{esc(row[2])}</td><td><span class="guard">{esc(row[6])}</span></td><td>11-04 → 12-13</td></tr>' for row in sorted(cfg, key=lambda x: int(x[3])))
deploy_rows = ''.join(f'<tr><td>{esc(row["Name"].replace("default_", ""))}</td><td><span class="run-dot"></span>{esc(row["Status"])}</td><td><code>{esc(row["LastDeployTag"])}</code></td><td>{esc(row["LastDeployTime"].replace("T", " "))}</td></tr>' for row in read_json(EX / 'deployment_after.json'))

cash_rows = [
    ('初始', '—', '0', '0', '0', '独立模拟号3001137；旧邮件附件尚未领取'),
    ('第一次模拟买入', '5974', '100', '205', '0', '基础200 + 一档自动补发5'),
    ('第一次模拟退款', '5976', '0', '0', '5', '本金扣200；返利应追10，扣5、欠5'),
    ('同订单重复退款×2', '5978 / 5979', '0', '0', '5', '消费端 duplicate refund，无额外回收'),
    ('退款后再领', '5980', '0', '0', '5', '500门槛档被拦，未发奖励邮件'),
    ('再买回', '5981 / 5982', '100', '205', '0', '200 − 旧欠5 + 两档补发10'),
    ('扣清场景造状态', '5983', '100', '210', '0', '仅向模拟号加5测试金砖，单独记账'),
    ('第二次模拟退款', '5984 / 5985', '0', '0', '0', '本金200 + 返利10全部扣清'),
    ('正常销毁后重登', '5987 / 5988', '0', '0', '0', 'GM与Mongo一致；冷加载子项PASS'),
]
cash_table = ''.join('<tr>' + ''.join(f'<td>{esc(x)}</td>' for x in row) + '</tr>' for row in cash_rows)

guard_log = log_excerpt('12 档 Guard2 拦截日志', EX / 'runtime_guard_probe/server_logs_full.stdout.txt', lambda s: 'guard2-readback-20261106' in s and 'below threshold(blocked)' in s, 12)
money_log = log_excerpt('补发、追回与重复退款日志', EX / 'T1_T2_T3_T4_T11_full_logs.stdout.txt', lambda s: any(x in s for x in ('revoke done:', 'reissue stage:', 'duplicate refund', 'below threshold(blocked)')), 20)
cold_log = log_excerpt('销毁、重新登录与欠款读回', EX / 'cold_reload_1451/lifecycle_logs.stdout.txt', lambda s: 'detected_level="info"' in s and 'ID[3001137]' in s and any(x in s for x in ('OnDestroy', 'destroy player', 'save player', ' OnLogin', 'GMOapTopupRevokeStatus')), 12)
mail_checks = read_json(EX / 'mail_recovery_checks.json')
mail_html = ''.join(f'''<article class="mail-card"><span class="eyebrow">{esc(m['subject'].split('_')[-1])} · {'扣清说明' if m['subject'].endswith('3000020') else '欠款说明'}</span><h4>{'返利追回完成' if m['subject'].endswith('3000020') else '返利追回并记欠款'}</h4><p>邮件服务接收：<strong class="teal">{'成功' if m['tgs_send_finished'] else '待确认'}</strong> · 附件为空</p><pre>{esc(json.dumps(m['contentArgs'], ensure_ascii=False, indent=2))}</pre><small>参数依次为订单、金额、档位明细、应追回；欠款邮件另含实际扣回和剩余欠款。客户端收信/文案展示尚未验证。</small></article>''' for m in mail_checks)

role = ledger.get('purchase_role_20261106', {})
asof = datetime.fromisoformat(ledger['last_updated_utc']).astimezone(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
generated = datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
summary_cases = [{'id': c['id'], 'name': c['name'], 'status': c['status'], 'actual': c['reason'], 'plan': plans[c['id']], 'evidence': c.get('evidence', [])} for c in cases]
snapshot = {'as_of_utc': ledger['last_updated_utc'], 'totals_full_cases': counts, 'debt_cold_reload': ledger.get('debt_cold_reload_20261106'), 'purchase_role': role, 'cases': summary_cases}

template = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>OAP 退款验证｜完整用例与执行记录</title>
<style>
:root{--ink:#142b3a;--muted:#61717d;--line:#dce2e5;--paper:#f5f4ef;--white:#fff;--teal:#176c65;--teal-bg:#e6f2ee;--amber:#946219;--amber-bg:#fcf1d9;--slate-bg:#edf0f4;--red:#a43d37;--red-bg:#faeae6;--nav:206px}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:30px}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.75 "Microsoft YaHei","PingFang SC",sans-serif}a{color:var(--teal);text-underline-offset:4px}button,input{font:inherit}button{cursor:pointer}button:focus-visible,a:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #d9a94b;outline-offset:4px}button{border:1px solid var(--line);border-radius:5px;background:white;color:var(--ink);padding:8px 14px;font-size:13px}button:hover{border-color:var(--teal)}h1,h2,h3,h4,p{margin:0}h1,h2,h3{line-height:1.3}h1{font-size:clamp(34px,4vw,54px);font-weight:600;letter-spacing:-1.8px}h2{font-size:26px;letter-spacing:-.7px}h3{font-size:18px}h4{font-size:14px;margin-bottom:7px}small{font-size:12px;color:var(--muted)}code,.mono,pre{font-family:Consolas,"Microsoft YaHei",monospace}code{font-size:.88em;background:#edf1f2;padding:2px 5px;border-radius:3px;overflow-wrap:anywhere}pre{font-size:12px;line-height:1.8;white-space:pre-wrap;word-break:break-word;margin:12px 0 0;padding:18px;background:#f0f3f4;border-radius:5px;color:#314b5c}ul,ol{padding-left:20px;margin:10px 0}li+li{margin-top:6px}section{margin:54px 0;scroll-margin-top:28px}section:first-child{margin-top:0}.shell{max-width:1600px;margin:auto;display:grid;grid-template-columns:var(--nav) minmax(0,1fr);min-height:100vh}.sidebar{padding:34px 20px 30px 28px;border-right:1px solid var(--line);position:sticky;top:0;height:100vh;display:flex;flex-direction:column}.brand{display:flex;align-items:center;gap:9px;font-size:14px;letter-spacing:1.7px;font-weight:700}.brand-symbol{display:grid;place-items:center;background:var(--ink);color:#fff;width:28px;height:28px;border-radius:4px;font-family:Georgia,serif}.sidebar .project{font-size:11px;color:var(--muted);letter-spacing:1.1px;margin:13px 0 39px}.nav{display:grid;gap:8px}.nav a{text-decoration:none;color:#5f707b;font-size:13px;padding:8px 10px;border-radius:4px}.nav a:hover{background:#e9ece7;color:var(--ink)}.nav a em{font-style:normal;font:11px Consolas,monospace;display:inline-block;width:25px;color:#8d999e}.side-foot{margin-top:auto;font-size:11px;line-height:1.9;color:#7a878d}.main{min-width:0;padding:35px clamp(24px,5vw,76px) 65px;max-width:1320px}.topbar{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--line);padding-bottom:18px;gap:18px;font-size:11px;color:var(--muted);letter-spacing:1px}.tag{display:inline-flex;align-items:center;gap:7px;padding:3px 9px;border:1px solid #bccdc8;background:#eff6f1;border-radius:3px;font-size:11px;color:var(--teal);letter-spacing:1px}.dot{width:6px;height:6px;background:var(--teal);border-radius:50%}.eyebrow{display:block;font:11px/1.8 Consolas,"Microsoft YaHei",monospace;color:var(--muted);letter-spacing:1.4px;text-transform:uppercase}.hero{padding-top:40px}.hero .eyebrow{margin-bottom:14px}.hero-sub{font-size:18px;margin-top:18px;color:#425764;max-width:720px}.report-context{display:flex;gap:20px;flex-wrap:wrap;color:var(--muted);font-size:12px;margin:20px 0 26px}.verdict{display:grid;grid-template-columns:48px minmax(0,1fr);gap:17px;padding:24px;background:var(--ink);color:white;border-radius:7px}.verdict-icon{font:30px Georgia,serif;line-height:1.3;color:#84bbb0}.verdict h3{font-size:20px;font-weight:500}.verdict p{font-size:13px;color:#c1d0d5;margin-top:8px}.verdict strong{color:#fff}.metrics{display:grid;grid-template-columns:repeat(4,1fr);margin-top:22px;border:1px solid var(--line);background:var(--white);border-radius:6px}.metric{padding:20px 22px;position:relative}.metric+.metric{border-left:1px solid var(--line)}.metric b{display:block;font:42px/1.1 Georgia,serif;letter-spacing:-1px;margin:9px 0}.metric span{font-size:12px;color:var(--muted)}.metric.partial b{color:var(--amber)}.metric.blocked b{color:#71808c}.note{font-size:12px;color:var(--muted);margin-top:12px}.section-heading{display:flex;justify-content:space-between;align-items:end;gap:18px;margin-bottom:22px}.section-heading p{color:var(--muted);font-size:12px;max-width:540px;margin-top:8px}.section-no{font:12px Consolas,monospace;color:var(--teal);display:block;margin-bottom:7px}.panel{border:1px solid var(--line);background:white;border-radius:6px;padding:23px}.two-col{display:grid;grid-template-columns:1fr 1fr;gap:16px}.panel p{font-size:13px;color:#536672;margin-top:8px}.teal{color:var(--teal)}.pill{display:inline-flex;align-items:center;justify-content:center;white-space:nowrap;border-radius:3px;font-size:11px;font-weight:600;padding:3px 9px;line-height:1.8}.pass{background:var(--teal-bg);color:var(--teal)}.partial{background:var(--amber-bg);color:var(--amber)}.blocked{background:var(--slate-bg);color:#627180}.fail{background:var(--red-bg);color:var(--red)}.flow{display:flex;gap:8px;flex-wrap:wrap;margin:19px 0 0}.flow-node{padding:8px 12px;background:#eef2f0;border:1px solid #e0e6e2;border-radius:4px;font-size:12px}.flow-arrow{align-self:center;color:#95a6aa}.group-index{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:18px}.group-index>div{border-top:2px solid #c2cfc9;padding:13px 0 5px}.group-index strong{display:block;font-size:13px;margin-bottom:6px}.group-index a{font:12px/2.3 Consolas,monospace;display:inline-block;margin-right:12px}.toolbar{padding:15px;background:#eaece6;border-radius:6px;margin-bottom:13px;display:flex;flex-wrap:wrap;align-items:center;gap:8px}.search{flex:1;min-width:190px;border:1px solid #cad3d0;border-radius:4px;background:white;padding:9px 12px;font-size:13px}.filters{display:flex;flex-wrap:wrap;gap:5px}.filters button{padding:7px 10px;border-color:transparent;background:transparent}.filters button[aria-pressed=true]{background:var(--ink);color:#fff}.matrix-tools{display:flex;align-items:center;justify-content:space-between;margin:10px 0 13px;gap:14px;font-size:12px;color:var(--muted)}.matrix-tools button{background:none;border:0;padding:3px 7px;color:var(--teal);font-size:12px}.case{background:white;border:1px solid var(--line);border-radius:5px;margin:8px 0;scroll-margin-top:25px}.case>summary{display:flex;align-items:center;gap:15px;padding:15px 19px;list-style:none;cursor:pointer}.case>summary::-webkit-details-marker{display:none}.case-id{font:14px Consolas,monospace;color:#7a8c97;min-width:31px}.case-title{flex:1;min-width:0;font-size:14px;font-weight:600}.case-title small{display:block;font-size:10px;font-weight:400;letter-spacing:.6px;margin-top:2px}.chevron{font-size:19px;line-height:1;color:#91a1a7;transition:transform .15s}.case[open]>.case-body{border-top:1px solid var(--line)}.case[open] .chevron{transform:rotate(45deg)}.case-body{padding:21px}.actual{padding:16px 18px;border-left:3px solid #b49359;background:#faf7ed}.actual strong{font-size:12px;color:#81622b}.actual p{font-size:13px;margin-top:7px}.case-columns{display:grid;grid-template-columns:1fr 1fr;gap:27px;margin-top:23px}.case-columns p,.log-guide p{font-size:13px;color:#4a606d}.log-guide{margin-top:22px;padding-top:17px;border-top:1px solid #edf0f1}.log-guide h4{color:#6c7e88;font-size:12px}.source-details{margin-top:20px;border-top:1px dashed var(--line);padding-top:12px}.source-details summary{cursor:pointer;font-size:12px;color:var(--teal)}.evidence-links{font:11px/1.9 Consolas,"Microsoft YaHei",monospace;overflow-wrap:anywhere}.evidence-links a{color:#697e88}.empty{padding:34px;text-align:center;border:1px dashed var(--line);border-radius:5px;color:var(--muted);font-size:13px}.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:5px;background:#fff}table{width:100%;border-collapse:collapse;font-size:12px;text-align:left}th{font-weight:500;color:var(--muted);font-size:11px;white-space:nowrap;background:#f0f3f1;padding:12px 15px;border-bottom:1px solid var(--line)}td{padding:11px 15px;border-bottom:1px solid #e9edef;vertical-align:top}tbody tr:last-child td{border-bottom:0}td code{background:none;padding:0;font-size:11px}td:first-child{color:var(--ink)}.cash table{min-width:730px}.cash td:nth-child(3),.cash td:nth-child(4),.cash td:nth-child(5){font-family:Consolas,monospace;font-weight:600}.cash td:last-child{min-width:230px;color:var(--muted)}.callout{border-left:3px solid #c3a46a;padding:15px 20px;background:#fcf5e5;font-size:13px;color:#755a2f;margin:16px 0 22px}.callout p+p{margin-top:8px}.evidence-panel{margin-top:13px;border:1px solid var(--line);border-radius:5px;background:white}.evidence-panel>summary{padding:14px 18px;font-size:13px;cursor:pointer}.evidence-panel>summary span{font-size:11px;color:var(--muted);margin-left:8px}.evidence-panel pre{border-radius:0;margin:0;max-height:460px;overflow:auto;white-space:pre;word-break:normal}.source-line{padding:12px 18px;font-size:11px;color:var(--muted);overflow-wrap:anywhere}.mail-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:18px}.mail-card{padding:22px;border:1px solid var(--line);border-radius:5px;background:white}.mail-card h4{font-size:17px;margin-top:8px}.mail-card p{font-size:12px}.mail-card pre{font-size:11px}.mail-card small{display:block;margin-top:13px}.correction{border:1px solid #b9d2c8;background:#eff7f1;border-radius:6px;overflow:hidden}.correction-head{padding:23px 25px;display:flex;gap:20px;align-items:center;border-bottom:1px solid #d5e5db}.correction-head .pill{font-size:14px;padding:6px 14px;background:#176c65;color:white}.correction-head h3{font-size:19px}.correction-head p{font-size:12px;color:#587266;margin-top:5px}.timeline{padding:20px 25px}.timeline-row{display:grid;grid-template-columns:90px 1fr;gap:15px;padding:10px 0;font-size:13px}.timeline-row time{font:12px/1.8 Consolas,monospace;color:#657a6e}.timeline-row p{color:#355447}.timeline-row:not(:last-child){border-bottom:1px solid #dce8de}.timeline-row strong{font-weight:600}.correction-foot{padding:16px 25px;background:#e6f1e9;font-size:12px;color:#527162}.code-chain{display:grid;gap:7px;font-size:12px;margin-top:18px;color:#607780}.code-chain code{display:inline}.env-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:16px;margin-top:18px}.meta-list{display:grid;grid-template-columns:92px 1fr;gap:12px 14px;margin-top:16px;font-size:12px}.meta-list dt{color:var(--muted)}.meta-list dd{margin:0;overflow-wrap:anywhere}.guard{display:inline-grid;place-items:center;width:23px;height:22px;border-radius:3px;color:var(--teal);background:var(--teal-bg);font-family:Consolas,monospace}.run-dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--teal);margin-right:6px}.config-table{margin-top:18px}.config-table table{min-width:610px}.role-card{display:grid;grid-template-columns:1fr auto;gap:20px;padding:26px;background:var(--ink);color:white;border-radius:6px}.role-id{font:44px/1.2 Georgia,serif;letter-spacing:.4px;display:block;margin:9px 0}.role-card .eyebrow{color:#a6bebf}.role-card p{font-size:13px;color:#c1d0d5}.role-facts{align-self:center;display:grid;gap:8px;font-size:12px;color:#c5d5d5;text-align:right}.next-grid{display:grid;grid-template-columns:1fr 1fr;gap:17px;margin-top:18px}.next-grid li{font-size:13px;color:#536773}.source-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}.source-grid h4{margin-bottom:14px}.source-grid a{display:block;font-size:12px;margin:8px 0;overflow-wrap:anywhere}.footnote{padding:20px 0 0;border-top:1px solid var(--line);margin-top:32px;font-size:11px;color:var(--muted);display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}[hidden]{display:none!important}
@media(max-width:1000px){:root{--nav:170px}.sidebar{padding:25px 12px 25px 18px}.main{padding:25px 26px 50px}.hero h1{font-size:40px}.metric{padding:18px}.env-grid{grid-template-columns:1fr}.deploy-table table{min-width:650px}}
@media(max-width:740px){.shell{display:block}.sidebar{position:static;height:auto;padding:16px 20px;border-right:0;border-bottom:1px solid var(--line)}.sidebar .project,.side-foot{display:none}.nav{display:flex;gap:4px;overflow:auto;margin-top:12px}.nav a{white-space:nowrap;font-size:11px;padding:4px 8px}.nav a em{display:none}.main{padding:20px 18px 45px}.hero{padding-top:25px}.hero h1{font-size:35px;letter-spacing:-1px}.hero-sub{font-size:16px}.topbar{font-size:10px}.verdict{grid-template-columns:25px 1fr;padding:20px;gap:10px}.verdict-icon{font-size:24px}.verdict h3{font-size:17px}.metrics{grid-template-columns:1fr 1fr}.metric{padding:16px 20px}.metric b{font-size:35px}.metric:nth-child(3){border-left:0;border-top:1px solid var(--line)}.metric:nth-child(4){border-top:1px solid var(--line)}section{margin:36px 0}.two-col,.mail-grid,.next-grid,.source-grid,.case-columns{grid-template-columns:1fr}.group-index{gap:12px}.group-index strong{font-size:11px}.group-index a{font-size:10px;margin-right:6px}.case>summary{padding:13px 12px;gap:9px}.case-title{font-size:12px}.case-id{font-size:12px;min-width:25px}.case-body{padding:16px}.case-columns{gap:20px}.timeline-row{grid-template-columns:66px 1fr;gap:8px}.timeline,.correction-head{padding:19px}.correction-head{gap:12px}.correction-head h3{font-size:17px}.role-card{grid-template-columns:1fr}.role-facts{text-align:left;display:flex;flex-wrap:wrap;gap:12px}.role-id{font-size:39px}h2{font-size:23px}.section-heading{display:block}.matrix-tools{font-size:11px}.toolbar{padding:11px}.search{width:100%;flex-basis:100%}.filters button{font-size:11px}.panel{padding:19px}}
@media print{body{background:#fff;font-size:11px}.shell{display:block}.sidebar,.toolbar,.matrix-tools,.topbar button,.chevron,.print-button{display:none!important}.main{padding:0;max-width:none}.hero{padding-top:12px}h1{font-size:30px}.hero-sub{font-size:14px}.verdict,.role-card{background:#edf2f0!important;color:#142b3a}.verdict p,.verdict strong,.role-card p,.role-facts{color:#142b3a}.metrics{margin-top:15px}.metric b{font-size:28px}section{margin:25px 0}.case{break-inside:avoid}.case[hidden]{display:block!important}details:not([open])>:not(summary){display:block!important}pre{white-space:pre-wrap!important;word-break:break-word!important;max-height:none!important}.evidence-panel pre{font-size:8px}.evidence-links{font-size:9px}.table-wrap{overflow:visible}table{min-width:0!important;font-size:9px}td,th{padding:7px}.source-details{display:none}.footnote{font-size:9px}a{color:#142b3a}.nav{display:none}.two-col,.mail-grid,.case-columns{gap:13px}}
</style></head><body>
<div class="shell"><aside class="sidebar"><div class="brand"><span class="brand-symbol">O</span> OAP / QA</div><div class="project">X3 · BLACK FRIDAY 2026</div><nav class="nav" aria-label="报告目录"><a href="#overview"><em>01</em>结论与覆盖</a><a href="#cases"><em>02</em>18 条用例</a><a href="#runs"><em>03</em>实测与资金账</a><a href="#cold"><em>04</em>冷加载改判</a><a href="#environment"><em>05</em>环境与配置</a><a href="#next"><em>06</em>真人验证</a><a href="#sources"><em>07</em>原始记录</a></nav><div class="side-foot">单文件离线报告<br>关键证据已内嵌<br>原始记录链接需保留同目录</div></aside>
<main class="main"><div class="topbar"><span>TEST RECORD / 退款追回验证</span><span class="tag"><span class="dot"></span>BETA 510 / 511</span><button class="print-button" id="print-report">打印 / 另存 PDF</button></div>
<section id="overview" class="hero"><span class="eyebrow">黑五网页累充 · 方案 A 验证记录</span><h1>OAP 退款验证</h1><p class="hero-sub">游戏侧子项已验证，<br>真实支付闭环待完成。</p><div class="report-context"><span>台账截至 @@ASOF@@ · UTC+8</span><span>18 条完整用例</span><span>GM模拟 / 冷加载 / 真实链路分开记账</span></div>
<div class="verdict"><div class="verdict-icon">↗</div><div><h3>真实离线买退已验证，已领返利追回仍待补测。</h3><p>11-09 第二笔99.99本金10500已扣回，四高档825在发奖前被拦下。<strong>本金回收与已领返利追回分别判定</strong>；下一步先领既有20金砖邮件，再由用户退对应4.99。欠款冷加载PASS、此前功能FAIL撤销的结论保留。</p></div></div>
<div class="metrics"><div class="metric"><span>完整 PASS</span><b>@@PASS@@</b><span>整条端到端用例通过</span></div><div class="metric partial"><span>部分覆盖</span><b>@@PARTIAL@@</b><span>已取得限定范围证据</span></div><div class="metric blocked"><span>待补齐</span><b>@@BLOCKED@@</b><span>未执行或条件未齐</span></div><div class="metric"><span>当前 FAIL</span><b>@@FAIL@@</b><span>已撤销项不计当前失败</span></div></div><p class="note">“待补齐”对应台账 BLOCKED；“部分覆盖”对应 PARTIAL。没有把 GM 返回成功、日志无报错或配置部署成功计为整条 PASS。</p>
<div class="flow" aria-label="退款验证链路"><span class="flow-node">购买到账</span><span class="flow-arrow">→</span><span class="flow-node">订单归期 / 有效累计</span><span class="flow-arrow">→</span><span class="flow-node">领奖闸门</span><span class="flow-arrow">→</span><span class="flow-node">邮件附件领取</span><span class="flow-arrow">→</span><span class="flow-node">退款追回 / 欠款</span><span class="flow-arrow">→</span><span class="flow-node">再买回自动补发</span></div></section>

<section id="cases"><div class="section-heading"><div><span class="section-no">02 / CASE MATRIX</span><h2>18 条用例，逐项展开</h2><p>每条同时列出完整验收标准、已经执行的范围、实际结论及证据。部分通过不会覆盖尚未做的步骤。</p></div></div>
<div class="group-index"><div><strong>资金与追回</strong><a href="#T1" data-case-link>T1</a><a href="#T2" data-case-link>T2</a><a href="#T3" data-case-link>T3</a><a href="#T4" data-case-link>T4</a><a href="#T13" data-case-link>T13</a><a href="#T18" data-case-link>T18</a></div><div><strong>开关与时间</strong><a href="#T5" data-case-link>T5</a><a href="#T6" data-case-link>T6</a><a href="#T7" data-case-link>T7</a><a href="#T8" data-case-link>T8</a><a href="#T9" data-case-link>T9</a><a href="#T15" data-case-link>T15</a><a href="#T17" data-case-link>T17</a></div><div><strong>可靠性与正常回归</strong><a href="#T10" data-case-link>T10</a><a href="#T11" data-case-link>T11</a><a href="#T12" data-case-link>T12</a><a href="#T14" data-case-link>T14</a><a href="#T16" data-case-link>T16</a></div></div>
<div class="toolbar"><label class="sr-label" for="case-search" hidden>搜索用例</label><input id="case-search" class="search" type="search" placeholder="搜索：欠款、退款、窗口、幂等、T2…" aria-label="搜索用例"><div class="filters" aria-label="按结果筛选"><button data-filter="ALL" aria-pressed="true">全部 18</button><button data-filter="PARTIAL" aria-pressed="false">部分覆盖 @@PARTIAL@@</button><button data-filter="BLOCKED" aria-pressed="false">待补齐 @@BLOCKED@@</button><button data-filter="PASS" aria-pressed="false">完整通过 @@PASS@@</button><button data-filter="FAIL" aria-pressed="false">当前失败 @@FAIL@@</button></div></div>
<div class="matrix-tools"><span id="result-count" aria-live="polite">显示 18 / 18 条</span><span><button id="expand-all">展开当前用例</button><button id="collapse-all">全部收起</button></span></div>
<div id="case-list">@@CASES@@</div><div class="empty" id="empty-state" hidden>当前筛选下没有用例。完整 PASS 目前为 0；已验证的游戏侧子项列在“部分覆盖”中。</div></section>

<section id="runs"><div class="section-heading"><div><span class="section-no">03 / EXECUTION</span><h2>实际执行了什么</h2><p>以下均为独立号 3001137 的 GM 模拟子项，不能当作平台真实购买与退款回调验证。</p></div><span class="pill partial">模拟证据</span></div>
<div class="two-col"><article class="panel"><span class="eyebrow">11-05 / GUARD 1</span><h3>先取得观察与防重证据</h3><p>Guard1 门槛不足只告警放行、窗外模拟订单不计、GM发奖入口防重、退款消费端重复推送及重登水位。该阶段没有证明 Guard2 追回执行。</p></article><article class="panel"><span class="eyebrow">11-06 / GUARD 2</span><h3>再验证实际拦截与资金变化</h3><p>12档门槛拦截；最低档买回补发；余额不足挂欠；足额扣清；退款后再领被拦；重复退款；正常销毁后冷加载。基础金额、返利和测试资金分别记账。</p></article></div>
<div class="callout"><strong>为什么计划里有 825，本轮账里是 10？</strong><p>完整用例设计使用 $99.99、四档返利共825。本轮先用 $0.99 做游戏侧小额模拟：基础到账200，计入累计100；两条不同模拟 stage 各返5，共10。它们来自不同模拟轮次，不是平台真实重复发奖。</p></div>
<div class="table-wrap cash"><table><thead><tr><th>步骤</th><th>GM ID</th><th>有效累计 P</th><th>金砖余额 B</th><th>欠款 D</th><th>记账说明</th></tr></thead><tbody>@@CASH@@</tbody></table></div><p class="note">单位：表内均为金砖/计入值的整数口径；部分GM回包把205显示为2.05。本金扣回与返利追回分开核算。</p>
@@MONEY_LOG@@
<div class="mail-grid">@@MAILS@@</div><p class="source-line">原始邮件解码及服务回执：@@MAIL_LINK@@。TGS接收成功不替代客户端收信、文案显示和附件领取验证。</p>
<div class="callout"><strong>已知工具提示误报，未修改代码。</strong><p>GM模拟可能回复“邮件已发”，实际却被Guard2拦下。消费端先登记阶段，再过闸门；GM回包只看阶段是否登记。依据实际 <code>below threshold(blocked)</code> / <code>mail sent</code> 日志、邮件和资产判断，不能仅信这句回包。</p><p>固定运行版本：<code>PayMeta.OapTopupDeliver.cs:67 / 73 / 237–238</code>。</p></div></section>

<section id="cold"><div class="section-heading"><div><span class="section-no">04 / RECHECK</span><h2>“欠款没落库”如何改判</h2><p>保留原始观察，也保留推翻它的冷加载证据；只采用最新结论。</p></div></div>
<div class="correction"><div class="correction-head"><span class="pill">PASS</span><div><h3>正常重登未出现“已还的债又回来”</h3><p>冷加载子项通过 · 原功能FAIL撤销 · 未修代码，未写Mongo</p></div></div><div class="timeline">
<div class="timeline-row"><time>14:45</time><p><strong>原始差异：</strong>内存欠款0，Mongo中间快照仍5；当时判为疑似持久化失败。</p></div>
<div class="timeline-row"><time>14:52:15</time><p><strong>正常回收：</strong>服务端出现玩家3001137的OnDestroy，随后Mongo已无debtRecycle。</p></div>
<div class="timeline-row"><time>14:53:58</time><p><strong>明确销毁：</strong>手动GM5987 <code>logout true</code>，日志记录保存成功及实体销毁成功；操作前Mongo就已清零。</p></div>
<div class="timeline-row"><time>14:54:50</time><p><strong>真正重登：</strong>原账号通过Robot正常登录，收到ClientPlayer CreateEntity，未沿用旧内存实体。</p></div>
<div class="timeline-row"><time>14:55</time><p><strong>交叉读回：</strong>GM5988欠款0、金砖0；Mongo同样欠款0。正常冷加载判PASS。</p></div></div><div class="correction-foot">判据是“实体销毁 → 真实登录 → GM与Mongo一致”，不是“某一张在线玩家Mongo快照”。此前空Meta丢写只是未验证推断，不能继续当作已坐实根因。异常中断恢复未测。</div></div>
<div class="code-chain"><span>正常保存链：<code>BasicMeta.Gm.cs:212</code> → <code>ServerPlayer.TrySaveAndDestroyAsync</code> → <code>SaveEntityAsync(ID, true, AT_LEAST_ONCE)</code> → 删除实体 → 重新加载。</span></div>
@@COLD_LOG@@
<div class="source-line">冷加载前、销毁后、登录后的GM与Mongo快照：@@COLD_LINK@@</div></section>

<section id="environment"><div class="section-heading"><div><span class="section-no">05 / ENVIRONMENT</span><h2>环境、12 档配置与回退</h2><p>使用“改配置＋构建部署”路径。TmpCfg / Door 入口排查已停止；未执行改钟，不占用共享Unity。</p></div></div>
<div class="panel"><h3>仅510 / 511部署测试镜像</h3><dl class="meta-list"><dt>测试分支</dt><dd><code>test-oap-guard2-window-20261106</code></dd><dt>实际运行</dt><dd><code>1e5d311a9d3cf84b6639e0cfd93aea64f871f442</code></dd><dt>构建 / 部署</dt><dd>build 402580 · deploy 269398 / 269399 · 本地ExportTable exit0</dd><dt>测试窗口</dt><dd>UTC <strong>[2026-11-04 00:00:00, 2026-12-13 00:00:00)</strong>，结束不包含</dd><dt>配置范围</dt><dd>12档Guard改为2、起止时间改宽窗。Key / Threshold / Content保持原值；只同步该表bytes及MD5对应一行。</dd><dt>保持不动</dt><dd>Center73 / 500 / 2370，未执行服务器改钟。</dd><dt>当前状态</dt><dd>保持Guard2与宽窗；平台活动2启用同一宽窗，未恢复原值。</dd></dl></div>
<div class="table-wrap config-table"><table><thead><tr><th>reward_code</th><th>Threshold</th><th>Content / Reward组</th><th>Guard</th><th>共同窗口 · UTC</th></tr></thead><tbody>@@CONFIG@@</tbody></table></div><p class="note">运行时读回：12档均有效且执行blocked；状态GM遍历有效配置去重后只输出目标共同周期。此处是行为/状态读回，没有冒称取得原始 !dump。</p>
@@GUARD_LOG@@
<details class="evidence-panel deploy-table"><summary>部署后各服原始状态</summary><div class="table-wrap"><table><thead><tr><th>服务</th><th>状态</th><th>实际Tag</th><th>最后部署 · UTC+8</th></tr></thead><tbody>@@DEPLOY@@</tbody></table></div><p class="source-line">前后快照：@@DEPLOY_LINK@@</p></details>
<details class="evidence-panel"><summary>回退命令 · 仅510 / 511，不带Center</summary><pre>python -X utf8 C:\Users\linkang\.agents\skills\test-env-prepare-x3\scripts\deploy_beta.py --server 510 --tag 2921d4a8ddd9c222d1bdf4c7f951f4a0a8c12b0a --center no</pre><p class="source-line">回退点是本次部署前实际运行SHA2921。更早的29e40fd仅作前次历史备份，不混作本轮回退点。</p></details></section>

<section id="next"><div class="section-heading"><div><span class="section-no">06 / REAL PAYMENT</span><h2>真实购买与退款核对</h2><p>@@REAL_VERDICT@@</p></div></div>
<div class="role-card"><div><span class="eyebrow">BETA 510 / 活动 2</span><strong class="role-id">@@ROLE_ID@@</strong><p>昵称：<strong>@@ROLE_NAME@@</strong></p></div><div class="role-facts"><span>有效累计 @@REAL_VALUE@@ · 退款单 @@REAL_REFUNDS@@</span><span>实际金砖 @@REAL_GOLD@@ · 欠款 0</span><span>已领100与500门槛档</span></div></div>
<div class="panel"><h3>下一步</h3><p>@@REAL_NEXT@@</p><p>当前基线为累计600、金砖755。返利追回与普通本金回收分开判定。</p></div><p class="source-line">@@REAL_LINK@@ · @@ROLE_LINK@@。此页为台账快照，不实时连接游戏服。</p></section>

<section id="sources"><div class="section-heading"><div><span class="section-no">07 / EVIDENCE INDEX</span><h2>原始记录与证据入口</h2><p>报告不连接后台、不执行GM或退款。主要判断与关键节选已内嵌，复制此HTML仍可阅读；完整原始日志保留在归档目录。</p></div></div>
<div class="source-grid"><article class="panel"><h4>现役口径</h4>@@PRIMARY_LINKS@@</article><article class="panel"><h4>执行证据</h4>@@RAW_LINKS@@</article></div>
<details class="evidence-panel"><summary>内嵌数据快照 · 18条用例与判据</summary><pre id="embedded-data">@@SNAPSHOT@@</pre></details>
<footer class="footnote"><span>台账截至 @@ASOF@@ · 生成 @@GENERATED@@ · UTC+8</span><span>X3 / OAP BLACK FRIDAY · 2026</span></footer></section>
</main></div>
<script>
(()=>{'use strict';const cards=[...document.querySelectorAll('.case')],search=document.querySelector('#case-search'),buttons=[...document.querySelectorAll('[data-filter]')],counter=document.querySelector('#result-count'),empty=document.querySelector('#empty-state');let active='ALL';const normalize=s=>s.normalize('NFKC').toLowerCase().trim();function refresh(){const q=normalize(search.value);let n=0;cards.forEach(card=>{const visible=(active==='ALL'||card.dataset.status===active)&&(!q||normalize(card.textContent).includes(q));card.hidden=!visible;if(visible)n++});counter.textContent=`显示 ${n} / ${cards.length} 条`;empty.hidden=n!==0;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter===active)))}buttons.forEach(b=>b.addEventListener('click',()=>{active=b.dataset.filter;refresh()}));search.addEventListener('input',refresh);document.querySelector('#expand-all').addEventListener('click',()=>cards.filter(c=>!c.hidden).forEach(c=>c.open=true));document.querySelector('#collapse-all').addEventListener('click',()=>cards.forEach(c=>c.open=false));document.querySelectorAll('[data-case-link]').forEach(a=>a.addEventListener('click',()=>{active='ALL';search.value='';refresh();const card=document.querySelector(a.getAttribute('href'));card.open=true}));let saved;window.addEventListener('beforeprint',()=>{saved={filter:active,query:search.value,open:cards.map(c=>c.open)};active='ALL';search.value='';refresh();cards.forEach(c=>c.open=true)});window.addEventListener('afterprint',()=>{if(!saved)return;active=saved.filter;search.value=saved.query;cards.forEach((c,i)=>c.open=saved.open[i]);refresh()});document.querySelector('#print-report').addEventListener('click',()=>window.print());refresh()})();
</script></body></html>'''

values = {
    'REAL_VERDICT': esc(ledger['real_purchase_16657']['latest_verdict_text']),
    'REAL_NEXT': esc(ledger['real_purchase_16657']['next_action_text']),
    'REAL_VALUE': str(ledger['real_purchase_16657']['effective_value']),
    'REAL_GOLD': str(ledger['real_purchase_16657']['gold']),
    'REAL_REFUNDS': str(ledger['real_purchase_16657']['refund_order_count_game']),
    'REAL_LINK': link('真实部分退款复查_20261109.md'),
    'ASOF': asof, 'GENERATED': generated, **{k: f'{v:02d}' for k, v in counts.items()},
    'CASES': '\n'.join(cards), 'CASH': cash_table, 'CONFIG': config_rows, 'DEPLOY': deploy_rows,
    'MONEY_LOG': money_log, 'GUARD_LOG': guard_log, 'COLD_LOG': cold_log, 'MAILS': mail_html,
    'ROLE_ID': esc(role['player_id']), 'ROLE_NAME': esc(role['nickname']),
    'MAIL_LINK': link('execution_20261106/mail_recovery_checks.json'),
    'COLD_LINK': link('execution_20261106/cold_reload_1451/'),
    'DEPLOY_LINK': link('execution_20261106/deployment_before.json', '部署前') + ' / ' + link('execution_20261106/deployment_after.json', '部署后'),
    'ROLE_LINK': link('execution_20261106/normal_sdk_role_recovery/purchase_role.json'),
    'PRIMARY_LINKS': ''.join(link(x) for x in ('README.md', 'test_results.json', '测试用例与判据.md', '冷加载复验与真人测试号_20261106.md', '接续_20261106_配置部署.md', '后台活动2_修改记录.md')),
    'RAW_LINKS': ''.join(link(x) for x in ('execution_20261109/', 'execution_20261106/', 'execution_20261106/runtime_guard_probe/', 'execution_20261106/cold_reload_1451/', 'execution_20261106/clean_role_1451/', 'execution_1137/', 'execution_1053/')),
    'SNAPSHOT': esc(json.dumps(snapshot, ensure_ascii=False, indent=2)),
}
rendered = re.sub(r'@@([A-Z_]+)@@', lambda m: values[m[1]], template)
if role.get('web_login_status') == 'ERROR_10102':
    warning = '<div class="callout"><strong>真人测试准备受阻：3001138 网页登录报 10102，当前不可付款。</strong><p>该号仅通过压测Robot创建游戏角色，未验证正常TGS平台登记；先前“可购买”的结论已撤回。等待正常SDK建出的空白平台角色，并确认OAP识别后再购买。</p></div>'
    rendered = rendered.replace('<div class="metrics">', warning + '<div class="metrics">', 1)
    rendered = rendered.replace('真人已报购买，正在核对到账', '真人测试号已撤回，待正常平台建号')
    rendered = rendered.replace('· 用户真人沙盒购买 $0.99', '· 网页登录10102，当前不可用于真人购买')
    rendered = rendered.replace('新号不做GM模拟购买/发奖', '网页登录10102 · 已暂停使用')
    rendered = rendered.replace('真实购买及离线到账已验证：订单1、有效累计100、实际金砖200，不重复购买。', '待正常SDK/已登记平台角色确认可登录OAP后，再安排用户买$0.99。')
    rendered = rendered.replace('Mongo与GM5989只读验证，当前待真人测试。', 'Mongo与GM5989仅证明游戏数据存在；实际网页登录10102，平台可用性未验证，该号已撤回。')
    rendered = rendered.replace('新号证明：', '已撤回角色的游戏侧零水位证明：')
    screenshot = EX / 'web_login_10102/user_error_10102.png'
    if screenshot.exists():
        import base64
        image_data = base64.b64encode(screenshot.read_bytes()).decode('ascii')
        figure = '<figure style="margin:18px 0;padding:18px;border:1px solid #dce2e5;background:white;border-radius:5px"><img style="display:block;width:100%;max-width:815px;height:auto" src="data:image/png;base64,' + image_data + '" alt="用户使用角色3001138及正确昵称网页登录，页面返回Error code10102"><figcaption style="font-size:12px;color:#61717d;margin-top:12px">用户实际报错截图。不能把游戏Mongo有角色、零领取直接等同于网页平台可登录。</figcaption></figure>'
        rendered = rendered.replace('<div class="next-grid">', figure + '<div class="next-grid">', 1)
assert not re.search(r'@@[A-Z_]+@@', rendered)
assert all(src.startswith('data:image/') for src in re.findall(r'<img[^>]+src="([^"]+)"', rendered))
assert 'https://fonts.' not in rendered
OUTPUT.write_text(rendered, encoding='utf-8')
print(json.dumps({'output': str(OUTPUT), 'bytes': OUTPUT.stat().st_size, 'cases': len(cases), 'counts': counts, 'asof': asof}, ensure_ascii=False))
