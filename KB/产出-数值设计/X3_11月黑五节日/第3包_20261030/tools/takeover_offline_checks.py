"""Rebuild takeover evidence from one index tree, without writing the shared Unity project."""
import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding='utf-8')
p = argparse.ArgumentParser()
p.add_argument('action', choices=['export', 'client'])
p.add_argument('--repo', type=Path, required=True)
p.add_argument('--out', type=Path, required=True)
p.add_argument('--unity-project', type=Path, default=Path(r'C:\x3-project\client'))
a = p.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
if a.action == 'export':
    exporter = a.repo / 'gdconfig/Tools/table_exporter'
    os.chdir(exporter)
    sys.path.insert(0, str(exporter))
    import ExportTable
    import Const
    Const.OUTPUT_TABLE_CFG_I18N_PARTIAL = str(a.out / 'CfgProtoTextEx.cs')
    Const.OUTPUT_DEPEND_RES_FILE_PATH = str(a.out / 'tableResInfo.txt')
    ExportTable.export_tables(str(a.out / 'export'), str(a.repo / 'gdconfig/tsv'), [])
    print('OFFICIAL_EXPORT_PASS')
else:
    tree = subprocess.check_output(['git', 'write-tree'], cwd=a.repo, text=True).strip()
    data = subprocess.check_output(['git', 'archive', tree, 'client/Assets/Scripts'], cwd=a.repo)
    baseline = a.out / ('source-' + tree[:12])
    baseline.mkdir(exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(baseline, filter='data')
    ns = {'m': 'http://schemas.microsoft.com/developer/msbuild/2003'}
    project = ET.parse(a.unity_project / 'GameMainLogic.csproj')
    sources = []
    for file in (baseline / 'client/Assets/Scripts').rglob('*.cs'):
        rel = file.relative_to(baseline / 'client')
        if any(x.endswith('~') for x in rel.parts) or 'Editor' in rel.parts:
            continue
        if 'CSShared/Map/Common/Libs/' in rel.as_posix() or 'Utils/Triangle/' in rel.as_posix():
            continue
        sources.append(file)
    refs = []
    for node in project.findall('.//m:Reference/m:HintPath', ns):
        file = Path(node.text)
        if not file.is_absolute():
            file = a.unity_project / file
        if not file.exists():
            raise FileNotFoundError(file)
        refs.append(file)
    for node in project.findall('.//m:ProjectReference', ns):
        file = a.unity_project / 'Library/ScriptAssemblies' / (node.find('m:Name', ns).text + '.dll')
        if not file.exists():
            raise FileNotFoundError(file)
        refs.append(file)
    args = ['-noconfig', '-nostdlib+', '-target:library', '-langversion:9.0', '-unsafe',
            '-define:' + project.find('.//m:DefineConstants', ns).text,
            '-out:' + str(a.out / 'GameMainLogic.dll')]
    args += ['-analyzer:"' + n.get('Include') + '"' for n in project.findall('.//m:Analyzer', ns) if Path(n.get('Include')).exists()]
    args += ['-r:"' + str(f) + '"' for f in refs] + ['"' + str(f) + '"' for f in sources]
    rsp = a.out / 'client.rsp'
    rsp.write_text('\n'.join(args), encoding='utf-8')
    unity = Path(r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data')
    with (a.out / 'client_compile.log').open('w', encoding='utf-8') as log:
        result = subprocess.run([str(unity / 'NetCoreRuntime/dotnet.exe'), str(unity / 'DotNetSdkRoslyn/csc.dll'), '@' + str(rsp)], stdout=log, stderr=subprocess.STDOUT)
    scripts_tree = subprocess.check_output(['git', 'rev-parse', tree + ':client/Assets/Scripts'], cwd=a.repo, text=True).strip()
    summary = {'exit_code': result.returncode, 'tree': tree, 'scripts_tree': scripts_tree, 'sources': len(sources), 'references': len(refs), 'source': str(baseline)}
    (a.out / 'client_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary))
    sys.exit(result.returncode)
