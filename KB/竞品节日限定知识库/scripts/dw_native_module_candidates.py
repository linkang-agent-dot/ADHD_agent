import csv
from dw_native_fetch import ROOT
rows=list(csv.DictReader((ROOT/'lua/index.csv').open(encoding='utf-8-sig',newline='')))
for word in ['troop','march','WorldCamera','Decoration','Animator','Animation']:
 a=[r['module'] for r in rows if word.lower() in r['module'].lower()];print(word,len(a));print('\n'.join(a[:55]))
