from pathlib import Path
import json,re,subprocess
root=Path(__file__).parent
for name,c in json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts'].items():
    w=Path(c['worktree']);log=(root/name/'group-key.log').read_text(encoding='utf-8')
    paths=re.findall(r'\((gdconfig/tsv/[^)]+)\)',log)
    assert paths
    comparisons=[]
    for rel in paths:
        a=subprocess.check_output(['git','-C',str(w),'rev-parse',c['target']+':'+rel]).decode().strip()
        b=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD:'+rel]).decode().strip()
        assert a==b,rel
        comparisons.append({'table':rel,'target_blob':a,'merged_blob':b,'unchanged':True})
    receipt={'existing_total':int(re.search(r'合计覆盖点: (\d+)',log)[1]),'introduced_by_this_feature':0,'evidence':'Every table reported by global scanner is byte-identical to fixed target; no finding is on Prestige reward/book/group tables. Exit0 alone was not treated as zero findings.','tables':comparisons}
    (root/name/'group-key-baseline.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(name,'existing',receipt['existing_total'],'introduced0; exact target tables',len(comparisons))
