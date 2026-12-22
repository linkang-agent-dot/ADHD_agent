from pathlib import Path
R=Path(__file__).resolve().parent;P=R.parents[1];src=P/'revision-v2'
(src/'fish_quality.css').write_text('/* Quality glow belongs only to the post-catch result popup. */\n.harvestLayer[data-quality="4"] .harvestCard{filter:drop-shadow(0 0 9px var(--harvest-halo))}\n',encoding='utf-8')
module=src/'quality_modules.py';s=module.read_text(encoding='utf-8');assert s.count('def add_quality_modules(')==1
s=s.split('def add_quality_modules(')[0]
s=s.replace('import base64,io,json,sys','import json').replace('from PIL import Image,ImageDraw,ImageFont,ImageOps','from PIL import Image,ImageDraw,ImageOps')
s=s.replace('def colorize(im,q,caption=False):','def colorize(im,q):').replace('    if caption:luminance=luminance.point(lambda v:round(255*(v/255)**2.3))\n','')
module.write_text(s,encoding='utf-8')
path=src/'reward.js';s=path.read_text(encoding='utf-8');old='class="harvestLayer" data-action="rewardclose"';new='class="harvestLayer" data-quality="${expected.quality}" style="--harvest-halo:${fishQuality(expected.quality).halo}" data-action="rewardclose"';assert s.count(old)==1;s=s.replace(old,new);path.write_text(s,encoding='utf-8')
print('Kept result-only palette/title/card/list/glow; removed every non-result quality override')
