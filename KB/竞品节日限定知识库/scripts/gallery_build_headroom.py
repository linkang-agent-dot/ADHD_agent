"""Budget snapshots on their actual drive; approved new E intermediates are scoped."""
import shutil
from pathlib import Path

E_AUTHORITY='LEADER_DISPATCH 2026-11-20 22:43 new build intermediates'
E_ROOT=Path('E:/CompetitorGalleryBuild_01a1ef08')
MIN_FREE=5*2**30
MARGIN=128*2**20

def requirements(media_bytes,snapshot_bytes,drive):
    assert drive in ['D','E']
    result={'D':MIN_FREE+media_bytes+MARGIN}
    result[drive]=result.get(drive,MIN_FREE+MARGIN)+snapshot_bytes
    return result

def evidence_drive(evidence,cfg):
    resolved=Path(evidence).resolve();drive=resolved.drive.rstrip(':').upper()
    assert drive in ['D','E']
    if drive=='E':
        assert cfg.get('new_E_intermediate_authority')==E_AUTHORITY
        assert resolved.is_relative_to(E_ROOT.resolve()),'E writes limited to this window new intermediate root'
    return drive

def check(evidence,cfg,media_bytes,snapshot_bytes):
    drive=evidence_drive(evidence,cfg)
    limits=requirements(media_bytes,snapshot_bytes,drive)
    free={d:shutil.disk_usage(d+':/').free for d in limits}
    assert all(free[d]>n for d,n in limits.items()),'Insufficient per-drive headroom: '+str({'required':limits,'free':free})
    return {'result':'PASS','snapshot_drive':drive,'snapshot_bytes':snapshot_bytes,'media_drive':'D','media_bytes':media_bytes,'required_free_bytes':limits,'observed_free_bytes':free,'minimum_free_bytes':MIN_FREE,'working_margin_bytes':MARGIN,'E_authority':cfg.get('new_E_intermediate_authority') if drive=='E' else None}
