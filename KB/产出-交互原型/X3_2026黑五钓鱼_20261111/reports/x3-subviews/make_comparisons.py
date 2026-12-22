from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
import json
R=Path(__file__).parent;P=R.parents[1];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',25);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'reports/reference-pageant-proto/index.html').as_uri()+'#proto');p.add_style_tag(content='.stage{padding:0;gap:0}.phone{width:720px;height:1280px;border-radius:0;box-shadow:none}.vp{transform:scale(.666666667)!important}#nav,.doc{display:none!important}.stage>*:not(#phone){display:none!important}body{overflow:hidden}');p.wait_for_timeout(750)
 for key in ['rule','short']:
  p.evaluate('(k)=>openPop(k)',key);p.wait_for_timeout(280);p.locator('.phone').first.screenshot(path=str(R/('reference-native-'+key+'.png')));p.evaluate('closePop()')
 p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');p.wait_for_timeout(300);p.screenshot(path=str(R/'after-main.png'));b.close()
def pair(left,right,out,lt,rt,note):
 a=Image.open(left).convert('RGB');b=Image.open(right).convert('RGB');a.thumbnail((720,1280));b.thumbnail((720,1280));im=Image.new('RGB',(1460,1390),'#172027');im.paste(a,((720-a.width)//2,75));im.paste(b,(740+(720-b.width)//2,75));d=ImageDraw.Draw(im);d.text((15,12),lt,font=font,fill='white');d.text((755,12),rt,font=font,fill='white');d.text((15,1358),note,font=small,fill='#dbcdac');im.save(out,quality=93)
index=[]
for name in ['piggy','world','daily','rod','achievement','baitpacks','basket','select','book','record','info','rank-rewards','itemtips','confirm','levelup','worldrecord']:
 right=R/('after-'+name+'.png');ref=R/('reference-native-'+('short'if name in ['rod','achievement','baitpacks']else'rule')+'.png');out=R/('compare-native-'+name+'.jpg');pair(ref,right,out,'X3同类组件 · 已认可的选美参考页','钓鱼大师 · 本轮网页', '左侧是同类组件参照，非钓鱼Unity实机截图；业务/布局来源见 source-index.json。');index.append({'view':name,'path':str(out),'left_kind':'user-approved X3 same-type component reference; not Unity runtime capture'})
 before=R/('before-'+name+'.png')
 if before.exists():pair(before,right,R/('compare-before-after-'+name+'.jpg'),'网页改前','网页改后','同一720×1280视口；X3组件/配置来源见子界面对齐总表。')
pair(R/'before-targets.png',R/'after-main.png',R/'compare-before-after-main.jpg','网页改前','网页改后','目标组/等级采用现行规则；图鉴换 f6 BtnBook 同图同底框，场景锚点沿V7构图。')
(R/'comparison-index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8');print('Wrote',len(index),'honestly labelled native-reference vs web comparisons')
