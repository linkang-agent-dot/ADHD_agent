from pathlib import Path
import re,shutil,json,hashlib
from PIL import Image

r=Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
src=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\双倍礼包专页_20261109\Claude专区优化_v2\_assets\coupon_x2.png')
key='DK_icon_global_GiftCoupon_x2';guid='ed9cb5b075874740a3128d3740000200'
asset=r/'client/Assets/Res/UI/Texture/GiftCoupon/icon_global_GiftCoupon_x2.png'
asset.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(src,asset)
folder=asset.parent.with_suffix('.meta')
if not folder.exists():folder.write_text('fileFormatVersion: 2\nguid: 37400100df114c14a5bd52f39e941c00\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n',encoding='utf-8')
meta=(r/'client/Assets/Res/UI/Texture/Recharge/TokenPayWeb/img_token_web_bonus.png.meta').read_text(encoding='utf-8')
meta=re.sub(r'^guid: .+$','guid: '+guid,meta,flags=re.M)
meta=re.sub(r'maxTextureSize: \d+','maxTextureSize: 512',meta)
asset.with_suffix('.png.meta').write_text(meta,encoding='utf-8')
display=r/'client/Assets/Editor/Config/DisplayKey/Display_Item.asset'
t=display.read_text(encoding='utf-8')
if 'key: icon_global_GiftCoupon_x2\n' not in t:
    t+='  - key: icon_global_GiftCoupon_x2\n    type: Item\n    desc: 礼包双倍券蓝金图标\n    guid: '+guid+'\n    exportCode: 1\n'
    display.write_text(t,encoding='utf-8')
path=r/'client/Assets/Res/Config/DisplayKey/Path_Item.asset';t=path.read_text(encoding='utf-8')
if '    - '+key+'\n' not in t:
    t=t.replace('    values:\n','    - '+key+'\n    values:\n',1)
    t+='    - key: '+key+'\n      objPath: '+asset.relative_to(r/'client').as_posix()+'\n'
    path.write_text(t,encoding='utf-8')
code=r/'client/Assets/Scripts/Config/DisplayKeyConfig.cs';t=code.read_text(encoding='utf-8')
if 'const string '+key+' ' not in t:
    t=t.replace('    public class DisplayKeyConfig\n    {','    public class DisplayKeyConfig\n    {\n        public const string '+key+' = "'+key+'";',1)
    code.write_text(t,encoding='utf-8')
table=r/'client/Assets/Editor/Config/tableResInfo.txt';t=table.read_text(encoding='utf-8')
if key not in t.splitlines():table.write_text(t.rstrip('\n')+'\n'+key+'\n',encoding='utf-8')
i=Image.open(asset);a=i.getchannel('A');h=a.histogram()
receipt=dict(key=key,guid=guid,path=str(asset),source=str(src),size=i.size,alpha_zero=h[0],source_equal=asset.read_bytes()==src.read_bytes(),sha256=hashlib.sha256(asset.read_bytes()).hexdigest(),runtime_passed=False)
(Path(__file__).parent/'coupon_resource.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
