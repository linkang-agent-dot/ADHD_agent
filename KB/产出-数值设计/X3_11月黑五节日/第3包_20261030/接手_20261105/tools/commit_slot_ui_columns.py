"""Commit exactly the checked four-file schema increment; no push or merge."""
from pathlib import Path
import subprocess,json,re,hashlib,datetime
R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
f=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'));c=json.loads((O/'client_compile_receipt.json').read_text(encoding='utf-8'))
assert c['result']['tree']==f['tree'] and c['result']['exit_code']==0 and not c['result']['errors']
server=(O/'server_compile.log').read_text(encoding='utf-8-sig');tests=(O/'slot_tests.log').read_text(encoding='utf-8-sig')
assert re.search(r'\b0\s+个错误',server) and not re.search(r'\berror [A-Z]+\d+',server)
assert re.search(r'通过:\s+44',tests) and re.search(r'失败:\s+0',tests)
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode('utf-8',errors='replace').strip()
assert git('branch','--show-current')==f['branch'] and git('rev-parse','HEAD')==f['parent']
assert set(git('diff','--name-only').splitlines())==set(f['files']) and not git('diff','--cached','--name-only')
for p,h in f['source_sha256'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
subprocess.run(['git','-C',str(W),'add','--',*f['files']],check=True)
assert git('write-tree')==f['tree']
message=O/'commit_message.txt';message.write_text('X3NEW-3791 为v5界面追加至尊预览视频及四类大奖标记配置列\n\n尾部追加SupremeSkinID与普通/至尊视频DK、SReward布尔列；官方重生成两个CfgProtos，ConstCfg逐字节未变。\n不改既有数值及协议；导表/GenCSharp exit0，双端编译0错，44单测通过。\n',encoding='utf-8')
p=subprocess.run(['git','-C',str(W),'-c','i18n.commitencoding=utf-8','commit','-F',str(message)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(O/'commit.log').write_bytes(p.stdout)
print(p.stdout.decode('utf-8',errors='replace')[-2200:]);assert p.returncode==0
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==f['parent'] and git('rev-parse','HEAD^{tree}')==f['tree'] and not git('status','--porcelain')
receipt={'created_at':datetime.datetime.now().astimezone().isoformat(),'branch':f['branch'],'commit':head,'parent':f['parent'],'tree':f['tree'],'files':f['files'],'source_sha256':f['source_sha256'],'clean':True,'push_executed':False,'merge_executed':False,'shared_environment_changed':False,'config_review_status':'438条独立台账进行中，完成回执另报','verification':{'ExportTable_exit':0,'GenCSharp_exit':0,'server_compile_errors':0,'client_compile_exit':0,'client_compile_errors':0,'unit_tests_passed':44,'unit_tests_failed':0}}
(O/'追加提交回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('SLOT_UI_COLUMNS_COMMITTED',head,'parent',f['parent'],'clean; local only, no push')
