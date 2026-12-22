"""Build a portable sea-skin comparison from the archived original/candidate set.

All images and compact video previews are embedded; rejected candidates stay visible.
The report never labels source/codec checks as runtime or user visual acceptance.
"""
from pathlib import Path
import sys, json, subprocess, io, base64, html
from PIL import Image

ROOT = Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016')
PACK = ROOT/'普通紫色_高级橙色_20261030'/'传奇全套_20261102'
WT = Path(r'C:\x3p-wt-bf-week3-gifts-20261030')
OUT = PACK/'传奇全套_旧新对照.html'
sys.path.insert(0, r'C:\Users\linkang\.agents\skills\x3-feature-test\scripts')
from make_html_report import data_uri


def image_uri(path):
    im = Image.open(path).convert('RGBA')
    im.thumbnail((1000, 1536), Image.Resampling.LANCZOS)
    buf = io.BytesIO(); im.save(buf, format='WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


def frame(src, dst, t):
    if not dst.exists():
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(src),
                        '-frames:v','1',str(dst)], check=True)
    return image_uri(dst)


def video(src, name):
    d=PACK/'report_previews'; d.mkdir(exist_ok=True)
    p=d/(name+'.mp4')
    if not p.exists():
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-map','0:v:0',
                        '-an','-vf','scale=400:-2','-c:v','libx264','-pix_fmt','yuv420p',
                        '-crf','27','-movflags','+faststart',str(p)], check=True)
    return 'data:video/mp4;base64,'+base64.b64encode(p.read_bytes()).decode()


def main():
    payload={}; sections=[]
    retry_file=PACK/'video_3_retry_SE'/'main_verdict.json'
    retry=json.loads(retry_file.read_text(encoding='utf-8')) if retry_file.exists() else None
    rows=[(1,'人形待机','v5已定稿 · 已独立接入',False),
          (0,'兽形待机','强化候选 · 已接WIP',False),
          (2,'激活演出','强化候选 · 已接WIP',False),
          (3,'兽形升级','退回候选 · 开场显隐偏移，未接入',True),
          (4,'人形升级','强化候选 · 已接WIP',False)]
    for n,title,status,rejected in rows:
        old=ROOT/'视频_v1'/f'siren_gold_tiamat_coronation_{n}.mp4'
        new=(WT/'client/Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_idle_v5.mp4'
             if n==1 else PACK/f'video_{n}'/f'siren_gold_tiamat_coronation_{n}_enhanced.mp4')
        if n==3 and retry:
            new=Path(retry['review_video'])
            status=retry['disposition']
        panes=[]
        for side,src,label in [('old',old,'旧资源'),('new',new,'新资源'+('（未接入）' if rejected else ''))]:
            key=f'v{n}_{side}'
            if n==3 and retry and side=='new':
                key+='_retry2'
                label='第二次候选（未接入）'
            info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(src)],encoding='utf-8'))
            stream=next(s for s in info['streams'] if s['codec_type']=='video'); dur=float(stream['duration'])
            payload[key]=[frame(src,PACK/f'report_{key}_{i}.png',t) for i,t in enumerate([0,dur/2,dur-.1])]
            panes.append(f'<div class="pane"><h3>{label}</h3><img class="frame" data-key="{key}" alt="{title}{label}中帧">'
                         f'<div class="switches"><button data-frame="0" data-key="{key}">首帧</button><button class="active" data-frame="1" data-key="{key}">中帧</button><button data-frame="2" data-key="{key}">尾帧</button></div>'
                         f'<details><summary>播放动态对照</summary><video controls muted loop playsinline preload="none" src="{video(src,key)}"></video></details></div>')
        note=('原片开头为空景，新片提前出现完整海龙。保留原片引用，避免把演出偏移接进皮肤；不重复生成。' if rejected else
              '保留主体、构图和演出；原位呼吸为主，少量局部微光。强化版仍待动态视觉确认。' if n!=1 else
              '用户已确认v5方向。新增idle_v5独立DK/GUID，旧gold_1恢复原字节。')
        if n==3 and retry:
            note='第一次提前显形；第二次用原首尾帧锁定，空景开场已修正，但3秒俯冲、5秒横向擦过、8秒回落定姿仍偏移。左侧原片继续使用，右侧第二候选仅供比较；两次候选留档，不做第三次生成。'
        sections.append(f'<section id="video{n}"><div class="section-title"><span class="number">0{len(sections)+1}</span><h2>{title}</h2><span class="badge {"bad" if rejected else ""}">{status}</span></div><p>{note}</p><div class="pair">{"".join(panes)}</div></section>')
    statics=[('传奇专属头像','_references/shared_gold_head.png','合规派生/Img_C_H_40020203_coronation.png','256 × 256 · 新增分枝珊瑚冠、琥珀金鳍与珍珠。旧头像仍留给普通版。'),
             ('传奇兽形卡面','_references/existing_beast_card.png','合规派生/img_siren_tiamat_coronation_card.png','308 × 420 · 一期回退海龙 → 黑金加冕海龙。等比派生，顶部留20像素；底部贴边。'),
             ('传奇人形全身立绘','_references/existing_fullbody.png','合规派生/Siren_F_40020203_coronation.png','1024 × 1536 · 一期回退 → 独立黑金加冕。冠、两手、权杖与单尾尾鳍完整，等比留安全边。')]
    for title,old,new,note in statics:
        sections.append(f'<section><div class="section-title"><span class="number">0{len(sections)+1}</span><h2>{title}</h2><span class="badge">新增独立资源</span></div><p>{note}</p><div class="pair static">'
                        f'<div class="pane"><h3>旧资源</h3><img src="{image_uri(PACK/old)}" alt="{title}旧图"></div>'
                        f'<div class="pane"><h3>新资源</h3><img src="{image_uri(PACK/new)}" alt="{title}新图"></div></div></section>')
    doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>深渊加冕 · 传奇全套旧新对照</title>
