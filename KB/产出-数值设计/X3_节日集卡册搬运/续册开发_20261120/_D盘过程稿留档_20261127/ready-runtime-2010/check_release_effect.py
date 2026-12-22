import contextlib,sys
from pathlib import Path
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import x3_mr_effect_check as e
root=Path(__file__).parent
for label,wt,base,head,target in [('df',r'D:\X3Worktrees\cardbook-prestige-20261120','249ce08c39c445031a2a2dfaa70ee9c59b7e136d','2e99c69f7f71b89e23a44f5a667db2839e0c458d','dev_festival'),('master',r'D:\X3Worktrees\cardbook-prestige-master-20261120','1cf97a72aa845e349aafa145af0b258c77c7c5d2','b6cc08d5580a1eada3bc7b3890c3e62527b6d3d7','master')]:
    e.REPO=wt;sys.argv=['x3_mr_effect_check.py','--base',base,'--head',head,'--target',target,'--no-jenkins']
    with (root/(label+'-release-effect.md')).open('w',encoding='utf-8') as f,contextlib.redirect_stdout(f):e.main()
    print(label,'release effect report saved')
