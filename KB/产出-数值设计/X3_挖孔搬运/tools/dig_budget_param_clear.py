# -*- coding: utf-8 -*-
"""打通 100 关的成本 + 几档预算的推进/ROI。环境变量同 dig_budget_param.py。用法: python dig_budget_param_clear.py [预算...]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dig_budget_param as B
lo,hi=200,4000
while hi-lo>2:
    m=(lo+hi)/2
    if B.run(m,verbose=False)['lvl']>=100: hi=m
    else: lo=m
r=B.run(hi,verbose=False)
print(f"CLEAR100 ${r['spent']:.0f} shovels {r['sh']:.0f} (rech+daily {r['rech_sh']:.0f}) ROI {r['gem']/1000/r['spent']:.2f}x")
for b in [float(x) for x in sys.argv[1:]] or [1000,2000]:
    r=B.run(b,verbose=False); print(f"${b:.0f}: shovels {r['sh']:.0f} lvl {r['lvl']} eff {r['paid']/r['spent']:.2f}/$ ROI {r['gem']/1000/r['spent']:.2f}x")
