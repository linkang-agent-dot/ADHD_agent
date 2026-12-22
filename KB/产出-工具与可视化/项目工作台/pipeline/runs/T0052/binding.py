from base import *
src=g('show','HEAD:client/Assets/Scripts/UI/Gen/Auto_UICardGetReward.cs')
print(*[x for x in src.splitlines() if 'Title' in x or 'prefab' in x],sep='\n')
v=(d/'UICardBookRecycleMain.prefab').read_text(encoding='utf8')
for part in v.split('--- !u!'):
 if 'm_Name: CentreOther' in part or 'value: ItemMid_' in part:
  print(part[:50],*[l.strip() for l in part.splitlines() if re.search('m_TransformParent|m_Name|value: ItemMid|m_Component|component:|Anchor|m_Father',l)],sep='\n')
for f in [f1,f3]:
 for n,l in enumerate((a/f).read_text(encoding='utf8').splitlines(),1):
  if re.search('GetCardTitle|m_TFWTextTitle.text|dataCount =|holyNightBookId',l):print(f,n,l)
for f in [f2,ft]:
 raw=sp.check_output(['git','show',cfbr+':'+f],cwd=a)
 print(f,repr(raw[-10:]),len(raw.splitlines()),len((a/f).read_bytes().splitlines()))
print('book',*[l[:100] for l in (a/'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv').read_text(encoding='utf8').splitlines() if l.startswith('1081003')])
