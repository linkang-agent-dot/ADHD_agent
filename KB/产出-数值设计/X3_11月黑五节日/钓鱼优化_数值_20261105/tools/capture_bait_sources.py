"""补充来源冻结，不改原摸底快照；对照最新福箱/老虎机官方面值报告。"""
import csv,io,json,hashlib,shutil
from pathlib import Path
from research import ROOT,git,save

CASE=ROOT.parent
SLOT=CASE/'第3包_20261030/接手_20261105/数值配置_v1_1502/整活动价值复核'
dst=ROOT/'sources/per_bait';dst.mkdir(exist_ok=True)
manifest=[]
for n in ['整活动价值复核.json','官方完整道具价值摘录.json']:
    src=SLOT/n;raw=src.read_bytes();target=dst/n;target.write_bytes(raw)
    manifest.append({'source':str(src),'local':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(raw).hexdigest()})
ref=json.loads((SLOT/'整活动价值复核.json').read_text(encoding='utf-8'))['ref']
for n in ['ActvSlotMachine__ActvSlotMachine','ActvSlotMachineReward__ActvSlotMachineReward','ActvCrafting__ActvCrafting','ActvCrafting__ActvCraftingReward','ActvExchange__ActvExchange','Reward__Reward','Item__Item','Shop__ShopItemCfg','Pack__ChainPack','Pack__Pack','Pack__PackPrice']:
    path='gdconfig/tsv/'+n+'.tsv';raw=git('show',ref+':'+path);target=dst/(n+'.tsv');target.write_bytes(raw)
    manifest.append({'ref':ref,'source':path,'local':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(raw).hexdigest()})
save(ROOT/'evidence/per_bait_source_manifest.json',{'valuation_reference_ref':ref,'files':manifest})
print('captured',len(manifest),'files',ref)
for n in ['ActvSlotMachine__ActvSlotMachine','ActvSlotMachineReward__ActvSlotMachineReward','ActvCrafting__ActvCrafting','ActvCrafting__ActvCraftingReward']:
    rows=list(csv.reader((dst/(n+'.tsv')).open(encoding='utf-8'),delimiter='\t'))
    print(n,rows[5][:20]);print(rows[6][:20])
