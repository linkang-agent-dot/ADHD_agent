"""Claim only root417, whose existing sorters use multiple original nonempty layers."""
import sys
from pathlib import Path
p=Path(__file__).with_name('ss_visibility_claim_plan_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig')
old='if sorters and (len(layers)!=1 or not next(iter(layers))):continue';assert s.count(old)==1;s=s.replace(old,"if not sorters or len(layers)<2 or any(not layer for layer in layers):continue")
old='sorter_layer=next(iter(layers)) if layers else None';assert s.count(old)==1;s=s.replace(old,'sorter_layer=None,sorter_layers=sorted(layers)')
old="claim=A/('认领_前段Visibility_'+args.revision+'.json')";assert s.count(old)==1;s=s.replace(old,"assert ids==['29200417']\n"+old)
sys.argv.extend(['--count','1','--family','sorting']);exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
