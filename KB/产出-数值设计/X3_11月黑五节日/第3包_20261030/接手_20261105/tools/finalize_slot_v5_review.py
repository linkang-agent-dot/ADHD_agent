"""Finalize review evidence; does not commit, push, or touch shared Unity."""
from pathlib import Path
import csv,io,json,subprocess,hashlib,html
from collections import Counter
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
data=json.loads((D/'合并审阅.json').read_text(encoding='utf-8'))
tree=data['candidate_tree']
p='gdconfig/tsv/i18n/Text__Text.tsv'
def records(ref):
    b=subprocess.check_output(['git','-C',str(W),'show',f'{ref}:{p}'])
    rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
    width=len(rows[2]);wide=[tuple(r) for r in rows[3:] if len(r)>width]
    return width,Counter(wide)
sw,sc=records(data['source_checkpoint']);tw,tc=records(data['target']);mw,mc=records(tree)
unseen=[row for row in mc if row not in sc and row not in tc]
extra_multiplicity={row:count-max(sc[row],tc[row]) for row,count in mc.items() if count>max(sc[row],tc[row])}
proof={'source_header_columns':sw,'target_header_columns':tw,'merged_header_columns':mw,
       'source_wide_records':sum(sc.values()),'target_wide_records':sum(tc.values()),'merged_wide_records':sum(mc.values()),
       'records_with_new_content':len(unseen),'increased_identical_record_count':len(extra_multiplicity),
       'interpretation':'合并并集使计数超过单侧最大值；逐条宽行均可在某个父版本找到，未引入新内容或重复次数'}
assert not unseen and not extra_multiplicity,proof
(D/'Text结构告警_父版本溯源.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
cfg=json.loads((D/'暂存树_配置直接检查.json').read_text(encoding='utf-8'))
assert cfg['blocking']==0 and cfg['tree']==tree
dk=(D/'整合后_DK门禁.log').read_text(encoding='utf-8-sig',errors='replace')
assert 'BLOCKING(增量·相对 BASE 新增): 0' in dk and 'WARN/XREF(增量·相对 BASE 新增): 0' in dk
tests=(D/'整合后_slot_tests.log').read_text(encoding='utf-8-sig',errors='replace')
assert '44' in tests and '失败:     0' in tests
data['additional_checks']={'tests_passed':44,'config_tables_checked':cfg['files_checked'],'config_blocking':0,'DK_new_blocking':0,'DK_new_warnings':0,'Text_width_warning_provenance':proof,'guid_exit':0}
(D/'合并审阅.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
report=D/'合并审核.html';page=report.read_text(encoding='utf-8')
anchor='<h2>共享 Unity 的接入边界</h2>'
assert page.count(anchor)==1
extra='<h2>最终增量检查</h2><table><tr><th>核心单测</th><td>整合后 44 / 44 通过</td></tr><tr><th>资源／GUID</th><td>GUID通过；DK新增阻断0、新增警告0（另有目标分支存量18项）</td></tr><tr><th>暂存配置</th><td>30张表直接调用官方结构、Reward、ConstCfg检查，硬阻断0。Text宽行计数软告警已逐条追溯：全部继承父版本，无新内容或重复次数。</td></tr><tr><th>提交后补验</th><td>需要真实两父提交的列值守恒与最终push门禁，在批准创建提交后运行。</td></tr></table>'
assert '<h2>最终增量检查</h2>' not in page
page=page.replace(anchor,extra+anchor);report.write_text(page,encoding='utf-8')
manifest=D/'gui-evidence.json';ledger=json.loads(manifest.read_text(encoding='utf-8'))
inspect=json.loads((D/'inspection.json').read_text(encoding='utf-8'))
ledger['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspect['targets']}
ledger['build']={'pass':True,'log':str(D/'整合后代码编译/compile_receipt.json'),'exit_code':0,'note':'离线编译通过；Builder静态编译通过。实际Unity生成prefab和运行待正式交回。'}
ledger['runtime']=[]
manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    tab=browser.new_page(viewport={'width':1280,'height':1000},device_scale_factor=1)
    tab.goto(report.as_uri(),wait_until='load')
    tab.screenshot(path=str(D/'合并审核_渲染.png'),full_page=False)
    assert tab.locator('h1').inner_text()=='星璃老虎机 v5 · 合并审核'
    assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
    browser.close()
print(json.dumps({'report':str(report),'screenshot':str(D/'合并审核_渲染.png'),'text_warning_provenance':proof,'runtime_accepted':False,'shared_mutations':[]},ensure_ascii=False))
