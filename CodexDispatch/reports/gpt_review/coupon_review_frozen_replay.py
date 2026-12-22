"""Replay frozen review programs against a labelled candidate; never changes project files."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
ap = argparse.ArgumentParser()
ap.add_argument('labels', nargs='+')
args = ap.parse_args()
compiler = json.loads((root / '6088_client_checks/manifest.json').read_text(encoding='utf-8'))['compiler']

def run_program(label, name, program, fixture_label, old_client, expected_risk=False, fixed_legacy=False):
    out = root / (label + '_extra_checks')
    out.mkdir(exist_ok=True)
    case = out / (name + '.cs')
    case.write_bytes(program.read_bytes())
    snapshot = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    old_dir = out / 'official_base_client'
    old_dir.mkdir(exist_ok=True)
    for file in ('GiftMeta.GiftCoupon.cs', 'GiftMeta.WebPay.cs'):
        (old_dir / file).write_bytes(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show',
            snapshot['diff_refs']['base_sha'] + ':client/Assets/Scripts/Entity/Player/Gift/' + file]))
    lines = []
    for line in (root / (fixture_label + '_checks/compile.rsp')).read_text(encoding='utf-8').splitlines():
        if line.startswith('-out:'):
            line = f'-out:"{out / (name + ".dll")}"'
        if old_client:
            for file in ('GiftMeta.GiftCoupon.cs', 'GiftMeta.WebPay.cs'):
                if line.endswith('/' + file + '"') or line.endswith('\\' + file + '"'):
                    line = f'"{old_dir / file}"'
        lines.append(line)
    # frozen class name may differ from the output name used for the red baseline.
    main = program.stem
    lines += ['-main:' + main, f'"{case}"']
    rsp = out / (name + '.rsp')
    rsp.write_text('\n'.join(lines), encoding='utf-8')
    p = subprocess.run(['dotnet', compiler, '@' + str(rsp)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    (out / (name + '_compile.log')).write_text(p.stdout + p.stderr, encoding='utf-8')
    p.check_returncode()
    (out / (name + '.runtimeconfig.json')).write_bytes((root / (fixture_label + '_checks/CouponPrePayCancellation.runtimeconfig.json')).read_bytes())
    p = subprocess.run(['dotnet', str(out / (name + '.dll'))], capture_output=True, text=True, encoding='utf-8', errors='replace')
    output = p.stdout + p.stderr
    (out / (name + '_run.log')).write_text(output, encoding='utf-8')
    observed = 'OBSERVED mixed-version boundary:' in output
    if fixed_legacy:
        assert p.returncode != 0 and not observed, 'old risk still reproduces or unexpected result'
        assert "new server accepts old client's post-handoff SDK cancellation, even after 20s" in output
        status = 'risk assertion fails exactly at cancellation; expected rejection'
    elif expected_risk:
        assert p.returncode == 0 and observed
        status = 'red baseline reproduces OBSERVED risk'
    else:
        p.check_returncode()
        status = output.strip()
    result = {'name':name, 'main':main, 'source_sha256':hashlib.sha256(program.read_bytes()).hexdigest(),
        'replayed_source_sha256':hashlib.sha256(case.read_bytes()).hexdigest(), 'fixture_label':fixture_label,
        'official_client_base':snapshot['diff_refs']['base_sha'] if old_client else None,
        'compile_exit':0, 'run_exit':p.returncode, 'observed_risk':observed, 'result':status}
    assert result['source_sha256'] == result['replayed_source_sha256']
    print(label, name, status)
    return result

for label in args.labels:
    iid = label.split('_')[0]
    previous = iid + '_A'
    results = []
    old_case = root / (previous + '_extra_checks/LegacyReviewCases.cs')
    author_case = root / (label + '_source/qa/CouponPrePayCancellation/Legacy/LegacyReviewCases.cs')
    # Git normalized the author's copy to LF; replay the historical CRLF bytes unchanged.
    assert old_case.read_bytes().replace(b'\r\n', b'\n') == author_case.read_bytes().replace(b'\r\n', b'\n'), 'author changed risk assertions'
    results.append(run_program(label, 'LegacyReviewCases_red', old_case, previous, True, expected_risk=True))
    results.append(run_program(label, 'LegacyReviewCases', old_case, label, True, fixed_legacy=True))
    results.append(run_program(label, 'ReviewCases', root / (previous + '_extra_checks/ReviewCases.cs'), label, False))
    results.append(run_program(label, 'LegacyProtectionCases', root / (label + '_source/qa/CouponPrePayCancellation/Legacy/LegacyProtectionCases.cs'), label, True))
    results.append(run_program(label, 'RouteReviewCases', root / (previous + '_extra_checks/RouteReviewCases.cs'), label, False))
    (root / (label + '_extra_checks/evidence.json')).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
