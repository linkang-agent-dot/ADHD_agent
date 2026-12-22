"""Validate root417's distinct original sorter layers per component; keep original Start behavior."""
from pathlib import Path
import json,hashlib
p=Path(__file__).with_name('ss_visibility_v11_prepare_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig').replace('N201_1440','M417_1927').replace('v11','v23').replace('v10','v22').replace('1.1','2.3').replace('1.0','2.2').replace('bundleVersionCode=12','bundleVersionCode=24').replace('bundleVersionCode=11','bundleVersionCode=23').replace('V10','V22').replace('len(ids)==10','len(ids)==1')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';f=P/'Assets/Preview/SsNativePlayer.cs';code=f.read_text(encoding='utf-8')
old='[Serializable] public class Request {';assert code.count(old)==1;code=code.replace(old,'[Serializable] public class OriginalSorterExpected {public string path,className,layer;}\n '+old+'public OriginalSorterExpected[] originalSorters;')
old='void CheckOriginalSortingBindings(){CheckOriginalEffectBindings();';assert code.count(old)==1;code=code.replace(old,old+'if(cfg.originalSorters!=null&&cfg.originalSorters.Length!=cfg.expectedOriginalSorters)throw new Exception("Original per-component sorter inventory mismatch");')
old='if(layer!=cfg.originalSortingLayer)throw new Exception("Original sorting field binding mismatch");';assert code.count(old)==1
new='if(cfg.originalSorters!=null){var expected=cfg.originalSorters.Where(b=>b.path==PathOf(m.transform)&&b.className==t.Name).ToArray();if(expected.Length!=1||expected[0].layer!=layer)throw new Exception("Original per-component sorting field binding mismatch");}else if(layer!=cfg.originalSortingLayer)throw new Exception("Original sorting field binding mismatch");'
code=code.replace(old,new);f.write_text(code,encoding='utf-8')
semantic=P/'outputs/v23/semantic-source.json';proof=json.loads(semantic.read_text(encoding='utf-8-sig'));proof.update(only_host_change='Add exact417 allowlist, version and per-transform original sorting field validation. Original sorter Start/renderer behavior, Night source, source assets, time and camera unchanged.',source_sorter_audit=str(E/'批量303/前段Visibility_M417_1927/原排序逐组件字段绑定.json'))
proof['source_files']={str(q.relative_to(P)):hashlib.sha256(q.read_bytes()).hexdigest() for q in (P/'Assets').rglob('*') if q.is_file() and q.suffix in ('.cs','.asmdef','.xml')};semantic.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'launcher':str(E/'build_ss_host_v23.ps1'),'scope':['29200417'],'original_sorter_runtime_behavior_changed':False,'per_component_source_field_validation_added':True},ensure_ascii=False))
