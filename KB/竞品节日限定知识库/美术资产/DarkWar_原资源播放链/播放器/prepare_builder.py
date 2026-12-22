"""Adapt the already verified LA Editor build entry without touching that source."""
from pathlib import Path

root=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
old=(root/'scripts/android_original_preview/AndroidOriginalBuild.cs').read_text(encoding='utf-8-sig')
text=old.replace('using CompetitorOriginalPreview;', 'using DarkWarOriginalPreview;').replace('public static class AndroidOriginalBuild', 'public static class DwAndroidOriginalBuild')
start=text.index('    [Serializable] class SourceManifest')
stop=text.index('    [Serializable] class BuildState')
text=text[:start]+text[stop:]
text=text.replace('colorSpace = "Gamma"','colorSpace = "Linear"').replace('; public string[] timelineSourceAsmdefs;', ';')
text=text.replace('Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APK")','Environment.GetEnvironmentVariable("DW_PREVIEW_APK")')
text=text.replace('"CompetitorOriginalPreview.apk"','"DwOriginalPreview.apk"')
start=text.index('            state.timelineSourceAsmdefs =')
stop=text.index('            string streaming =',start)
text=text[:start]+r'''            string source = Environment.GetEnvironmentVariable("DW_PREVIEW_CONFIG");
            if (string.IsNullOrEmpty(source)) source = @"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\DarkWar_原资源播放链\播放器\default_probe.json";
            var config = JsonUtility.FromJson<ViewerConfig>(File.ReadAllText(source));
            if (config == null || config.bundles == null || config.bundles.Length != 18 || config.bundles.Select(b => b.bundle).Distinct().Count() != 18) throw new Exception("Expected 18 original DW target-graph bundles");
            if (!DwVerifiedSources.Roots().Any(r => r.key == config.rootKey && r.prefabPath == config.prefabPath && r.rootPathId == config.rootPathId)) throw new Exception("Unknown source root");
            config.captureRequested = false;
'''+text[stop:]
text=text.replace('"original-preview"','"dw-original-preview"').replace('foreach (var b in manifest.bundles)', 'foreach (var b in config.bundles)')
text=text.replace('Path.Combine(Path.GetDirectoryName(source), b.relativePath)', 'b.sourcePath')
start=text.index('            var config = new ViewerConfig')
stop=text.index('            File.WriteAllText(Path.Combine(streaming, "config.json")',start)
text=text[:start]+text[stop:]
text=text.replace('<assembly fullname=\\"Unity.Timeline\\" preserve=\\"all\\"/>','')
text=text.replace('"OriginalBundlePlayer").AddComponent<OriginalBundlePlayer>()','"DwOriginalBundlePlayer").AddComponent<DwOriginalBundlePlayer>()')
text=text.replace('Assets/OriginalAndroidPreview.unity','Assets/DwOriginalAndroidPreview.unity')
text=text.replace('PlayerSettings.bundleVersion = Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APP_VERSION") ?? "0.1.0";', 'PlayerSettings.bundleVersion = "0.6.0";')
text=text.replace('int versionCode; PlayerSettings.Android.bundleVersionCode = int.TryParse(Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APP_CODE"), out versionCode) ? versionCode : 1;', 'PlayerSettings.Android.bundleVersionCode = 6;')
text=text.replace('PlayerSettings.colorSpace = ColorSpace.Gamma', 'PlayerSettings.colorSpace = ColorSpace.Linear')
assert 'Unity.Timeline' not in text and 'manifest.' not in text
assert 'finally' in text and 'ndkPreferenceRestored' in text
(root/'scripts/dw_android_original_preview/Editor').mkdir(exist_ok=True)
(root/'scripts/dw_android_original_preview/Editor/DwAndroidOriginalBuild.cs').write_text(text,encoding='utf-8',newline='')
print('Generated independent Editor build entry from the verified NDK-finally build implementation; no Unity launched.')
