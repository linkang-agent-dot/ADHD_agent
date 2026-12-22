"""Collect small original/attributed skin pictures; never generate lookalike art."""
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from PIL import Image

CACHE=Path(r'D:\gamelab_cache\art_inventory_20261117')
OUT=CACHE/'skin_images'
OUT.mkdir(exist_ok=True)
records={}


def fetch(key,url,filename,label,source,binding):
    path=OUT/filename
    if not path.exists():
        r=subprocess.run(['curl.exe','-fsSL','--ssl-revoke-best-effort','--connect-timeout','20','--max-time','90','-o',str(path),url],capture_output=True,encoding='utf-8',errors='replace')
        assert r.returncode==0,{'url':url,'error':r.stderr}
    with Image.open(path) as im:
        size=im.size
        im.verify()
    records[key]={'path':str(path),'label':label,'source_url':source,'image_url':url,'binding':binding,'width':size[0],'height':size[1]}


# These image URLs were returned by image search, not constructed from filenames.
for key,url,filename in [
 ('WOS-SKIN-6000080','https://img.altema.jp/whiteoutsurvival/uploads/2024/08/2024y08m15d_1102281453.jpg','wos_bunny_castle.jpg'),
 ('WOS-SKIN-6000170','https://img.altema.jp/whiteoutsurvival/uploads/2024/08/2024y08m15d_1102216549.jpg','wos_gingerbread.jpg'),
 ('WOS-SKIN-6000230','https://img.altema.jp/whiteoutsurvival/uploads/2024/08/2024y08m15d_1102239267.jpg','wos_egg_workshop.jpg')]:
    fetch(key,url,filename,'外观参考图','https://altema.jp/whiteoutsurvival/toshinosousyoku','原图为图鉴实机截图；名称对应，非同版模型文件')

gallery='https://whiteout-survival.gamerdex.app/wiki/skins'
soup=BeautifulSoup((CACHE/'wos_public_skin_gallery.html').read_text(encoding='utf-8'),'html.parser')
for key,name in [('WOS-SKIN-6030090','Bunny Special Forces'),('WOS-SKIN-6030150','Nightmare Jack-o-Mobile'),
                 ('WOS-SKIN-6030330','Santa’s Reindeer'),('WOS-SKIN-6030450','Hymn of the Aurora'),
                 ('WOS-SKIN-6000530','Spring Watcher')]:
    row=next(r for r in soup.select('tr') if r.select_one('td') and r.select_one('td').get_text(' ',strip=True)==name)
    image=row.select_one('img')
    assert image and image.get('src')
    url=urljoin(gallery,image['src'])
    fetch(key,url,key.lower()+'.png','外观参考图',gallery,'公开皮肤图鉴名称对应；图片不作为付费/同版资源证据')

fetch('WOS-SKIN-6000310','https://theriagames.com/wp-content/uploads/2024/12/Christmas_City-Skin.png',
      'wos_crystal_tree.png','实机参考图','https://theriagames.com/guide/whiteout-survival-christmas-festival-guide/','原攻略明确配图名Crystal Christmas Tree；不据攻略改写本库投放链')

pns=json.loads((CACHE/'pns_itemicon5_images.json').read_text(encoding='utf-8'))
entry=next(r for r in pns['items'] if r['name']=='ico_chengbao93.png')
reader=Path(__file__).with_name('gamelab_ui_read.py')
path=OUT/'ico_chengbao93.png'
if not path.exists():
    subprocess.run([sys.executable,'-X','utf8',str(reader),'download','--url',entry['url'],'--out',str(path)],check=True,capture_output=True)
with Image.open(path) as im:
    size=im.size
    im.verify()
records['PNS-ITEM-30102767']={'path':str(path),'label':'原道具图标','source_url':'https://gamelab.tap4fun.com'+entry['url'],
    'image_url':'https://gamelab.tap4fun.com'+entry['url'],'binding':'item.icon=ico_chengbao93，原图集Sprite名精确匹配','width':size[0],'height':size[1]}
(CACHE/'skin_image_sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'images':len(records),'keys':list(records),'missing':'P&S圣诞鹿车原图标仍待定位'},ensure_ascii=False))
