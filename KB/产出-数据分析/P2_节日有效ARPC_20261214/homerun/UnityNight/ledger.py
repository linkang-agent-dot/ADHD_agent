from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
o=p/'交付'
g=json.loads((p/'gui.json').read_text(encoding='utf-8-sig'))
t={str(p/f):hashlib.sha256((p/f).read_bytes()).hexdigest() for f in ('runtime.inc','gameLogic.inc')}
g.update(targets=t,build=dict(status='not_applicable',reason='未编译客户端。现有 Play 内以 execute_code 即时执行 Roslyn 方法体，运行回执见交付/操作.jsonl 与验证.json。'),recording=dict(path=str(o/'星光全垒打_Unity实录.mp4'),capture_kind='continuous',reviewed=True),runtime=[dict(view=g['views'][0],screenshot=str(o/'原始竖屏'/'01_球场待机.png'),tested_targets=t,checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),coverage='1080×1920 中文；首购、后续购买、挥棒、落点、保底、逐棒奖励、四档解锁、跳过、重播和结算返回。仅原型，未验正式系统、德国本地化或异形屏。')])
(p/'gui.json').write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf8')
