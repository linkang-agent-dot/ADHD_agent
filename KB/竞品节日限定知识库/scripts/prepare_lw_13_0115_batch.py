"""Freeze only the thirteen IDs authorized in the 01:15 dispatch."""
import copy,json
from pathlib import Path
from datetime import datetime
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW新增13_20261120'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    E.mkdir(exist_ok=True);inputs=E/'inputs';inputs.mkdir(exist_ok=True)
    source=A/'交付暂存/A主城_20261119/LW_后半_01a1f316/manifest.json';raw=source.read_bytes();snap=inputs/('manifest_'+sha(source)+'.json');assert source.read_bytes()==raw;snap.write_bytes(raw)
    ids='16202 16204 16205 16206 16207 16208 16209 16210 16211 16212 16213 16214 16215'.split();keys=['last_war-skin-'+i for i in ids];master=json.loads(raw);selected=[r for r in master['records'] if r['key'] in keys];assert len(selected)==13 and [r['id'] for r in selected]==ids
    authority=inputs/'leader_0115_dispatch.md';authority.write_text('# 收到的leader派单原文（2026-11-20 01:15）\n\nLW 后半第 2 批 leader 已验，精确 13 个：16202,16204,16205,16206,16207,16208,16209,16210,16211,16212,16213,16214,16215（16215 主体偏小，标「主体偏小·待重取景」）。排在已批 48（16146~16200）之后接；manifest 中 16216 及以后未审，不接。\n',encoding='utf-8')
    scope={'result':'EXPLICIT_APPROVED_IDS','approved_keys':keys,'source_manifest_snapshot':str(snap),'source_manifest_snapshot_SHA':sha(snap),'authority':{'leader_dispatch':str(authority)},'authority_label':'LEADER_DISPATCH 2026-11-20 01:15, exact13 after approved48','selection_note':'Exactly the 13 IDs authorized in the01:15 dispatch. Prior48 unchanged;16216 and later are unreviewed and excluded.','quality_warning_ids':['16215']};write(E/'approved_scope.json',scope);write(E/'keys.json',{'keys':keys,'expected_count':13,'scope_SHA':sha(E/'approved_scope.json')})
    inspection=copy.deepcopy(read(A/'网页验收_LW后半明确8_20261120/inspection.json'));inspection['references']=[str(A/'外显预览_审查合格标准.md'),str(E/'approved_scope.json'),str(authority)]
    inspection['nodes'].append({'path':'#gallery/.card[data-resource] -> exact13 approved source rows','parent_chain':['body','#gallery','.card','image_pool','01:15 exact13 manifest snapshot'],'layout_owner':'Existing responsive card/detail layout; data-only attachment.','layout':{'partition_size':13,'warnings':'16215 visible card/detail warning; retain16184/16189','media':'original source GIF cover/full GIF/render MP4, no new render','mobile':'390px'},'binding_review':scope['selection_note']})
    inspection['targets'] += [str(E/'approved_scope.json'),str(E/'keys.json')];write(E/'inspection.json',inspection)
    g=read(E/'gui-evidence.json');g['inspection']=str(E/'inspection.json');write(E/'gui-evidence.json',g)
    p=A/'网页接库_待接队列_20261119.json';q=read(p);assert q['approved_pending_keys']==0;q.update(observed_at=datetime.now().astimezone().isoformat(),approved_pending_batches=1,approved_pending_keys=13,approved_pending=[{'game':'Last War','keys':keys,'state':'01:15 exact13 approved; ready for attachment','scope_resolution':str(E/'approved_scope.json')}]);write(p,q)
    print(json.dumps({'result':'PASS','approved_count':13,'source_record_count':len(master['records']),'evidence_dir':str(E)},ensure_ascii=False))
if __name__=='__main__':main()
