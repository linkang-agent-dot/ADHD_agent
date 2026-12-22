"""把已确认卡面、回忆制作稿和皮肤返修对照放在同一个离线页。"""
from pathlib import Path
from PIL import Image
import base64,io,html,json,shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
def picture(path):
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);im=bg.convert('RGB')
    im.thumbnail((900,1400));buf=io.BytesIO();im.save(buf,'WEBP',quality=88)
    return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()

def panel(path,title,caption):
    return '<figure><h3>'+html.escape(title)+'</h3><img alt="'+html.escape(title)+'" src="'+picture(path)+'"><figcaption>'+html.escape(caption)+'</figcaption></figure>'

def main():
    cards=ROOT/'FINAL_静态卡面/客户端'
    memory=ROOT/'制作候选_回忆CG'
    concept=ROOT/'概念稿'
    body='<h1>钓鱼大师·阿米娜｜制作进度与新稿</h1><p class="lead">双静态卡面已确认；两张回忆CG已出制作稿；英雄皮肤脸型仍待修定。</p><nav><a href="#cards">已确认双卡</a><a href="#memory">回忆CG与剧情</a><a href="#skin">皮肤原图对照</a></nav>'
    body+='<section id="cards"><h2>已确认：双静态卡面</h2><p>沿用你选定的两张图，不重画。已整理1360×2048母版和680×1024客户端图，等比缩小、无裁切。</p><div class="grid two">'
    body+=panel(cards/'amina_fishing_face1.png','卡面一 · 巧手拟饵 · 已确认','日间工坊，阿米娜展示拟饵。')
    body+=panel(cards/'amina_fishing_face2.png','卡面二 · 晚潮试钓 · 已确认','夕阳船尾，沿已确认的服装和持竿姿势。')+'</div></section>'
    body+='<section id="memory"><h2>新稿：两张独立回忆CG</h2><p>这两张尚待你审。按剧情单独换镜头、换动作；工程候选576×1024，两段各8个对白节点已备好。</p><div class="grid two">'
    body+=panel(memory/'amina_fishing_memory1.png','回忆一 · 第一枚浮漂','清晨码头，她把用了多年的旧浮漂系上你的鱼线，教你认水、也把回港的路交给你。')
    body+=panel(memory/'amina_fishing_memory2.png','回忆二 · 同船而归','收竿后她递来备用外套，邀你并肩等港灯亮起；旧浮漂与今天的收获把两段故事串起。')+'</div>'
    md=(ROOT/'接入交付/两段回忆文案_制作稿.md').read_text('utf-8')
    import markdown
    body+='<details><summary>展开两段回忆完整文案</summary>'+markdown.markdown(md)+'</details></section>'
    body+='<section id="skin"><h2>英雄皮肤：原图与返修对照</h2><p>皮肤尚未确认。R2保住了服装与全身构图，但原角色脸型和画风对齐仍不足；两张都保留作对照，不标为定稿。</p><div class="grid four">'
    body+=panel(ROOT/'refs/Amina_original.png','原阿米娜','原角色身份与游戏画风参考。')
    body+=panel(concept/'01_英雄皮肤_钓鱼大师_概念.png','皮肤R1','此前你提出“有点奇怪”的版本。')
    body+=panel(concept/'07_英雄皮肤_R2_原角色脸型对齐.png','皮肤R2 · 候选1','强化眉眼与微笑；仍有偏写实高光。')
    body+=panel(concept/'07_英雄皮肤_R2_原角色脸型对齐_候选2.png','皮肤R2 · 候选2','绘制感更强；仍有脸型、头身比例偏移。')+'</div></section>'
    body+='<section><h2>当前交付与接入</h2><p>已确认卡面在FINAL_静态卡面；回忆图和16节点文案在制作候选_回忆CG与接入交付。配置映射沿卡97的双卡面、2级回忆一、3级卡面二、4级回忆二结构准备；真实ID和DK由代码窗口接入时统一分配。礼包、兑换价格、门槛仍为数值建议，不因本次确认美术自动定稿。</p><p>本轮未改共享主仓、未占用共享Unity，未宣称游戏内已生效。当前模板没有5/6级动态权益，本轮沿静态双面＋双回忆推进。</p></section>'
    css='''*{box-sizing:border-box}body{margin:0;background:#edf1f1;color:#203841;font:17px/1.75 "Microsoft YaHei",sans-serif}main{max-width:1260px;background:white;margin:auto;padding:30px 38px}h1{font-size:30px;border-bottom:3px solid #b28a4c;padding-bottom:20px}h2{font-size:25px;color:#125b68;margin-top:42px}h3{font-size:17px;margin:0;padding:12px 14px;background:#eaf1f2}.lead{font-size:18px}nav{display:flex;gap:12px;flex-wrap:wrap}nav a{padding:9px 16px;background:#155c69;color:white;text-decoration:none;border-radius:5px}.grid{display:grid;gap:18px}.two{grid-template-columns:repeat(2,minmax(0,1fr))}.four{grid-template-columns:repeat(4,minmax(0,1fr))}figure{margin:0;background:#f7f9f9;border:1px solid #d4dfe1;border-radius:6px;overflow:hidden}img{display:block;width:100%;height:650px;object-fit:contain;background:white}.four img{height:460px}figcaption{padding:12px 14px;font-size:15px}details{margin-top:24px;background:#f5f8f8;padding:16px}summary{cursor:pointer;font-weight:bold}section{scroll-margin-top:15px}@media(max-width:700px){main{padding:18px 13px}h1{font-size:24px}h2{font-size:22px}.grid{gap:8px}.four{grid-template-columns:repeat(2,minmax(0,1fr))}h3{font-size:15px;padding:9px 8px}img{height:340px}.four img{height:350px}figcaption{font-size:14px;padding:10px 8px}}'''
    final=ROOT/'钓鱼大师_制作进度与素材预览.html'
    final.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>阿米娜制作进度与新稿</title><style>'+css+'</style><main>'+body+'</main></html>',encoding='utf-8')
    check=ROOT/'制作验证';check.mkdir(exist_ok=True)
    isolated=check/'单文件隔离预览.html';shutil.copy2(final,isolated)
    report={'file':str(final),'checks':[],'screenshots':[]}
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':1100})
        external=[];errors=[]
        page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        for n,path in [('final',final),('isolated',isolated)]:
            page.goto(path.as_uri(),wait_until='load')
            report['checks'].append({'name':n+'8图内嵌且载入','passed':page.locator('img').count()==8 and page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/")&&x.complete&&x.naturalWidth>0)')})
        page.goto(final.as_uri(),wait_until='load')
        for section in ['cards','memory','skin']:
            page.locator('#'+section).scroll_into_view_if_needed();dst=check/(section+'.png');page.screenshot(path=str(dst));report['screenshots'].append(str(dst))
        report['checks'].append({'name':'desktop无横向溢出','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
        page.set_viewport_size({'width':390,'height':1000});page.evaluate('scrollTo(0,0)');page.screenshot(path=str(check/'mobile.png'))
        report['checks'].append({'name':'mobile无横向溢出','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
        report['checks'].append({'name':'离线无外链及页面错误','passed':not external and not errors})
        browser.close()
    report['passed']=all(x['passed'] for x in report['checks'])
    (check/'制作预览_渲染结果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'path':str(final),'passed':report['passed'],'bytes':final.stat().st_size},ensure_ascii=False))
    assert report['passed'],report

if __name__=='__main__':main()
