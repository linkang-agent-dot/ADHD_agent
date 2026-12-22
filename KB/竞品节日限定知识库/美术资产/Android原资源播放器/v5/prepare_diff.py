"""Narrow v4 -> v5 comparison; no Unity or device operations."""
import difflib
import hashlib
import json
from pathlib import Path

root = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
here = Path(__file__).resolve().parent
old = root/'scripts/android_original_preview/v4/OriginalBundlePlayer.cs'
new = root/'scripts/android_original_preview/v5/OriginalBundlePlayer.cs'
a, b = old.read_text(encoding='utf-8-sig'), new.read_text(encoding='utf-8-sig')
assert 'if (!particle.gameObject.activeInHierarchy || !particle.enabled) return;' in b
assert '(system.emission.enabled || system.particleCount > 0)' in b
assert 'if (system.trails.enabled) ValidateRequiredMaterial(particle, particle.trailMaterial, "trail");' in b
assert 'foreach (var material in renderer.sharedMaterials) ValidateRequiredMaterial(renderer, material, "serialized");' in b
capture = b[b.index('bool CaptureFrame('):b.index('void EndCapture()')]
assert capture.index('if (!ValidateCurrentFrameMaterials()) return false;') < capture.index('view.Render()') < capture.index('File.WriteAllBytes(')
start, end = '// BEGIN_PURE_FRAME_COUNT', '// END_PURE_FRAME_COUNT'
assert a[a.index(start):a.index(end)] == b[b.index(start):b.index(end)]
assert a.count('new RootSpec(') == b.count('new RootSpec(') == 4
(here/'OriginalBundlePlayer.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), fromfile='v4/OriginalBundlePlayer.cs', tofile='v5/OriginalBundlePlayer.cs')), encoding='utf-8', newline='')
report = dict(result='PASS', scope='Static actual-draw-state conditions, strict nonparticle validation, per-frame check before Render/PNG, four roots and frame-count function unchanged; no v5 compile/device run', source=str(new), source_sha256=hashlib.sha256(new.read_bytes()).hexdigest(), baseline_sha256=hashlib.sha256(old.read_bytes()).hexdigest(), source_evidence=str(root/'美术资产/LA_游戏展示资源链/1013_原生空材质容器核查.json'))
(here/'静态核验.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
