from pathlib import Path
from PIL import Image,ImageDraw
import json,cv2
R=Path(__file__).parent;d=json.loads((R/'delivery-summary.json').read_text(encoding='utf-8'));cap=cv2.VideoCapture(d['video'])
def frame(t):
 cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read();assert ok;return Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
c=Image.new('RGB',(960,456*3),'#18232e');draw=ImageDraw.Draw(c)
for j,row in enumerate(d['rows']):
 for k,(label,t) in enumerate([('UI fish',row['fish_start']+.16),('landing +1',row['land']+.08),('reward',row['reward_shown']+.35),('card to basket',row['close']+.16)]):
  im=frame(t);im.save(R/f'cast{j+1}-video-{k}.png');c.paste(im.resize((240,426)),(k*240,j*456+30));draw.text((k*240+5,j*456+5),f"cast{j+1} {label} {t:.2f}s",fill='white')
c.save(R/'weather-flow-contact.jpg',quality=94)
after=frame(d['rows'][2]['fish_start']+.16);before=Image.open(R/'before-flight-weather.png').convert('RGB');compare=Image.new('RGB',(720,676),'#18232e');draw=ImageDraw.Draw(compare)
for i,im in enumerate([before,after]):
 compare.paste(im.resize((360,640)),(360*i,36));draw.text((360*i+6,8),['BEFORE: old live weather','AFTER: new actual legend flight'][i],fill='white')
compare.save(R/'before-after-flight.jpg',quality=94);cap.release()
print('Extracted real video flight / +1 / approved rewards / card close, all three casts')
