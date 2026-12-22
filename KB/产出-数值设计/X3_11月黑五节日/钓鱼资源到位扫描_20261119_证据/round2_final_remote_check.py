import sys,subprocess,json
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
r2=root/'第二轮_20261119';base='e72133eba54ac5abba867689e20a010dd5cc77df';head='f0414c9c337251954935fc2a2064f15261f83c57';PINS['df']=head;s=Snapshot('df');old=json.loads((root/'scan_df.json').read_text(encoding='utf-8'));rs={r['_id']:r for r in s.table('Reward__Reward')};bad=[]
for k,r in old['selected_tables']['Reward__Reward'].items():
 n=rs[k]
 for field,val in r.items():
  if field!='_line' and n.get(field)!=val:bad.append([k,field,val,n.get(field)])
client_same=subprocess.run(['git','-C',r'C:\x3-project','diff','--quiet',base,head,'--','client/Assets','client/Packages','client/ProjectSettings'],capture_output=True).returncode==0
assert client_same and not bad
changed=subprocess.check_output(['git','-C',r'C:\x3-project','diff','--name-only',base,head]).decode().splitlines();out={'analysis_base':base,'final_remote_df':head,'audit':'4c1d969709cb2ee037d57feeeb3fc64450700851','client_assets_packages_settings_identical':client_same,'selected_fishing_reward_rows':len(old['selected_tables']['Reward__Reward']),'selected_reward_data_unchanged':not bad,'changed_paths':changed,'conclusion':'交付前最新df仅拜访奖励配置变化，钓鱼本轮结论保持有效；原报告保留取证基准提交。'};(r2/'final_remote_equivalence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False));s.close()
