"""Prepare isolated future build source only, preserving disk and NDK safeguards."""
from pathlib import Path
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
old=(KB/'scripts/android_original_preview/AndroidOriginalBuild.cs').read_text(encoding='utf-8-sig')
s=old.replace('using CompetitorOriginalPreview;', 'using LAOriginalAuraPreview;').replace('public static class AndroidOriginalBuild','public static class AuraStandardBuild')
start=s.index('    [Serializable] class SourceManifest');end=s.index('    [Serializable] class BuildState')
s=s[:start]+s[end:]
s=s.replace('public long freeBytesBefore; public string[] timelineSourceAsmdefs;', 'public long freeBytesBefore; public long requiredFreeBytes = 3L * 1024 * 1024 * 1024; public bool sourceReady, packageReady; public string[] timelineSourceAsmdefs;')
s=s.replace('Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APK")','Environment.GetEnvironmentVariable("AURA_PREVIEW_APK")').replace('"CompetitorOriginalPreview.apk"','"LAOriginalAuraStandard.apk"')
s=s.replace('state.freeBytesBefore < 4L * 1024 * 1024 * 1024','state.freeBytesBefore < state.requiredFreeBytes').replace('required 4GiB','required 3GiB')
start=s.index('            string source = Environment.GetEnvironmentVariable(');end=s.index('            string streaming =',start)
s=s[:start]+r'''            string source = Environment.GetEnvironmentVariable("AURA_PREVIEW_CONFIG");
            if (string.IsNullOrEmpty(source)) source = @"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_主城特效原链\标准播放器\default_probe.json";
            var config = JsonUtility.FromJson<ViewerConfig>(File.ReadAllText(source)); var verified = AuraVerifiedSources.Get();
            var root = verified.roots.SingleOrDefault(r => r.assetPath == config.prefabPath && r.rootPathId == config.rootPathId);
            if (root == null) throw new Exception("Only the exact three original FX roots are allowed");
            state.sourceReady = root.sourceReady; state.packageReady = root.packageReady && verified.bundles.All(b => b.ready);
            if (!state.sourceReady) throw new Exception("Source not ready: " + string.Join("; ", root.readinessReasons));
            if (!state.packageReady) throw new Exception("Original package closure not ready; missing: " + string.Join("; ", verified.bundles.Where(b => !b.ready).Select(b => b.bundle).ToArray()));
            if (config.bundles == null || config.bundles.Length != verified.bundles.Length || config.bundles.Select(b => b.bundle).Distinct().Count() != verified.bundles.Length) throw new Exception("Full exact original dependency list required");
            config.captureRequested = false;
'''.replace('\\','\\')+s[end:]
s=s.replace('"original-preview"','"la-aura-standard"').replace('foreach (var b in manifest.bundles)','foreach (var b in config.bundles)')
s=s.replace('''                string from = Path.Combine(Path.GetDirectoryName(source), b.relativePath), to = Path.Combine(streaming, b.relativePath);''','''                var original = verified.bundles.SingleOrDefault(item => item.bundle == b.bundle);
                if (original == null || original.relativePath != b.relativePath || original.sha256 != b.sha256) throw new Exception("Unverified source dependency entry: " + b.bundle);
                string from = original.sourcePath, to = Path.Combine(streaming, original.relativePath);
                if (!File.Exists(from)) throw new Exception("Original dependency file missing: " + b.bundle);''')
start=s.index('            var config = new ViewerConfig');end=s.index('            File.WriteAllText(Path.Combine(streaming, "config.json")',start)
s=s[:start]+s[end:]
s=s.replace('"OriginalBundlePlayer").AddComponent<OriginalBundlePlayer>()','"OriginalAuraBundlePlayer").AddComponent<OriginalAuraBundlePlayer>()').replace('Assets/OriginalAndroidPreview.unity','Assets/LAOriginalAuraStandard.unity')
s=s.replace('Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APP_VERSION") ?? "0.1.0"','Environment.GetEnvironmentVariable("AURA_PREVIEW_APP_VERSION") ?? "0.7.0"').replace('Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APP_CODE")','Environment.GetEnvironmentVariable("AURA_PREVIEW_APP_CODE")').replace('? versionCode : 1','? versionCode : 7')
assert 'finally' in s and 'ndkPreferenceRestored' in s and 'state.requiredFreeBytes' in s
assert 'manifest.' not in s and 'OriginalBundlePlayer>()' not in s
out=KB/'scripts/android_original_preview/aura_standard_v1/Editor';out.mkdir(exist_ok=True)
(out/'AuraStandardBuild.cs').write_text(s,encoding='utf-8',newline='')
print('Future-only independent Builder prepared; D-only, 3GiB, true Timeline sources, NDK preference finally restoration. No build invoked.')
