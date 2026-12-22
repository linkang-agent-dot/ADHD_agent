"""Append-aware scope adapter; reuse official i18n audit rules unchanged."""
import argparse
import importlib.util
import json
import subprocess
from pathlib import Path


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--tsv',type=Path,required=True)
    ap.add_argument('--changed',action='store_true',required=True)
    ap.add_argument('--audit-script',type=Path,required=True)
    ap.add_argument('--target-manifest',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True)
    a=ap.parse_args()
    p=a.tsv.resolve()
    repo=Path(subprocess.check_output(['git','-C',str(p.parent),'rev-parse','--show-toplevel'],text=True).strip())
    diff=subprocess.check_output(['git','-C',str(repo),'diff','--unified=0','HEAD','--',str(p.relative_to(repo))]).decode('utf-8')
    added=[]
    for line in diff.splitlines():
        if line.startswith('+') and not line.startswith('+++'):
            content=line[1:]; key=content.split('\t',1)[0]
            if key.startswith(('TXT_','Text_')): added.append(key)
    assert added,'No changed key rows: do not report empty PASS'
    spec=importlib.util.spec_from_file_location('official_i18n_audit',a.audit_script)
    audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
    rows=audit.load_rows(str(p))
    added_set=set(added)
    scope={i for i,row in enumerate(rows) if row and row[0] in added_set}
    matched={rows[i][0] for i in scope}
    assert matched==added_set,('Changed rows not all parsed',sorted(added_set-matched))
    manifest=json.loads(a.target_manifest.read_text(encoding='utf-8'))
    targets=set(manifest['target_keys'])
    touched={key for i in scope for key in rows[i][0].split('|')}
    assert targets<=touched,('Missing task keys from changed scope',targets-touched)
    findings=audit.audit(rows,scope)
    terms=['紫夜','紫潮','月色','海底探秘','Night Voyage','Purple Tide','Interstellar','星际','星際','Nile','尼罗','尼羅']
    target_scope={i for i in scope if set(rows[i][0].split('|'))&targets}
    residue=audit.residue_scan(rows,target_scope,terms)
    block=sum(len(findings[k]) for k in ('EN_LEAK','CJK_LEAK','EMPTY'))+len(residue)
    report={'tsv':str(p),'source_checker':str(a.audit_script),'scope':'actual git diff HEAD added key-row identities; official audit engine unchanged','changed_key_rows':len(added),'matched_rows':len(scope),'target_keys_checked':len(targets),'findings':findings,'target_residue':residue,'block':block,'official_legacy_changed_scope':'line-count differs: falls back to full table; original failure log retained'}
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
    raise SystemExit(1 if block else 0)


if __name__=='__main__': main()
