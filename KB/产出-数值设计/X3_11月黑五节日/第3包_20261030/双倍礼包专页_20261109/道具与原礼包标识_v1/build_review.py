"""Self-contained item+eligibility review. Does not edit the hub owned by leader."""
from pathlib import Path
import base64,html,json,mimetypes
ROOT=Path(__file__).resolve().parent
task_id=json.loads((ROOT/'task.json').read_text(encoding='utf-8'))['task_id']
t=json.loads((Path(r'C:\Users\linkang\.agents\skills\x3-media\state\tasks')/(task_id+'.json')).read_text(encoding='utf-8'))
selection=json.loads((ROOT/'selection.json').read_text(encoding='utf-8'))
def picture(p,alt,cls='screen'):
    p=Path(p);assert p.is_file()
    return f'<img class="{cls}" src="data:{mimetypes.guess_type(p.name)[0]};base64,{base64.b64encode(p.read_bytes()).decode()}" alt="{html.escape(alt)}">'
icon=ROOT/'refs/双倍券道具_蓝金x2_v1.png'
source='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>双倍券道具与原礼包可用标识｜第一版</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f1e8;color:#302a22;font:16px/1.65 "Microsoft YaHei",sans-serif}main{max-width:1120px;margin:auto;padding:32px 26px 60px}h1{font-size:30px;line-height:1.4}h2{font-size:22px}p{margin:8px 0 16px}.notice{background:#eae0cb;border-left:4px solid #99703c;padding:14px 18px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:start}article{min-width:0;background:#fffdf8;padding:20px;border:1px solid #d9cebb}img{display:block;max-width:100%;height:auto;margin:14px auto}.screen{width:100%;max-width:430px}.icon{width:256px;padding:12px;background:repeating-conic-gradient(#e6e0d5 0% 25%,#fffdf8 0% 50%) 0/20px 20px}.small{width:64px;background:#dbd0bc;border-radius:7px}.muted{color:#746858;font-size:14px}details{border-top:1px solid #ded3c0;margin-top:18px;padding-top:12px}summary{cursor:pointer;color:#755325}footer{margin-top:28px;border-top:1px solid #d9cebb;padding-top:16px;font-size:13px;color:#746858}@media(max-width:680px){main{padding:20px 14px 40px}h1{font-size:25px}.grid{grid-template-columns:1fr}article{padding:14px}}
</style></head><body><main><h1>双倍券道具与原礼包标识 · 第一版</h1><p>补齐原礼包购买前的可用提示。道具券和礼包标识使用同一张蓝金“×2”票券；原礼包价格与基础奖励保持原样。</p><div class="notice">购买引导弹窗按已基本认可的方向保留。专区另交leader安排Claude优化分类和非文字切档，当前专区稿未定稿；本页不替换专区方案。</div><div class="grid"><article><h2>01 · 双倍券道具</h2><p class="muted">透明蓝金票券，“×2”表示倍率，不是库存数。沿用11-06已有候选，这次单独放入当前评审页；尚未注册道具资源。</p>'''
source+=picture(icon,'双倍券道具图标','icon')+'<p class="muted">64像素小图查看</p>'+picture(icon,'双倍券64像素展示','small')+'</article><article><h2>02 · 原礼包｜有可用券</h2><p class="muted">在真实异国美酒礼包截图上补小票券和“可用双倍券”。基础美酒仍×10，价格仍$19.99；点击购买后才进入已认可的双倍/原价选择。</p>'
source+=picture(selection['main'],'原礼包可以使用双倍券标识')
if selection.get('alternative'):
    source+='<details><summary>另一张候选</summary>'+picture(selection['alternative'],'原礼包标识备选')+'</details>'
source+='<details><summary>展开原生截图对照</summary>'+picture(ROOT/'refs/原礼包_异国美酒_原生.webp','原生礼包截图')+'</details></article></div><footer>仅为视觉候选。道具和标识外观待确认；“可用”建议与引导弹窗共用活动、白名单、券有效期/数量、价格档位等资格校验，避免标识亮着却不能用。未修改游戏代码、业务配置或共享Unity。图片全部内嵌，可独立离线打开。</footer></main></body></html>'
out=ROOT/'双倍券道具与原礼包标识_v1_单文件.html';out.write_text(source,encoding='utf-8');print(out)
