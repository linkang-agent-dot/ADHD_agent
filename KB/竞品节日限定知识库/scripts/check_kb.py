"""Check report handover files, saved source paths, nested links and Markdown table columns."""
import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

root=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--join-form-table',action='store_true',help='Remove blank separators between adjacent rows in the single comparison table')
args=ap.parse_args()
if args.join_form_table:
    path=root/'形式对照表.md'
    old=path.read_text(encoding='utf-8')
    new=re.sub(r'(?<=\|)\n\n(?=\|)', '\n',old)
    if new!=old:
        path.write_text(new,encoding='utf-8')
status=json.loads((root/'research_status.json').read_text(encoding='utf-8'))
checks=Counter(); missing=[]; sources=set(); links=0; table_blocks=0; table_issues=[]
for game,info in status.items():
    directory=(root/info['report']).parent
    for name in ['节日限定拆解.md','source_manifest.json','validation.json']:
        if not (directory/name).is_file():
            missing.append([game,name])
    proof={'wos':Path('D:/gamelab_cache/wos/probe_20261116/holiday_module_candidates.json'),
           'last_war':directory/'evidence_chain.json'}.get(game,directory/'probe_evidence.json')
    if not proof.is_file():
        missing.append([game,str(proof)])
    if not (directory/'validation.json').is_file():
        continue
    validation=json.loads((directory/'validation.json').read_text(encoding='utf-8'))
    checks[validation.get('result','UNSPECIFIED')]+=1
    source=json.loads((directory/'source_manifest.json').read_text(encoding='utf-8'))
    for row in source['sources']:
        filename=row.get('file') or row.get('path') or row.get('local_file')
        if not filename:
            continue
        path=Path(filename)
        if not path.is_file():
            missing.append([game,str(path)])
        sources.add(str(path))
for md in root.rglob('*.md'):
    text=md.read_text(encoding='utf-8')
    for target in re.findall(r'\]\(([^)]+)\)',text):
        target=target.strip('<>').split('#')[0]
        if target and not re.match(r'[A-Za-z]+:',target) and not target.startswith('/'):
            if not (md.parent/target).is_file():
                missing.append([str(md.relative_to(root)),target])
            links+=1
    block=[]
    def check_block(block):
        global table_blocks
        if not block:
            return
        table_blocks+=1
        expected=len(re.split(r'(?<!\\)\|',block[0][1]))-2
        if len(block)<2 or not re.match(r'^\|[\s:|\-]+\|$',block[1][1]):
            table_issues.append([str(md.relative_to(root)),block[0][0],'table block has no header separator'])
        for lineno,line in block:
            actual=len(re.split(r'(?<!\\)\|',line))-2
            if actual!=expected:
                table_issues.append([str(md.relative_to(root)),lineno,f'{actual} columns; expected {expected}'])
    for lineno,line in enumerate(text.splitlines(),1):
        if line.startswith('|') and line.endswith('|'):
            block.append((lineno,line))
        else:
            check_block(block); block=[]
    check_block(block)
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS' if not missing and not table_issues else 'FAIL','reports':len(status),'report_checks':dict(checks),'unique_local_sources_checked':len(sources),'relative_links_checked':links,'markdown_table_blocks':table_blocks,'missing':missing,'table_issues':table_issues,'limitation':'structural handover check; mechanics verified by individual game validators'}
(root/'evidence/20261116/handover_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(0 if result['result']=='PASS' else 1)
