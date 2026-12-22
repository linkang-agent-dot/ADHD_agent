from pathlib import Path
import json,subprocess,os,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';D=R/'Unity实机_20261109';M=Path('C:/x3-project');profile=json.loads((D/'runtime_profile.json').read_text(encoding='utf-8'));owner=Path(profile['owner_file']);state=json.loads(owner.read_text(encoding='utf-8-sig'));assert not state.get('current_owner'),'Another window owns shared Editor; do not probe'
state.update(current_owner=profile['session'],state='slot_title_restore_verify');owner.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
def run(name,script):
 p=subprocess.run(['python','-X','utf8',str(R/'tools'/script)],capture_output=True);(O/(name+'.log')).write_bytes(p.stdout+p.stderr);return p
p=run('标题后共享Editor核对','verify_slot_shared_editor_restored_20261109.py')
if p.returncode:
 assert b'Boot mismatch' in p.stdout+p.stderr,'Unexpected shared change; reservation retained, review log'
 fixed=run('标题后恢复Boot原内存','restore_slot_boot_memory_20261109.py');assert fixed.returncode==0
 p=run('标题后共享Editor复核','verify_slot_shared_editor_restored_20261109.py')
assert p.returncode==0
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');raw=subprocess.check_output(['git','-C',str(M),'status','--porcelain=v1','-uall','-z'],env=env);assert raw==(O/'标题资源原生渲染_v2/共享状态_before.z').read_bytes()
proof=json.loads((D/'共享Editor还原_脱敏验收.json').read_text(encoding='utf-8'));receipt={'at':datetime.datetime.now().astimezone().isoformat(),'Editor':proof,'porcelain_exact_restored':True,'code_written':False,'Play_entered':False,'account_preferences_match_original':True,'boot_memory_matches_original':True};(O/'共享环境交回_标题补验后.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
state=json.loads(owner.read_text(encoding='utf-8-sig'));assert state['current_owner']==profile['session'];state.update(current_owner='',state='released_after_slot_mr5230',live_written=False,at=receipt['at'],slot_mr5230_final_restore_receipt=str(O/'共享环境交回_标题补验后.json'));owner.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print('Shared original protocol2654,17 prefs,4 Boot values and426 file statuses verified; reservation released',flush=True)
