import csv,io
from snapshot import Snapshot
s=Snapshot('df');r=csv.reader(io.StringIO(s.text('gdconfig/tsv/i18n/Text__Text.tsv'),newline=''),delimiter='\t')
for row in r:
 if row and row[0]=='TXT_FishingRules_Sep':print([(i,repr(v)) for i,v in enumerate(row[:20])])
s.close()
