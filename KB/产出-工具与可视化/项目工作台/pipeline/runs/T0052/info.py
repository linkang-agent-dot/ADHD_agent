from base import *
for ref in [br,cfbr]:print(g('log','-1','--oneline',ref))
print(g('diff','--name-only','HEAD','--',*files))
for f in ["CLAUDE.md","client/AGENTS.md","client/CLAUDE.md",".agents/skills/bug-fix/SKILL.md",".agents/skills/verification/SKILL.md","docs/mr-quick-check.md","AIDocs/common-rules/ui-ux-review.md"]:
 try:(d/Path(f).parent.name.replace('.','_') if False else d/('ref-'+f.replace('/','-'))).write_text(g('show','HEAD:'+f),encoding='utf8')
 except:pass
print(g('ls-tree','-r','--name-only','HEAD','client/Assets').count('UICardGetReward.prefab'))
for f in g('ls-tree','-r','--name-only','HEAD','client/Assets').splitlines():
 if f.endswith(('UICardGetReward.prefab','UICardBookRecycleMain.prefab')):(d/Path(f).name).write_text(g('show','HEAD:'+f),encoding='utf8')
print(g('ls-remote','origin','refs/heads/'+br,'refs/heads/'+cfbr))
print(g('fetch','origin','master','dev_festival',br,cfbr))
