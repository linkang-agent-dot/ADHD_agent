"""Read-only source comparison; writes only v4 delivery metadata/diff."""
import difflib
import hashlib
import json
from pathlib import Path

root = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
here = Path(__file__).resolve().parent
old = root / 'scripts/android_original_preview/v3/OriginalBundlePlayer.cs'
new = root / 'scripts/android_original_preview/v4/OriginalBundlePlayer.cs'
a, b = old.read_text(encoding='utf-8-sig'), new.read_text(encoding='utf-8-sig')
assert 'particle.renderMode != ParticleSystemRenderMode.None' in b
assert 'if (system.trails.enabled) ValidateRequiredMaterial(particle, particle.trailMaterial, "trail");' in b
assert 'foreach (var material in renderer.sharedMaterials) ValidateRequiredMaterial(renderer, material, "serialized");' in b
start, end = '// BEGIN_PURE_FRAME_COUNT', '// END_PURE_FRAME_COUNT'
assert a[a.index(start):a.index(end)] == b[b.index(start):b.index(end)]
assert a.count('new RootSpec(') == b.count('new RootSpec(') == 4
diff = ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), fromfile='v3/OriginalBundlePlayer.cs', tofile='v4/OriginalBundlePlayer.cs'))
(here/'OriginalBundlePlayer.patch').write_text(diff, encoding='utf-8', newline='')
report = dict(result='PASS', scope='Static only: actual particle main/trail selection, strict other-renderer checks, four roots and frame-count method preserved; v4 not compiled or run', source=str(new), source_sha256=hashlib.sha256(new.read_bytes()).hexdigest(), baseline_sha256=hashlib.sha256(old.read_bytes()).hexdigest(), source_evidence=str(root/'美术资产/LA_游戏展示资源链/1005_幽灵空材质槽核查.json'))
(here/'静态核验.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
