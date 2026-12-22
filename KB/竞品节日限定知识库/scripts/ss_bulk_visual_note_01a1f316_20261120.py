"""Record an actual human/model visual review; this tool does not infer acceptance."""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--group',required=True);ap.add_argument('--held',default='');ap.add_argument('--small',default='');ap.add_argument('--warning',action='append',default=[]);ap.add_argument('--note',required=True);a=ap.parse_args();held=a.held.split(',') if a.held else [];small=a.small.split(',') if a.small else [];reg=read(A/'批量原生作业.json');O=E/'导出作业'/reg['jobs'][a.group]['encode_job']/'out';m=read(O/'manifest.json');ids=[r['id'] for r in m['records']];assert set(held)<=set(ids) and set(small)<=set(ids)-set(held)
f=A/'批量逐组自验.json';notes=read(f);assert a.group not in notes
notes[a.group]={'reviewed_at':datetime.now().astimezone().isoformat(),'verdict':'self_visual_held' if len(held)==len(ids) else ('self_visual_partial_pass' if held else 'self_visual_pass'),'accepted_ids':[sid for sid in ids if sid not in held],'held_ids':{sid:'主体极小或视觉不足，待查源/重取景，不计合格' for sid in held},'native_contact_sha256':sha(O/'native_contact.png'),'cover_contact_sha256':sha(O/'cover_decoded_contact.png'),'note':a.note,'warnings':{sid:(['主体偏小·待重取景'] if sid in small else [])+a.warning for sid in ids if sid not in held and (sid in small or a.warning)}}
f.write_text(json.dumps(notes,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(notes[a.group],ensure_ascii=False))
