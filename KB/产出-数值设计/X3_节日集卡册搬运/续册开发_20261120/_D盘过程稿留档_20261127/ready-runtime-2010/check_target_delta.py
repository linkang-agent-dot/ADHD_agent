from pathlib import Path
import json,os,sys,winreg
root=Path(__file__).parent
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
api=gitlab_mr.API+'/projects/2859';target=gitlab_mr._req('GET',api+'/repository/branches/master')['commit']['id']
base='1cf97a72aa845e349aafa145af0b258c77c7c5d2';sha='b6cc08d5580a1eada3bc7b3890c3e62527b6d3d7'
delta=gitlab_mr._req('GET',api+'/repository/compare?from='+base+'&to='+target+'&straight=true')
feature=gitlab_mr._req('GET',api+'/repository/compare?from='+base+'&to='+sha+'&straight=true')
assert not delta.get('compare_timeout') and not feature.get('compare_timeout')
targetpaths={p for d in delta['diffs'] for p in [d['old_path'],d['new_path']]};featurepaths={p for d in feature['diffs'] for p in [d['old_path'],d['new_path']]}
overlap=sorted(targetpaths&featurepaths)
out={'feature_sha':sha,'validated_base':base,'current_master':target,'target_commits':[{'id':c['id'],'title':c['title']} for c in delta['commits']],'target_paths':sorted(targetpaths),'feature_overlap':overlap,'target_file_count':len(targetpaths),'no_overlap':not overlap}
(root/'latest-master-target-delta.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False));assert not overlap,'New target overlaps feature: inspect before handoff'
