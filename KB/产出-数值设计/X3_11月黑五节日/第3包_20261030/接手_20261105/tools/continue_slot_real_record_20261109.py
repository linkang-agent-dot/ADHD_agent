from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'tools/prepare_slot_real_record_20261109.py';s=p.read_text(encoding='utf-8')
s=s.replace('range(60)','range(120)').replace('大奖记录_真实抽奖序列.json','大奖记录_真实抽奖序列_续.json').replace('大奖记录_实测前置.json','大奖记录_实测前置_续.json')
exec(compile(s,str(p),'exec'))
