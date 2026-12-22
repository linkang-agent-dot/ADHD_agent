"""Freeze a leader's explicit ID list; later rolling-manifest rows never expand it."""
import argparse,copy,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,required=True);a=ap.parse_args();cfg=read(a.config);e=Path(cfg['evidence_dir']);assert not (e/'approved_scope.json').exists();inputs=e/'inputs';inputs.mkdir(exist_ok=True)
    source=Path(cfg['source_manifest']) if cfg.get('source_manifest') else A/'交付暂存/A主城_20261119/LW_后半_01a1f316/manifest.json';raw=source.read_bytes();master=json.loads(raw);snap=inputs/('manifest_'+sha(source)+'.json');assert source.read_bytes()==raw;snap.write_bytes(raw)
    ids=cfg['ids'];assert len(ids)==len(set(ids));keys=[cfg.get('key_prefix','last_war-skin-')+i for i in ids];selected=[r for r in master['records'] if r['key'] in keys];assert len(selected)==len(keys)
    pending={r['id'] for r in selected if not r['qualified']}
    assert pending==set(cfg.get('source_pending_admission_ids',[]))
    if pending:assert cfg.get('attach_adapter')=='nova_retry' and all(r.get('pixel_diagnostic_only') is True for r in selected if r['id'] in pending)
    authority=inputs/'leader_dispatch.md';authority.write_text(cfg['authority_text'],encoding='utf-8')
    scope={'result':'EXPLICIT_APPROVED_IDS','approved_keys':keys,'source_manifest_snapshot':str(snap),'source_manifest_snapshot_SHA':sha(snap),'authority':{'leader_dispatch':str(authority)},'authority_label':cfg['authority_label'],'selection_note':cfg['selection_note'],'quality_warning_ids':cfg.get('quality_warning_ids',[])}
    write(e/'approved_scope.json',scope);write(e/'keys.json',{'keys':keys,'expected_count':len(keys),'scope_SHA':sha(e/'approved_scope.json')});write(e/'batch.json',cfg)
    d=copy.deepcopy(read(A/'网页验收_LW后半明确8_20261120/inspection.json'));d['references']=[str(A/'外显预览_审查合格标准.md'),str(authority),str(e/'approved_scope.json')];d['targets'] += [str(e/'approved_scope.json'),str(e/'keys.json')]
    d['nodes'].append({'path':'#gallery/.card[data-resource] -> exact approved-ID list','parent_chain':['body','#gallery','.card','image_pool','frozen source manifest'],'layout_owner':'Existing card/detail DOM; data-only attachment.','layout':{'partition_size':len(keys),'media':'original source bytes; source GIF/full GIF/render MP4','mobile':'390px','warnings':cfg.get('quality_warning_ids',[])},'binding_review':cfg['selection_note']});write(e/'inspection.json',d)
    g=read(e/'gui-evidence.json');g['inspection']=str(e/'inspection.json');write(e/'gui-evidence.json',g)
    p=A/'网页接库_待接队列_20261119.json';q=read(p)
    entry={'game':cfg.get('game','Last War'),'keys':keys,'state':cfg['authority_label'],'scope_resolution':str(e/'approved_scope.json')}
    if cfg.get('accept_existing_queued_scope'):
        matches=[i for i,v in enumerate(q['approved_pending']) if set(v['keys'])==set(keys)]
        assert len(matches)==1 and all(not set(v['keys'])&set(keys) for i,v in enumerate(q['approved_pending']) if i!=matches[0])
        q['approved_pending'][matches[0]]=entry
    else:
        assert q['approved_pending_keys']==0
        q['approved_pending']=[entry]
    q.update(observed_at=datetime.now().astimezone().isoformat(),approved_pending_batches=len(q['approved_pending']),approved_pending_keys=sum(len(v['keys']) for v in q['approved_pending']));write(p,q)
    print(json.dumps({'result':'PASS','approved':len(keys),'rolling_manifest_records':len(master['records'])},ensure_ascii=False))
if __name__=='__main__':main()
