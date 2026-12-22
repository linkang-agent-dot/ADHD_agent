from base import *
for f in g('ls-tree','-r','--name-only','HEAD','.agents/rules/client').splitlines():
 if f.endswith('.md') and ('unity-' in f or 'agents-entry' in f):
  doc=g('show','HEAD:'+f)
  print(f,' '.join(l for l in doc.splitlines() if re.search('常量|本地化|Text|静态|命名',l))[:135])
for f in g('ls-tree','-r','--name-only','HEAD','client/Assets').splitlines():
 if 'cardgetreward' in f.lower() and f.endswith(('.prefab','.cs')):print(f)
for term in ['lc_minigame_get_collection_card','GetCardBookShopItemShowData','new UICardGetRewardData']:
 print(g('grep','-n','-F',term,'HEAD','--','client/Assets/Scripts')[:1300])
