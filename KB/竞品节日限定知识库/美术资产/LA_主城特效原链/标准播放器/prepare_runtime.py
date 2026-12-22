"""Derive a separate three-aura source from frozen LA v5; never edits that baseline."""
import difflib
import re
from pathlib import Path
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库'); HERE=Path(__file__).resolve().parent
BASE=KB/'scripts/android_original_preview/v5/OriginalBundlePlayer.cs'
OUT=KB/'scripts/android_original_preview/aura_standard_v1/OriginalAuraBundlePlayer.cs'
a=BASE.read_text(encoding='utf-8-sig');s=a
s=s.replace('using System.IO;','using System.IO;\nusing System.Text;').replace('namespace CompetitorOriginalPreview','namespace LAOriginalAuraPreview').replace('public sealed class OriginalBundlePlayer','public sealed class OriginalAuraBundlePlayer')
start=s.index('    [Serializable] public class BundleSpec');end=s.index('    [Serializable] public class ViewerConfig')
s=s[:start]+'''    [Serializable] public class BundleSpec { public string bundle, relativePath, sha256, sourcePath; public bool ready; public long bytes; }
    [Serializable] public class SourceSet { public RootSpec[] roots; public BundleSpec[] bundles; }
    [Serializable] public class RootSpec
    {
        public string skinId, assetKey, rootBundle, assetPath, rootPathId, timelineName;
        public int nodes, particles, particleRenderers, animators, directors, monos, meshes, skinnedMeshes, controlTracks, controlClips;
        public bool sourceReady, packageReady;
        public string[] readinessReasons, packageReadinessReasons, requiredBundles;
    }
'''+s[end:]
s=s.replace('public double expectedDuration = 10.666666666666666;', 'public double observationSeconds = 8; // Only used by the original root with no Director.')
s=s.replace('public bool capture_requested, game_presentation_accepted = false;', '''public bool capture_requested, game_presentation_accepted = false;
        public bool source_ready, package_ready, game_camera_verified = false, game_pairing_verified = false, complete_game_scope = false;
        public string preview_scope = "Original FX alone; no castle pairing. Game-specific mount/framing unverified.", period_source;
        public int native_node_count, attached_mono_count;
        public List<string> original_animator_state = new List<string>();''',1)
start=s.index('        // BEGIN_EXACT_WORLD_ROOTS');end=s.index('        // END_EXACT_WORLD_ROOTS')+len('        // END_EXACT_WORLD_ROOTS')
s=s[:start]+'        static readonly SourceSet Verified = AuraVerifiedSources.Get();'+s[end:]
s=s.replace('frameCase = selectedRoot.assetKey + "_world"','frameCase = selectedRoot.skinId + "_" + selectedRoot.assetKey')
s=s.replace('byte[] bytes = request.downloadHandler.data;\n                        if (Hash(bytes) != entry.sha256) throw new IOException("Source SHA256 mismatch");', '''byte[] bytes = request.downloadHandler.data;
                        if (Hash(bytes) != entry.sha256) throw new IOException("Source SHA256 mismatch");
                        if (bytes.Length >= 15 && Encoding.ASCII.GetString(bytes, 0, 15) == "UnityRawUnityFS")
                        { byte[] payload = new byte[bytes.Length - 8]; Buffer.BlockCopy(bytes, 8, payload, 0, payload.Length); bytes = payload; }
                        if (bytes.Length < 7 || Encoding.ASCII.GetString(bytes, 0, 7) != "UnityFS") throw new IOException("Unknown original bundle header");''')
s=s.replace('''            int count = cycle ? CycleFrameCount(director.duration, config.fps) : 1;
            sequence = new SequenceInfo { mode = cycle ? "full_original_timeline" : "single_original_camera_frame", fps = config.fps,
                expected_frames = count, timeline_duration_seconds = director.duration };''','''            double period = director != null ? director.duration : config.observationSeconds;
            int count = cycle ? CycleFrameCount(period, config.fps) : 1;
            sequence = new SequenceInfo { mode = !cycle ? "single_original_fx_frame" : director != null ? "full_original_timeline" : "native_particle_observation_interval", fps = config.fps,
                expected_frames = count, timeline_duration_seconds = director != null ? director.duration : 0 };''')
