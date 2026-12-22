"""Derive a wider original-angle camera from native evidence; retain every original FX pixel for review."""
import argparse,json,os
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--from-input',required=True);ap.add_argument('--input-revision',type=int,required=True);ap.add_argument('--native-job',required=True);ap.add_argument('--scale',type=float,default=1.6);ap.add_argument('--width',type=int);ap.add_argument('--height',type=int);args=ap.parse_args()
P=E/'native_inputs'/args.from_input;Q=E/'native_inputs'/('R'+str(args.input_revision)+'-'+args.id);assert P.is_dir() and not Q.exists()
native=E/'native_results'/args.native_job/'out'/args.id/'cycle/probe.json';probe=json.loads(native.read_text());position=probe['cameraPosition']
# Source-host ancestor transforms are identity. The native body camera target has y+z=1.4; widening keeps that projected centre.
target=dict(x=position['x'],y=(position['y']+position['z'])/2,z=(position['y']+position['z'])/2)
camera={k:target[k]+(position[k]-target[k])*args.scale for k in ['x','y','z']}
Q.mkdir()
for p in P.rglob('*'):
    q=Q/p.relative_to(P)
    if p.is_dir():q.mkdir(exist_ok=True)
    elif p.parent.name!='requests':os.link(p,q)
for p in (P/'requests').glob('*.json'):
    cfg=json.loads(p.read_text());cfg.update(fitVisiblePixels=False,fitParticleBounds=False,fixedComparisonCamera=True,comparisonCameraPosition=camera,comparisonCameraEuler=dict(x=45,y=0,z=0),comparisonCameraFOV=10)
    if args.width:cfg['width']=args.width
    if args.height:cfg['height']=args.height
    (Q/'requests'/p.name).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
proof=dict(input=str(Q),source_native_probe=str(native),scale=args.scale,width=args.width,height=args.height,native_runtime_revision='R1',camera=camera,euler=[45,0,0],FOV=10,source_effect_changes=False,source_host_changes=False,requires_complete_saved_frame_edge_and_visual_review=True,qualified=False,ready_for_gallery=False)
(A/('fixed_camera_R'+str(args.input_revision)+'-'+args.id+'.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
