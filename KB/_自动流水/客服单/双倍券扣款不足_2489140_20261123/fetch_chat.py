import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import investigate as I
p=json.loads((I.ROOT/'jira-player-search.json').read_text(encoding='utf-8'))
for issue in p['issues']:
 if issue['key']=='AI-45224': print(json.dumps(issue,ensure_ascii=False,indent=2))
d=I.ark('/ticket-chat/ticket-message-all?ticketId=6b0345f086e2a55ed2615137');I.save('aics-chat',d)
print('CHAT',json.dumps(d,ensure_ascii=False,indent=2)[:40000])