s=s.replace('''double next = cycle ? (index + 1 < count ? (index + 1) / (double)config.fps : director.duration) : 0;''','''double next = cycle ? (index + 1 < count ? (index + 1) / (double)config.fps : period) : 1.0 / config.fps;''')
s=s.replace('cycle ? "Full original Timeline sampled" : "One original-camera diagnostic frame captured"', 'cycle ? (director != null ? "Full actual original Director interval sampled" : "Native particle observation interval sampled; not a game cycle") : "One original-FX frame captured"')
def replace_method(start,end,new):
    global s
    i=s.index(start);j=s.index(end,i);s=s[:i]+new+s[j:]
replace_method('        bool ReadConfig(string text)','        void PrepareProbe()', '''        bool ReadConfig(string text)
        {
            try
            {
                config = JsonUtility.FromJson<ViewerConfig>(text);
                if (config == null || config.bundles == null || config.bundles.Length != Verified.bundles.Length || config.bundles.Select(b => b.bundle).Distinct().Count() != Verified.bundles.Length) throw new Exception("Expected the complete exact cached source dependency list");
                string path = string.IsNullOrEmpty(config.prefabPath) ? config.rootAssetPath : config.prefabPath;
                selectedRoot = Verified.roots.SingleOrDefault(r => r.assetPath == path && r.rootPathId == config.rootPathId);
                if (selectedRoot == null) throw new Exception("Only original 2004/2005/2007 FX roots are allowed; no Spine roots or arbitrary castle pairing");
                probe.expected_root = selectedRoot; probe.capture_requested = config.captureRequested;
                probe.source_ready = selectedRoot.sourceReady; probe.package_ready = selectedRoot.packageReady;
                if (!selectedRoot.sourceReady) throw new Exception("Source not ready: " + string.Join("; ", selectedRoot.readinessReasons));
                if (!selectedRoot.packageReady) throw new Exception("Package closure not ready: " + string.Join("; ", selectedRoot.packageReadinessReasons));
                foreach (var entry in config.bundles)
                {
                    var original = Verified.bundles.SingleOrDefault(b => b.bundle == entry.bundle);
                    if (original == null || !original.ready || entry.relativePath != original.relativePath || entry.sha256 != original.sha256) throw new Exception("Unknown/missing/unverified original dependency: " + entry.bundle);
                    if (entry.relativePath.Contains("..") || Path.IsPathRooted(entry.relativePath)) throw new Exception("Unsafe source relative path");
                }
                if (string.IsNullOrEmpty(config.captureMode)) config.captureMode = "single";
                if (config.captureMode != "single" && config.captureMode != "cycle") throw new Exception("captureMode must be single or cycle");
                if (config.fps < 1 || config.fps > 60 || config.resolution < 512 || config.resolution > SystemInfo.maxTextureSize) throw new Exception("Unsupported sample rate/resolution");
                if (config.cameraDistance < 50 || config.cameraDistance > 2000 || float.IsNaN(config.cameraDistance)) throw new Exception("Camera distance outside source WorldCamera range");
                if (config.observationSeconds <= 0 || config.observationSeconds > 60 || double.IsNaN(config.observationSeconds) || double.IsInfinity(config.observationSeconds)) throw new Exception("Unsupported pure-PS observation interval");
                config.skinId = selectedRoot.skinId; config.rootBundle = selectedRoot.rootBundle; config.rootAssetPath = selectedRoot.assetPath;
                config.prefabPath = selectedRoot.assetPath; config.expectedRoot = selectedRoot;
                return true;
            }
            catch (Exception ex) { Fail(ex.Message); return false; }
        }

''')
replace_method('        void PrepareProbe()','        void ApplyOriginalWorldEnvironment()', '''        void PrepareProbe()
        {
            try
            {
                if (SystemInfo.graphicsDeviceType != GraphicsDeviceType.OpenGLES3) Fail("Expected Android original GLES3 platform");
                if (QualitySettings.activeColorSpace != ColorSpace.Gamma) Fail("Original LA 1.0.108 Player uses Gamma");
                AssetBundle source;
                if (!bundleBySource.TryGetValue(selectedRoot.rootBundle, out source)) throw new Exception("Exact original FX bundle not loaded");
                var original = source.LoadAsset<GameObject>(selectedRoot.assetPath);
                if (original == null) throw new Exception("Original FX root failed to load");
                actor = Instantiate(original); actor.name = original.name; // Keep all original TRS/materials/visibility.
                if (actor.name != selectedRoot.assetKey) Fail("Original FX root name mismatch");
                probe.actor_position = actor.transform.position; probe.actor_rotation = actor.transform.rotation; probe.actor_scale = actor.transform.localScale;
                var nodes = actor.GetComponentsInChildren<Transform>(true);
                foreach (var node in nodes) if (node.GetComponents<Component>().Any(c => c == null)) Fail("Unknown missing original component: " + NodePath(node));
                var systems = actor.GetComponentsInChildren<ParticleSystem>(true); var directors = actor.GetComponentsInChildren<PlayableDirector>(true);
                var animators = actor.GetComponentsInChildren<Animator>(true); var monos = actor.GetComponentsInChildren<MonoBehaviour>(true);
                probe.native_node_count = nodes.Length; probe.attached_mono_count = monos.Length;
                probe.particle_count = systems.Length; probe.particle_renderer_count = actor.GetComponentsInChildren<ParticleSystemRenderer>(true).Length;
                probe.director_count = directors.Length; probe.animator_count = animators.Length;
                probe.mesh_renderer_count = actor.GetComponentsInChildren<MeshRenderer>(true).Length; probe.skinned_mesh_count = actor.GetComponentsInChildren<SkinnedMeshRenderer>(true).Length;
                if (nodes.Length != selectedRoot.nodes || systems.Length != selectedRoot.particles || probe.particle_renderer_count != selectedRoot.particleRenderers || directors.Length != selectedRoot.directors || animators.Length != selectedRoot.animators || monos.Length != selectedRoot.monos || probe.mesh_renderer_count != selectedRoot.meshes || probe.skinned_mesh_count != selectedRoot.skinnedMeshes) Fail("Exact original attached-component counts differ");
                foreach (var animator in animators)
                {
                    probe.original_animator_state.Add(NodePath(animator.transform) + " controller=" + (animator.runtimeAnimatorController != null ? animator.runtimeAnimatorController.name : "<none>") + " avatar=" + (animator.avatar != null ? animator.avatar.name : "<none>"));
                    if (animator.runtimeAnimatorController != null) Fail("Unexpected source Animator controller; original 2004 controller is null");
                }
                var managed = new HashSet<ParticleSystem>();
                if (selectedRoot.directors == 1 && directors.Length == 1)
                {
                    director = directors[0]; var timeline = director.playableAsset as TimelineAsset;
                    if (timeline == null || timeline.name != selectedRoot.timelineName) throw new Exception("Original standard Timeline did not deserialize/match");
                    probe.timeline_asset_name = timeline.name; probe.timeline_asset_type = timeline.GetType().FullName;
                    probe.director_source_update_mode = director.timeUpdateMode.ToString(); probe.director_source_wrap_mode = director.extrapolationMode.ToString();
                    int tracks = 0, clips = 0;
                    foreach (var track in timeline.GetOutputTracks())
                    {
                        if (track.GetType() != typeof(ControlTrack)) { Fail("Unknown original standard track: " + track.GetType().FullName); continue; }
                        tracks++;
                        foreach (var clip in track.GetClips())
                        {
                            var control = clip.asset as ControlPlayableAsset;
                            if (control == null) { Fail("Missing/nonstandard control asset: " + clip.displayName); continue; }
                            clips++; var target = control.sourceGameObject.Resolve(director);
                            if (target == null || control.prefabGameObject != null || !(target == actor || target.transform.IsChildOf(actor.transform))) { Fail("Unverified spawning/external/unresolved Control target: " + clip.displayName); continue; }
                            if (control.updateParticle) foreach (var system in target.GetComponentsInChildren<ParticleSystem>(true)) managed.Add(system);
                        }
                    }
                    if (tracks != selectedRoot.controlTracks || clips != selectedRoot.controlClips) Fail("Exact original Control track/clip counts differ");
                }
                else if (selectedRoot.directors != 0 || directors.Length != 0) Fail("Original Director count changed");
                foreach (var system in systems)
                {
                    if (system.subEmitters.enabled && system.subEmitters.subEmittersCount > 0) Fail("Original enabled sub-emitter ownership is unverified; do not disable it: " + NodePath(system.transform));
                    system.Pause(false);
                    if (!managed.Contains(system)) ambient.Add(system);
                }
                probe.timeline_managed_particles = managed.Count; probe.manually_managed_particles = ambient.Count;
                ApplyOriginalWorldEnvironment(); CreateOriginalWorldCamera();
                if (director != null)
                {
                    director.timeUpdateMode = DirectorUpdateMode.Manual; director.RebuildGraph(); director.time = 0; director.Evaluate();
                    if (double.IsNaN(director.duration) || double.IsInfinity(director.duration) || director.duration <= 0) Fail("Actual original Director.duration is invalid");
                    probe.timeline_duration = director.duration; probe.period_source = "actual runtime Director.duration; not the old six-second preview or static clip end";
                }
                else { probe.timeline_duration = 0; probe.period_source = "configured native-PS observation interval; no original Director/game cycle claim"; }
                ValidateCurrentFrameMaterials(); probe.renderers = ReadRendererStates();
                probe.warnings.Add("Original FX alone. No castle paired or fabricated; source WorldCamera formula is retained, but original FX mount/game framing/pairing have not been verified. complete_game_scope=false.");
            }
            catch (Exception ex) { Fail(ex.ToString()); }
        }

''')
s=s.replace('''            foreach (var renderer in actor.GetComponentsInChildren<Renderer>(true)) ValidateOriginalMaterials(renderer);''','''            foreach (var system in actor.GetComponentsInChildren<ParticleSystem>(true))
                if (system.subEmitters.enabled && system.subEmitters.subEmittersCount > 0) Fail("Current enabled sub-emitter ownership remains unverified: " + NodePath(system.transform));
            foreach (var renderer in actor.GetComponentsInChildren<Renderer>(true)) ValidateOriginalMaterials(renderer);''')
s=s.replace('''                director.time = time; director.Evaluate(); // Original Control Tracks exclusively own their particles.''','''                if (director != null) { director.time = time; director.Evaluate(); } // Original Control Tracks exclusively own their particles.''')
s=s.replace('''if (delta > 0 && system.gameObject.activeInHierarchy) system.Simulate''','''if (delta > 0 && system.gameObject.activeInHierarchy && system.main.playOnAwake) system.Simulate''')
s=s.replace('''+ "/original-preview/"''','''+ "/la-aura-standard/"''')
assert 'ExactWorldRoots' not in s and 'expectedDuration' not in s and 'selectedRoot.duration' not in s
assert 'director != null ? director.duration : config.observationSeconds' in s
OUT.write_text(s,encoding='utf-8',newline='')
(HERE/'v5到独立特效模板.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),s.splitlines(True),fromfile='v5/OriginalBundlePlayer.cs',tofile='aura_standard_v1/OriginalAuraBundlePlayer.cs')),encoding='utf-8',newline='')
print('Independent aura runtime source prepared from frozen v5. No compile/Editor/device operations.')
