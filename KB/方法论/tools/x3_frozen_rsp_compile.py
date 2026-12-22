"""Compile frozen Git GameMainLogic sources using an existing offline response file.

No Unity connection and no repository working-tree writes. --prepare-only reads
only the template and Git objects. Compilation snapshots DLL dependencies into
--out/refs; every permitted dependency root must be explicitly listed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--ref', required=True)
    ap.add_argument('--template-rsp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--source-root', default='client/Assets/Scripts')
    ap.add_argument('--assembly', default='GameMainLogic')
    ap.add_argument('--compiler')
    ap.add_argument('--allow-reference-root', action='append', default=[])
    ap.add_argument('--prepare-only', action='store_true')
    ap.add_argument('--reuse-prepared', action='store_true')
    a = ap.parse_args()
    source_root = Path(a.source_root).as_posix()
    if not source_root.startswith('client/') or '..' in Path(source_root).parts:
        raise ValueError('Source root must be a repository-relative client directory')
    if not re.fullmatch(r'[A-Za-z0-9_.]+', a.assembly):
        raise ValueError('Invalid assembly name')
    out = Path(a.out).resolve()
    repo = Path(a.repo).resolve()
    if out.is_relative_to(repo):
        raise ValueError('Output must be outside the repository')
    out.mkdir(parents=True, exist_ok=True)
    src = out / 'src'
    tree = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', a.ref + '^{tree}']).decode().strip()
    if a.reuse_prepared:
        previous = json.loads((out / 'sources.json').read_text(encoding='utf-8'))
        if previous['tree'] != tree:
            raise ValueError('Prepared tree differs from requested tree')
        if previous.get('source_root', 'client/Assets/Scripts') != source_root:
            raise ValueError('Prepared source root differs from requested root')
        sources = [src / p for p in previous['sources']]
        for p in sources:
            if hashlib.sha256(p.read_bytes()).hexdigest() != previous['sources'][str(p.relative_to(src))]:
                raise ValueError('Prepared source changed: ' + str(p))
        excluded = [src / p for p in previous['excluded_assemblies']]
    else:
        extracted = []
        proc = subprocess.Popen(['git', '-C', str(repo), 'archive', tree, source_root], stdout=subprocess.PIPE)
        with tarfile.open(fileobj=proc.stdout, mode='r|') as archive:
            for member in archive:
                if not member.isfile() or not member.name.endswith(('.cs', '.asmdef')):
                    continue
                target = src / member.name
                if not target.resolve().is_relative_to(src.resolve()):
                    raise ValueError('Unsafe Git archive path')
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(member).read())
                extracted.append(target)
        proc.stdout.read()  # Drain tar padding before wait; never wait on a full pipe.
        if proc.wait() != 0:
            raise RuntimeError('git archive failed')
        root = src / source_root
        excluded = [p.parent for p in extracted if p.suffix == '.asmdef' and p.parent != root]
        sources = sorted(p for p in extracted if p.suffix == '.cs'
                         and not any(p.is_relative_to(d) for d in excluded)
                         and not any(part.endswith('~') for part in p.parts))
    report = {'tree': tree, 'repo': str(repo), 'source_root': source_root,
              'assembly': a.assembly, 'source_count': len(sources),
              'excluded_assemblies': [str(p.relative_to(src)) for p in excluded],
              'sources': {str(p.relative_to(src)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
              'references': [], 'compiled': False, 'working_tree_writes': False}
    (out / 'sources.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if a.prepare_only:
        print(json.dumps({k: report[k] for k in ['tree', 'source_count', 'compiled']}))
        return 0
    if not a.compiler or not a.allow_reference_root:
        raise ValueError('Compilation requires compiler and explicit dependency roots')
    allowed = [Path(p).resolve() for p in a.allow_reference_root]
    flags = []
    refs = out / 'refs'
    refs.mkdir(exist_ok=True)
    for line in Path(a.template_rsp).read_text(encoding='utf-8-sig').splitlines():
        if not line or line.endswith('.cs"'):
            continue
        if line.startswith(('-out:', '-refout:')):
            continue
        m = re.fullmatch(r'([-/](?:r|reference|analyzer|additionalfile):)"(.*)"', line)
        if m:
            original = Path(m[2]).resolve()
            supported = original.suffix.lower() == '.dll' or (
                'additionalfile:' in m[1] and original.name == a.assembly + '.UnityAdditionalFile.txt')
            if not supported or not any(original.is_relative_to(p) for p in allowed):
                raise ValueError('Unapproved dependency: ' + str(original))
            content = original.read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            # Roslyn's analyzer loader resolves assembly identities by filename.
            # Hash the directory, preserve each assembly/additional-file basename.
            copied = refs / digest[:12] / original.name
            copied.parent.mkdir(exist_ok=True)
            copied.write_bytes(content)
            report['references'].append({'source': str(original), 'snapshot': str(copied), 'sha256': digest})
            flags.append(m[1] + '"' + str(copied) + '"')
        elif 'C:/x3-project' in line or 'C:\\x3-project' in line:
            raise ValueError('Unexpected live repository input: ' + line)
        else:
            flags.append(line)
    flags += ['-out:"' + str(out / (a.assembly + '.dll')) + '"',
              '-refout:"' + str(out / (a.assembly + '.ref.dll')) + '"']
    flags += ['"' + str(p) + '"' for p in sources]
    rsp = out / (a.assembly + '.rsp')
    rsp.write_text('\n'.join(flags), encoding='utf-8')
    result = subprocess.run(['dotnet', 'exec', a.compiler, '@' + str(rsp)],
                            cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = result.stdout.decode('utf-8', errors='replace')
    (out / 'compile.log').write_bytes(result.stdout)
    report.update(compiled=True, exit_code=result.returncode,
                  errors=[l for l in log.splitlines() if re.search(r'\berror [A-Z]+\d+', l)],
                  compiler=a.compiler, rsp_sha256=hashlib.sha256(rsp.read_bytes()).hexdigest())
    (out / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'tree': tree, 'source_count': len(sources), 'exit': result.returncode,
                      'errors': len(report['errors']), 'report': str(out / 'result.json')}))
    return 0 if result.returncode == 0 and not report['errors'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
