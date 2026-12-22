"""Run unchanged GPT risk probe and safe assertions with an official old client and real candidate server methods."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fixture-output', required=True, type=Path)
    ap.add_argument('--client-ref', required=True)
    ap.add_argument('--output', required=True, type=Path)
    ap.add_argument('--expect-risk', action='store_true', help='Only for the frozen pre-fix red baseline')
    args = ap.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    fixture = args.fixture_output.resolve()
    source_rsp = (fixture / 'compile.rsp').read_text(encoding='utf-8')
    manifest = json.loads((fixture / 'manifest.json').read_text(encoding='utf-8'))
    for source in manifest['sources']:
        snapshot = fixture / Path(source['path']).name
        assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == source['sha256'], source['path']
    old_client = {}
    for name in ('GiftMeta.GiftCoupon.cs', 'GiftMeta.WebPay.cs'):
        rel = 'client/Assets/Scripts/Entity/Player/Gift/' + name
        raw = subprocess.check_output(['git', '-C', str(REPO), 'show', args.client_ref + ':' + rel])
        path = out / name
        path.write_bytes(raw)
        old_client[name] = path
    sdks = subprocess.check_output(['dotnet', '--list-sdks'], text=True, encoding='utf-8').strip().splitlines()
    version, base = re.match(r'^(\S+) \[(.*)\]$', sdks[-1]).groups()
    compiler = Path(base) / version / 'Roslyn/bincore/csc.dll'
    evidence = {'old_client_ref': args.client_ref, 'expect_risk': args.expect_risk,
        'candidate_sources': manifest['sources'], 'programs': []}
    names = ['LegacyReviewCases'] + ([] if args.expect_risk else ['LegacyProtectionCases'])
    for name in names:
        program = HERE / 'Legacy' / (name + '.cs')
        frozen = out / program.name
        frozen.write_bytes(program.read_bytes())
        lines = []
        for line in source_rsp.splitlines():
            if line.startswith('-out:'):
                line = f'-out:"{out / (name + ".dll")}"'
            for old_name, path in old_client.items():
                if line.endswith('/' + old_name + '"') or line.endswith('\\' + old_name + '"'):
                    line = f'"{path}"'
            lines.append(line)
        lines += ['-main:' + name, f'"{frozen}"']
        rsp = out / (name + '.rsp')
        rsp.write_text('\n'.join(lines), encoding='utf-8')
        compile_result = subprocess.run(['dotnet', str(compiler), '@' + str(rsp)],
            capture_output=True, text=True, encoding='utf-8', errors='replace')
        (out / (name + '_compile.log')).write_text(compile_result.stdout + compile_result.stderr, encoding='utf-8')
        compile_result.check_returncode()
        (out / (name + '.runtimeconfig.json')).write_bytes((fixture / 'CouponPrePayCancellation.runtimeconfig.json').read_bytes())
        result = subprocess.run(['dotnet', str(out / (name + '.dll'))],
            capture_output=True, text=True, encoding='utf-8', errors='replace')
        output = result.stdout + result.stderr
        (out / (name + '_run.log')).write_text(output, encoding='utf-8')
        evidence['programs'].append({'name': name, 'sha256': hashlib.sha256(frozen.read_bytes()).hexdigest(),
            'compile_exit': compile_result.returncode, 'run_exit': result.returncode})
        (out / 'evidence.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
        if name == 'LegacyReviewCases':
            observed = 'OBSERVED mixed-version boundary:' in output
            if args.expect_risk:
                assert result.returncode == 0 and observed, output
                print('RED BASELINE: unchanged GPT case reproduced the known mixed-version risk')
            else:
                assert result.returncode != 0 and not observed, output
                assert "new server accepts old client's post-handoff SDK cancellation, even after 20s" in output, output
                print('BLOCKED: unchanged GPT risk assertion no longer holds (expected nonzero exit)')
        else:
            result.check_returncode()
            assert 'RESULT 8/8 legacy protection cases passed' in output
            print(output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
