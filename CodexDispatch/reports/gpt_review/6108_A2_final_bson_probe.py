import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
out = root / '6108_A2_final_bson_checks'
out.mkdir(exist_ok=True)
head = 'cdad94ef7653e785fc57cccd40d6247bcb62b0c1'
package_path = 'server/LocalPackages/mongodb.bson/3.4.7/mongodb.bson.3.4.7.nupkg'
package = subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', head + ':' + package_path])
with zipfile.ZipFile(io.BytesIO(package)) as archive:
    dll = archive.read('lib/net6.0/MongoDB.Bson.dll')
(out / 'MongoDB.Bson.dll').write_bytes(dll)
for rel in ['client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs',
            'client/Assets/TFWCore/Script/Common/Attribute/BsonModelAttribute.cs']:
    (out / Path(rel).name).write_bytes(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', head + ':' + rel]))
program = r'''
using System; using System.Collections.Generic; using DataModel;
using MongoDB.Bson; using MongoDB.Bson.Serialization; using MongoDB.Bson.Serialization.Conventions; using MongoDB.Bson.Serialization.Attributes;
public class LegacyPurchase { public string token; public long preparedAt; }
public static class BsonProbe {
    static void Need(bool value, string text) { if (!value) throw new Exception(text); }
    public static void Main() {
        ConventionRegistry.Register("x3", new ConventionPack {
            new CamelCaseElementNameConvention(), new IgnoreExtraElementsConvention(true),
            new IgnoreIfDefaultConvention(true), new IgnoreIfEmptyConvention(true, true),
            new NamedIdMemberConvention(new[] {"ID", "Id", "id", "_id"}) }, t => true);
        var old = BsonSerializer.Deserialize<GiftCouponPackPurchase>(new BsonDocument { {"token", "123456"}, {"preparedAt", 1000L} });
        Need(!old.prePayCancelEligible, "historical BSON missing bool must default false");
        Console.WriteLine("PASS actual project BSON 3.4.7: historical missing field defaults false");
        var p = new GiftCouponPackPurchase { token = "cp1:0123456789abcdef0123456789abcdef:1", requestID = "0123456789abcdef0123456789abcdef", preparedAt = 1000, prePayCancelEligible = true };
        var data = new GiftData(); data.couponPackPurchases.Add(p.token, p);
        var fresh = data.ToBsonDocument(configurator: b => b.SerializationTargets = SerializationTargets.DB);
        var restored = BsonSerializer.Deserialize<GiftData>(fresh);
        Need(restored.couponPackPurchases[p.token].prePayCancelEligible, "DB parent dictionary must persist true");
        Console.WriteLine("PASS actual parent DB-target dictionary roundtrip preserves fresh true");
        p.prePayCancelEligible = false;
        var reused = data.ToBsonDocument(configurator: b => b.SerializationTargets = SerializationTargets.DB);
        Need(!reused["couponPackPurchases"].AsBsonDocument[p.token].AsBsonDocument.Contains("prePayCancelEligible"), "default false omitted by actual project conventions");
        Need(!BsonSerializer.Deserialize<GiftData>(reused).couponPackPurchases[p.token].prePayCancelEligible, "reused false remains false after reload");
        Console.WriteLine("PASS reused false omitted and reloads false under IgnoreIfDefault");
        var client = data.ToBsonDocument(configurator: b => b.SerializationTargets = SerializationTargets.Client);
        Need(!client.Contains("couponPackPurchases"), "server-only authorization records must not leak to client BSON");
        Console.WriteLine("PASS DB-only purchase dictionary absent from client serialization");
        var oldReader = BsonSerializer.Deserialize<LegacyPurchase>(p.ToBsonDocument().Add("futureField", true));
        Need(oldReader.token == p.token, "project ignore-extra convention preserves old reader compatibility");
        Console.WriteLine("PASS project IgnoreExtraElements ignores unknown field for legacy reader (rollback may discard eligibility conservatively)");
    }
}
'''
(out / 'BsonProbe.cs').write_text(program, encoding='utf-8')
sdk = subprocess.check_output(['dotnet', '--list-sdks'], text=True, encoding='utf-8').strip().splitlines()[-1]
version, base = re.match(r'^(\S+) \[(.*)\]$', sdk).groups()
csc = Path(base) / version / 'Roslyn/bincore/csc.dll'
refs = sorted((Path(base).parent / 'packs/Microsoft.NETCore.App.Ref').glob('8.*/ref/net8.0'))[-1]
lines = ['-target:exe', '-nologo', '-langversion:9.0', '-nostdlib+', f'-out:"{out / "BsonProbe.dll"}"', f'-r:"{out / "MongoDB.Bson.dll"}"']
lines += [f'-r:"{p}"' for p in refs.glob('*.dll')] + [f'"{p}"' for p in out.glob('*.cs')]
(out / 'compile.rsp').write_text('\n'.join(lines), encoding='utf-8')
result = subprocess.run(['dotnet', str(csc), '@' + str(out / 'compile.rsp')], capture_output=True, text=True, encoding='utf-8', errors='replace')
(out / 'compile.log').write_text(result.stdout + result.stderr, encoding='utf-8')
result.check_returncode()
(out / 'BsonProbe.runtimeconfig.json').write_bytes((root / '6108_A_checks/CouponPrePayCancellation.runtimeconfig.json').read_bytes())
result = subprocess.run(['dotnet', str(out / 'BsonProbe.dll')], capture_output=True, text=True, encoding='utf-8', errors='replace')
(out / 'run.log').write_text(result.stdout + result.stderr, encoding='utf-8')
print(result.stdout + result.stderr)
result.check_returncode()
(out / 'evidence.json').write_text(json.dumps({'head':head, 'package_path':package_path,
    'package_sha256':hashlib.sha256(package).hexdigest(), 'bson_dll_sha256':hashlib.sha256(dll).hexdigest(),
    'compile_exit':0, 'run_exit':0, 'scope':'actual model + project pinned custom BSON + project conventions; no live Mongo, Unity or full main/Hotfix build'}, indent=2), encoding='utf-8')
