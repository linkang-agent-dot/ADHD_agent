import sys,csv,io,json
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot
s=Snapshot('audit');r=csv.reader(io.StringIO(s.text('gdconfig/tsv/i18n/Text__Text.tsv'),newline=''),delimiter='\t');out=[]
for row in r:
 if row and (('TXT_Hero_Name_1020' in row[0]) or len(row)>3 and row[3] in ['阿米娜','钓鱼大师','钓鱼活动获取'] or row[0] in ['Text_FishingGame_EVENT_actv_fishing_title','TXT_MemorialCard_Name_100']):out.append(row[:19])
print(json.dumps(out[:9],ensure_ascii=False));s.close()
