import json,re
from pathlib import Path
root=Path(__file__).parent
j=json.loads((root/'new-qa-final-uid.json').read_text(encoding='utf-8'))
uid=int(re.search(r'uid=(\d+)',j['result']['data']['result'])[1]);assert uid==32840
(root/'new-qa.json').write_text(json.dumps({'uid':uid,'sid':3080,'source':'actual native create-role and account guard confirmation','original_account_untouched':32693}),encoding='utf-8')
print('Fresh QA saved',uid)
