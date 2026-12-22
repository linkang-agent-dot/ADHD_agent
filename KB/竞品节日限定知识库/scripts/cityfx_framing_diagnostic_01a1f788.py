"""Keep R1 immutable; collect a separately labelled no-auto-fit diagnostic to investigate the edge gate."""
import hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');P=E/'native_inputs/R1-40004';Q=E/'native_inputs/R2-40004'
assert P.is_dir() and not Q.exists();Q.mkdir()
for p in P.rglob('*'):
    q=Q/p.relative_to(P)
    if p.is_dir():q.mkdir(exist_ok=True)
    elif p.parent.name!='requests':os.link(p,q)
for p in (P/'requests').glob('*.json'):
    d=json.loads(p.read_text(encoding='utf-8'));d['fitVisiblePixels']=False;d['fitParticleBounds']=False
    (Q/'requests'/p.name).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
proof=dict(input=str(Q),native_runtime_revision='R1',APK_sha256=hashlib.sha256((Q/'LwCityOriginal.apk').read_bytes()).hexdigest(),only_change='Disable automatic visible-pixel fitting in a separate diagnostic input; source effect/host/pipeline/playback unchanged.',qualified=False,ready_for_gallery=False,purpose='Observe real background bytes and full interval to diagnose clipped framing, not to deliver a bypassed edge check.')
(A/'framing_diagnostic_R2-input.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(str(Q))
