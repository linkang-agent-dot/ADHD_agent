from pathlib import Path
import json, os, subprocess, sys, xml.etree.ElementTree as ET
root=Path(__file__).parent
contexts=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']
for name,c in contexts.items():
    w=Path(c['worktree']); out=root/name
    audits=json.loads((out/'candidate-audits.json').read_text(encoding='utf-8'))
    assert all(x['exit']==0 for x in audits),audits
    assert all(x['exit']==0 for x in json.loads((out/'worktree-audits.json').read_text(encoding='utf-8')))
    assert '0 个错误' in (out/'server-build.log').read_text(encoding='utf-8')
    cli=json.loads((out/'client-build.log').read_text(encoding='utf-8').strip())
    assert cli['exit']==0 and cli['errors']==0
    trx=ET.parse(out/'tests/prestige.trx'); counters=trx.find('.//{*}Counters')
    assert counters is not None and counters.attrib['total']=='30' and counters.attrib['passed']=='30' and counters.attrib['failed']=='0'
    def git(*a): return subprocess.check_output(['git','-C',str(w),*a]).decode().strip()
    assert git('branch','--show-current')==c['branch'] and git('rev-parse','HEAD')==c['ours']
    assert git('rev-parse','MERGE_HEAD')==c['target']
    candidate=json.loads((out/'candidate.json').read_text(encoding='utf-8'))
    assert git('write-tree')==candidate['tree'] and not git('diff','--name-only')
    msg=f'''Merge branch '{c['target_branch']}' into {c['branch']}

X3NEW-黑五续册吸收已合手册及海域原入口修复（默认关闭）
- 真3-way：目标 {c['target']}；无cherry-pick、无批量选边。
- 17行手册prefab引用以目标为准去重，保留目标删除旧OnLoad补丁；海域KeepOriginalUI原样保留。
- 书页和手册仅叠加续轮页奖预览；R2=R3同2R、余卡/券保留、全部开关0。
- 两侧配置双向零丢行/值错，未改行真变0；16语言逐key保留，空覆盖0。
- 本WT官方ExportTable exit0；客户端/服务端0错；续册30/30测试通过。
- 只更新现有Draft MR；不合入、不部署。合流版GUI补验另记新鲜源指纹。
'''
    path=out/'merge-message.txt';path.write_text(msg,encoding='utf-8')
    with (out/'commit.log').open('w',encoding='utf-8') as log:
        p=subprocess.run(['git','-C',str(w),'commit','-F',str(path)],env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8'),stdout=log,stderr=subprocess.STDOUT)
    assert p.returncode==0,(name,p.returncode)
    head=git('rev-parse','HEAD'); parents=git('show','-s','--format=%P',head).split()
    assert parents==[c['ours'],c['target']] and git('rev-parse','HEAD^{tree}')==candidate['tree']
    assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
    (out/'commit-receipt.json').write_text(json.dumps({'head':head,'parents':parents,'tree':candidate['tree'],'normal_git_commit':True,'tests_passed':30,'client_errors':0,'server_errors':0},indent=2),encoding='utf-8')
    print(name,head,flush=True)
