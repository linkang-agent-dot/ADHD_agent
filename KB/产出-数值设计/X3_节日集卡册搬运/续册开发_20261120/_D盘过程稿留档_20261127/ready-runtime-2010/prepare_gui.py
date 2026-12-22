from pathlib import Path
import hashlib,json
root=Path(__file__).parent;parent=root.parent
ins=json.loads((parent/'inspection.json').read_text(encoding='utf-8'))
targets=[str(Path(r'D:\X3Worktrees\cardbook-prestige-20261120')/r['file']) for r in json.loads((parent/'runtime/tested-source-fingerprints.json').read_text(encoding='utf-8'))['ui_sources']]
ins['targets']=targets;ins['references'] += [str(parent/'runtime/tested-source-fingerprints.json'),r'D:\X3PrestigeCarryoverRuntime_20261120\r2-four-resource-row.json']
ins['goal']='Existing exact-source UI, no layout modifications. Verify new confirmation, R2/R3 equal four resource rewards and visible disabled-switch page through live config reload without reconnect.'
(root/'inspection.json').write_text(json.dumps(ins,ensure_ascii=False,indent=2),encoding='utf-8')
p=root/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
m.update(inspection=str(root/'inspection.json'),targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in targets},recording_required=True)
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
