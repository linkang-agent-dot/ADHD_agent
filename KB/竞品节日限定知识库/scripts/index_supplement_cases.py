"""Inventory report supplements; JSON-only source traces are evidence, never new cases."""
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
research=json.loads((ROOT/'research_status.json').read_text(encoding='utf-8'))
priority=json.loads((ROOT/'evidence/20261116/priority.json').read_text(encoding='utf-8'))
tiers={r['gamelab_dir']:r['priority'] for r in priority['gamelab']}
cases=[]; support=[]; seen=set()
for project,record in research.items():
    main=ROOT/record['report']; validation=json.loads(main.with_name('validation.json').read_text(encoding='utf-8'))
    for entry in validation.get('additional_cases',[]):
        name,_,evidence=entry.partition(' / ')
        if not name.endswith('.md'):
            support.append({'project':project,'descriptor':entry,'role':'supporting evidence, not a standalone seasonal case'})
            continue
        doc=(main.parent/name).resolve()
        assert doc.is_relative_to(ROOT.resolve()) and doc.is_file(),str(doc)
        relative=doc.relative_to(ROOT).as_posix()
        assert relative not in seen,'Duplicate supplement: '+relative
        seen.add(relative)
        cases.append({'project':project,'priority':tiers[project],'document':relative,'evidence_descriptor':evidence,
                      'main_validation':validation['result'],'main_validation_at':validation['at']})
out={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'main_reports':len(research),
     'supplement_cases':len(cases),'by_priority':dict(Counter(r['priority'] for r in cases)),
     'cases':cases,'supporting_descriptors_excluded':support,
     'scope':'inventory of separate Markdown cases declared by main validators; no runtime completion or extra case from JSON-only traces'}
(ROOT/'evidence/20261116/case_inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:out[k] for k in ['at','main_reports','supplement_cases','by_priority']},ensure_ascii=False))