<style>
:root{color-scheme:dark;--bg:#091b21;--panel:#102a31;--gold:#eac582;--ink:#f3eee3;--muted:#b6c7c8;--line:#2c464d}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Microsoft YaHei",sans-serif}.wrap{max-width:1160px;margin:auto;padding:64px 32px 100px}header{padding:0 0 36px;border-bottom:1px solid var(--gold)}.eyebrow{letter-spacing:.22em;color:var(--gold);font-size:14px}h1,h2{font-family:"STSong","SimSun",serif;font-weight:500}h1{font-size:52px;line-height:1.18;margin:20px 0}h2{font-size:28px;margin:0}h3{font-size:16px;margin:0 0 14px;color:var(--muted);font-weight:500}p{color:var(--muted);margin:16px 0 24px}.lead{font-size:18px;max-width:850px}.notice{padding:20px 24px;border-left:3px solid #dd9879;background:#352c28;color:#f4d7c8}.facts{display:flex;gap:36px;flex-wrap:wrap;margin:28px 0;color:var(--gold)}.facts strong{font-size:25px;display:block}.facts span{font-size:14px;color:var(--muted)}nav{display:flex;gap:20px;flex-wrap:wrap;margin-top:24px}a{color:var(--gold)}section{padding-top:48px;margin-top:20px;border-top:1px solid var(--line)}.section-title{display:flex;align-items:center;gap:16px;flex-wrap:wrap}.number{font:18px Georgia,serif;color:var(--gold)}.badge{font-size:14px;color:var(--gold);border:1px solid #8b744c;padding:3px 10px}.badge.bad{color:#ffc2ac;border-color:#b57d65}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}.pane{min-width:0;background:var(--panel);padding:20px}.pane img{display:block;width:100%;aspect-ratio:1;object-fit:contain;cursor:zoom-in;background:#08181c}.static img{height:580px;aspect-ratio:auto;background:linear-gradient(45deg,#13272e 25%,transparent 25%,transparent 75%,#13272e 75%),linear-gradient(45deg,#13272e 25%,#0b2027 25%,#0b2027 75%,#13272e 75%);background-size:24px 24px;background-position:0 0,12px 12px}.switches{display:flex;gap:8px;margin-top:14px}button{padding:9px 18px;font:inherit;color:var(--muted);background:none;border:1px solid var(--line);cursor:pointer}button.active,button:hover{color:var(--gold);border-color:var(--gold)}details{margin-top:16px;color:var(--gold)}summary{cursor:pointer}video{width:100%;margin-top:12px}footer{margin-top:48px;padding-top:24px;border-top:1px solid var(--line);color:var(--muted);font-size:14px}dialog{padding:12px;border:1px solid var(--gold);background:#08181c;max-width:96vw;max-height:96vh}dialog::backdrop{background:#000c}dialog img{display:block;max-width:90vw;max-height:88vh;object-fit:contain}dialog button{float:right}@media(max-width:700px){.wrap{padding:32px 16px}h1{font-size:38px}.pair{grid-template-columns:1fr}.static img{height:450px}.facts{gap:24px}}@media(prefers-reduced-motion:no-preference){header{animation:enter .5s ease-out}@keyframes enter{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}}
</style><div class="wrap"><header><div class="eyebrow">TIAMAT / CORONATION / QUALITY 4</div><h1>深渊加冕<br>传奇全套 · 旧新对照</h1><p class="lead">40020203 的待机、四支演出与三项静态资源一次对照。点击首／中／尾切帧，点击图片放大；展开动态可反复播放。</p><div class="facts"><div><strong>650 / 1200</strong><span>普通版七天／永久 · 用户已确认</span></div><div><strong>2400</strong><span>上榜资格 · 传奇仍取决于前20名</span></div><div><strong>WIP !4878</strong><span>源接入与视觉验收分开记账</span></div></div><div class="notice">兽形升级强化片发生开场显隐偏移，已退回并保留旧引用。其余新资源接入WIP；本页展示源素材，不代表当前实机或整套视觉通过。须用户看过对照与实机录屏、leader抽查后再去WIP。</div><nav><a href="#video1">人形待机</a><a href="#video0">兽形待机</a><a href="#video2">激活</a><a href="#video3">兽形升级问题</a><a href="#video4">人形升级</a><button id="bg">切换透明预览底色</button></nav></header>'''
    doc+=''.join(sections)+'<footer>原片、全部原生候选、去背景结果和合规派生均保留。图片与动态预览全部内嵌，可单文件转发；页面缩略视频只用于对照，落库视频以资源清单为准。普通版、一期、Puzzle1845与卡111资源保留。</footer></div><dialog><button id="close">关闭 ×</button><img alt="原图放大"></dialog>'
    doc+='<script type="application/json" id="frames">'+json.dumps(payload,separators=(',',':'))+'</script>'
    doc+='''<script>const F=JSON.parse(document.querySelector('#frames').textContent);document.querySelectorAll('img[data-key]').forEach(i=>i.src=F[i.dataset.key][1]);document.querySelectorAll('[data-frame]').forEach(b=>b.onclick=()=>{document.querySelector('img[data-key="'+b.dataset.key+'"]').src=F[b.dataset.key][+b.dataset.frame];b.parentNode.querySelectorAll('button').forEach(x=>x.classList.toggle('active',x===b));});const d=document.querySelector('dialog');document.querySelectorAll('.pane img').forEach(i=>i.onclick=()=>{d.querySelector('img').src=i.src;d.showModal()});document.querySelector('#close').onclick=()=>d.close();document.querySelector('#bg').onclick=()=>document.querySelectorAll('.static img').forEach(i=>i.style.background=i.style.background?'':'#e9e4da');</script></html>'''
    if retry:
        doc=doc.replace('兽形升级强化片发生开场显隐偏移，已退回并保留旧引用。',
                        '视频3 沿用原片（两次生成均偏移，候选留档）。第二次首尾锁定修正了空景开场，中段演出仍偏离，不做第三次生成。')
    OUT.write_text(doc,encoding='utf-8')
    print(OUT, OUT.stat().st_size)


if __name__=='__main__': main()
