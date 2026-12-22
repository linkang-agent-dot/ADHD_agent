from datetime import datetime
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
root=Path(__file__).parent;case=root/'续册开发_20261120'
df=Path(r'D:\X3Worktrees\cardbook-prestige-20261120');master=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
heads={'df':git(df,'rev-parse','HEAD').decode().strip(),'master':git(master,'rev-parse','HEAD').decode().strip()}
assert heads['df']=='9ec65d3a98a8ad9ab08f218467d00db8f853a400'
assert heads['master']=='ac96282472e476cd2ffb61dc92e19b58ed766285'
remote=git(df,'ls-remote','origin','refs/heads/feature/cardbook-prestige-20261120').decode().split();assert remote[0]==heads['df']
master_remote=git(master,'ls-remote','origin','refs/heads/feature/cardbook-prestige-master-20261120').decode().strip();assert not master_remote
assert not git(master,'status','--porcelain')
tables={};draw={}
for name,repo,base in [('df',df,'c9f29fb577bb39ccaa5570e15187ce86cdddbcb5'),('master',master,'277e60170f78f37bee7d3eb047afdad890ed7ebb')]:
    checked={}
    for table,extra in [('CardGallaryBook__CardGallaryBook.tsv',3),('CardGallaryGroup__CardGallaryGroup.tsv',1)]:
        path=repo/'gdconfig/tsv'/table
        rows=list(csv.reader(io.StringIO(path.read_text(encoding='utf-8')),delimiter='\t'))
        old=list(csv.reader(io.StringIO(git(repo,'show',base+':gdconfig/tsv/'+table).decode()),delimiter='\t'))
        assert [row[:-extra] for row in rows]==old
        if table.startswith('CardGallaryBook'):
            data=[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]
            assert all(r['PrestigeOpen']=='0' and r['PrestigeMaxRounds']=='3' and r['PrestigeBookRewards']=='[]' for r in data)
        checked[table]={'sha256':sha(path),'all_original_cells_preserved':True}
    tables[name]=checked
    api='server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.API.cs'
    draw[name]=git(repo,'show',base+':'+api)==git(repo,'show','HEAD:'+api)
assert all(draw.values())
gui_equal={rel:df.joinpath(rel).read_text(encoding='utf-8')==master.joinpath(rel).read_text(encoding='utf-8') for rel in ['client/Assets/Scripts/UI/CardBook/UICardBook.cs','client/Assets/Scripts/UI/CardBook/UICardBookFestival.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs']}
assert all(gui_equal.values())
patch=git(master,'diff','--binary','277e60170f78f37bee7d3eb047afdad890ed7ebb','HEAD');(case/'master_待确认推送_完整差异.patch').write_bytes(patch)
description=(case/'df-mr-description.md').read_text(encoding='utf-8').replace(heads['df'],heads['master'])
description='对应 df Draft !5948；本分支从 master277e60170f7 逐文件搬运，原TSV单元格保真；未重放TSV提交。待确认推送目标 origin/feature/cardbook-prestige-master-20261120 → master。\n\n'+description
(case/'master-mr-description.md').write_text(description,encoding='utf-8')
merge=subprocess.run(['git','-C',str(master),'merge-tree','--write-tree','origin/master','HEAD'],capture_output=True)
assert merge.returncode==0 and re.fullmatch(rb'[0-9a-f]{40}\s*',merge.stdout),merge.stdout.decode(errors='replace')
(case/'master-merge-tree.txt').write_bytes(merge.stdout)
logs={'df_export':r'D:\X3Export\cardbook-prestige-20261120\export-phaseb-v2.log','df_server':r'D:\X3Export\cardbook-prestige-20261120\server-build-phaseb-v1.log','df_client':r'D:\X3Export\cardbook-prestige-20261120\client-build-final-v5\client_compile.log','df_tests':r'D:\X3Export\cardbook-prestige-20261120\prestige-tests-phaseb-v1.log','master_export':r'D:\X3Export\cardbook-prestige-master-20261120\export-master-current-v3.log','master_server':r'D:\X3Export\cardbook-prestige-master-20261120\server-build-current-v3.log','master_client':r'D:\X3Export\cardbook-prestige-master-20261120\client-build-current-v3\client_compile.log','master_tests':r'D:\X3Export\cardbook-prestige-master-20261120\prestige-tests-current-v3.log','master_config_check':r'D:\X3Export\cardbook-prestige-master-20261120\config-check-current-v3.log'}
assert all(Path(p).exists() for p in logs.values())
for name in ['df_export','master_export']:assert 'Official phase-B export + C# generation completed.' in Path(logs[name]).read_text(encoding='utf-8',errors='replace')
for name in ['df_tests','master_tests']:assert re.search(r'(通过(?:数)?:\s*24|Passed:\s*24)',Path(logs[name]).read_text(encoding='utf-8',errors='replace'))
receipt={'at':datetime.now().isoformat(),'heads':heads,'bases':{'df':'c9f29fb577bb39ccaa5570e15187ce86cdddbcb5','master':'277e60170f78f37bee7d3eb047afdad890ed7ebb'},'df_remote_exact':True,'df_draft_mr':'https://git.tap4fun.com/x3/x3-project/-/merge_requests/5948','master_remote_branch_exists':False,'master_worktree_clean':True,'master_merge_tree_no_conflicts':True,'config':tables,'same_star_draw_api_unchanged':draw,'df_master_ui_normalized_text_equal':gui_equal,'validation':{'both_official_exports_exit':0,'both_server_build_errors':0,'both_client_build_errors':0,'tests_each_passed':24,'gui_finish_complete_passed':True},'logs':logs,'shared_environment_receipt':str(case/'共享环境最终还原回执_20261120.json'),'numerical_choice':'pending user; all switches off; max3; subsequent reward placeholders empty','approval_pending':{'action':'push master source branch and create Draft MR','source':'feature/cardbook-prestige-master-20261120','remote':'origin','target':'master','head':heads['master'],'reason':'09:52 push前确认；10:38明确只批准df源分支push；已向leader具体报审，尚无新增确认'},'not_done':['no production deployment','no MR merge','no live switch enable','no old-DLC executable test','no bought-BP runtime test','no accelerated-expiry runtime test']}
(case/'最终交付回执_20261120.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print('Final receipt written; master push remains the explicit approval hold.')
