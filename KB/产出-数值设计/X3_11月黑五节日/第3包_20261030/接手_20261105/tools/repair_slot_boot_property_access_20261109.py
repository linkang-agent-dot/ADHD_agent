from pathlib import Path
T=Path(__file__).resolve().parent
p=T/'restore_slot_boot_memory_20261109.py';s=p.read_text(encoding='utf-8')
old='if(f==null)throw new System.Exception("Missing field");f.SetValue(boot,pair.Value.ToObject(f.FieldType));'
new='if(f!=null)f.SetValue(boot,pair.Value.ToObject(f.FieldType));else{var prop=boot.GetType().GetProperty(pair.Key,System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic);if(prop==null)throw new System.Exception("Missing member "+pair.Key);var value=prop.GetValue(boot);if(!Newtonsoft.Json.Linq.JToken.DeepEquals(Newtonsoft.Json.Linq.JToken.FromObject(value),pair.Value)){if(!prop.CanWrite)throw new System.Exception("Read-only property differs "+pair.Key);prop.SetValue(boot,pair.Value.ToObject(prop.PropertyType));}}'
assert s.count(old)==1;p.write_text(s.replace(old,new),encoding='utf-8')
p=T/'verify_slot_shared_editor_restored_20261109.py';s=p.read_text(encoding='utf-8')
old='if(field==null)throw new System.Exception("Boot field missing "+pair.Key);var value=field.GetValue(actual);'
new='var prop=actual.GetType().GetProperty(pair.Key,System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic);if(field==null&&prop==null)throw new System.Exception("Boot member missing "+pair.Key);var value=field!=null?field.GetValue(actual):prop.GetValue(actual);'
assert s.count(old)==1;p.write_text(s.replace(old,new),encoding='utf-8')
print('Boot restore/verify now distinguish fields and read-only properties')
