import sys,json,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import log_query as L, investigate as I
chat=json.loads((I.ROOT/'aics-chat.json').read_text(encoding='utf-8'))
for m in chat['data']:
 if m['sender']=='PLAYER':print(datetime.datetime.fromtimestamp(m['createdAt']/1000,datetime.timezone(datetime.timedelta(hours=8))).isoformat(),m['content'],'files=',m['files'])
L.run('app_pay_0330_0400','2026-11-22T19:30:00Z','2026-11-22T20:00:00Z','{env="prod",type="app/v1",serverid="2590"} |= "2489140" |~ "GiftCoupon|BuyGift|Pay|Charge|LoginReq"',500)
I.basic()
