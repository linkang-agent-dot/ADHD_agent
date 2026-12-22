"""执行真实背包列表片段与未改的钓鱼数量方法；库存为合成夹具，非实机证据。"""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
TASK = Path(__file__).parent
WT = Path("C:/x3p-wt-fish-bag-hide-df-1125")
OUT = Path("D:/CodexEvidence/FishingBagHide_20261125/list_replay")
OUT.mkdir(parents=True, exist_ok=True)
REL = "client/Assets/Scripts/UI/Warehouse/UIWarehouse.cs"
UNITY = Path("C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data")


def run(args, **kwargs):
    return subprocess.run(args, text=True, encoding="utf-8", errors="replace", check=True, **kwargs)


def table(name):
    text = (WT / "gdconfig/tsv" / name).read_text(encoding="utf-8-sig")
    header = list(csv.reader(io.StringIO(text), delimiter="\t"))[5]
    return [dict(zip(header, line.split("\t"))) for line in text.splitlines()
            if line.split("\t")[0].isdigit()]


before = run(["git", "-C", str(WT), "show", "origin/dev_festival:" + REL], capture_output=True).stdout
after_bytes = (WT / REL).read_bytes()
after = after_bytes.decode("utf-8-sig")
activity = (WT / "client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.FishingGame.cs").read_text(encoding="utf-8-sig")
fish = table("ActvFishingGameFish__ActvFishingGameFish.tsv")
assert len(fish) == 64
fish_pairs = [(int(row["ID"]), int(row["ItemID"])) for row in fish]
fish_items = {item for _, item in fish_pairs}
controls = [9201070, 9201071, 9201077, 1002, 11001]
assert not fish_items.intersection(controls)
quantities = {item: i + 1 for i, (_, item) in enumerate(fish_pairs)}
quantities.update({item: 100 + i for i, item in enumerate(controls)})
quantities[1700] = 1999


def block(text):
    start = text.index("            var items = bag.GetStorageItems(curType);")
    end = text.index("            switch (curType)", start)
    return text[start:end]


def warehouse(name, text):
    return """public class %s {
    readonly StorageMeta bag; readonly int curType=3;
    readonly List<ItemData> mItemDatas=new List<ItemData>();
    readonly IReadOnlyList<int> ac;
    public %s(StorageMeta value,IReadOnlyList<int> allow=null){bag=value;ac=allow;}
    IReadOnlyList<int> GetACUsableItems(){return ac;}
    bool ContainsID(IReadOnlyList<int> values,int id){return values.Contains(id);}
    public void Refresh(){%s}
    public List<int> IDs(){return mItemDatas.Select(x=>x.cfgID).ToList();}
}
""" % (name, name, block(text))


count_methods = "\n".join(line.strip() for line in activity.splitlines()
                          if "public long GetFishingGameItemCount(" in line or "public long GetFishingGameFishCount(" in line)
assert count_methods.count("public long") == 2
setup = "\n".join("CActvFishingGameFish.Instance.Configs[%d]=new FishCfg{ID=%d,ItemID=%d};" % (f, f, item)
                    for f, item in fish_pairs)
inventory_setup = "\n".join("storage.Items[%d]=new ItemData{cfgID=%d,itemNum=%d};" % (item, item, qty)
                              for item, qty in quantities.items())
source = """using System; using System.Collections.Generic; using System.Linq; using GameCommon.Pool;
public class ItemData { public int cfgID; public long itemNum; }
public class FishCfg {public int ID; public int ItemID;}
public static class ResID {public const int GOLD_BRICK=1700;}
public class CActvFishingGameFish {
 public static CActvFishingGameFish Instance=new CActvFishingGameFish();
 public Dictionary<int,FishCfg> Configs=new Dictionary<int,FishCfg>();
 public static FishCfg I(int id){FishCfg f;return Instance.Configs.TryGetValue(id,out f)?f:null;}
}
public class StorageMeta {
 public Dictionary<long,ItemData> Items=new Dictionary<long,ItemData>();
 public Dictionary<long,ItemData> GetStorageItems(long type){return Items;}
 public long GetItemNum(int item){return Items.Values.Where(x=>x!=null&&x.cfgID==item).Sum(x=>x.itemNum);}
}
public class ActivityMeta {
 readonly StorageMeta storage; public ActivityMeta(StorageMeta value){storage=value;}
 T GetMeta<T>() where T:class{return storage as T;}
%s
}
namespace GameCommon.Pool {
 public static class HashSetPool<T>{public static IDisposable Get(out HashSet<T> value){value=new HashSet<T>();return new Lease(value);}
 class Lease:IDisposable{readonly HashSet<T> value;public Lease(HashSet<T> v){value=v;}public void Dispose(){value.Clear();}}}
}
%s
%s
class Program {
 static void Main(){
 var storage=new StorageMeta(); %s
 %s
 storage.Items[-1]=null;
 var counts=new ActivityMeta(storage);
 var old=new BeforeWarehouse(storage); var current=new AfterWarehouse(storage);
 old.Refresh();current.Refresh();
 foreach(var f in CActvFishingGameFish.Instance.Configs.Values){Console.WriteLine("FISH|"+f.ID+"|"+f.ItemID+"|"+old.IDs().Contains(f.ItemID)+"|"+current.IDs().Contains(f.ItemID)+"|"+counts.GetFishingGameFishCount(f.ID));}
 foreach(var id in new[]{9201070,9201071,9201077,1002,11001,1700}){Console.WriteLine("CONTROL|"+id+"|"+old.IDs().Contains(id)+"|"+current.IDs().Contains(id)+"|"+storage.GetItemNum(id));}
 Console.WriteLine("CONTROL_ORDER|"+String.Join(",",current.IDs()));
 var ac=new AfterWarehouse(storage,new[]{9201038,9201070});ac.Refresh();Console.WriteLine("AC|"+String.Join(",",ac.IDs()));
 CActvFishingGameFish.Instance.Configs[999]=new FishCfg{ID=999,ItemID=9900001};
 storage.Items[9900001]=new ItemData{cfgID=9900001,itemNum=7};
 current.Refresh();Console.WriteLine("FUTURE|"+current.IDs().Contains(9900001)+"|"+counts.GetFishingGameFishCount(999));
 CActvFishingGameFish.Instance.Configs.Clear();current.Refresh();Console.WriteLine("EMPTY_CFG|"+current.IDs().Count);
 }
}
""" % (count_methods, warehouse("BeforeWarehouse", before), warehouse("AfterWarehouse", after), setup, inventory_setup)
cs = OUT / "ListReplay.cs"
cs.write_text(source, encoding="utf-8", newline="")
framework = UNITY / "UnityReferenceAssemblies/unity-4.8-api"
compiler = UNITY / "DotNetSdkRoslyn/csc.dll"
mono = UNITY / "MonoBleedingEdge/bin/mono.exe"
refs = [framework / name for name in ["mscorlib.dll", "System.dll", "System.Core.dll"]]
assert compiler.is_file() and mono.is_file() and all(p.is_file() for p in refs)
exe = OUT / "ListReplay.exe"
args = ["dotnet", "exec", str(compiler), "-noconfig", "-nostdlib+", "-langversion:9", "-target:exe", "-out:" + str(exe)]
args += ["-r:" + str(p) for p in refs] + [str(cs)]
compiled = run(args, capture_output=True)
(OUT / "compile.log").write_text(compiled.stdout + compiled.stderr, encoding="utf-8")
executed = run([str(mono), str(exe)], capture_output=True)
(OUT / "execution.txt").write_text(executed.stdout, encoding="utf-8")
lines = [line.split("|") for line in executed.stdout.lstrip("\ufeff").splitlines()]
fish_result = [row for row in lines if row[0] == "FISH"]
controls_result = [row for row in lines if row[0] == "CONTROL"]
assert len(fish_result) == 64 and all(row[3:5] == ["True", "False"] for row in fish_result), (len(fish_result), [row for row in fish_result if row[3:5] != ["True", "False"]][:2])
assert all(int(row[5]) == quantities[int(row[2])] for row in fish_result)
assert all(row[2] == row[3] for row in controls_result)
assert next(row[1] for row in lines if row[0] == "CONTROL_ORDER") == ",".join(map(str, controls))
assert ["AC", "9201070"] in lines
assert ["FUTURE", "False", "7"] in lines
assert ["EMPTY_CFG", "70"] in lines
result = {
    "kind": "offline_extracted_production_source_execution",
    "limits": "合成库存与配置夹具，StorageMeta/池为测试替身；真实列表片段与钓鱼两数量方法原样执行。非Unity/线上截图或运行证据。",
    "source_sha256": hashlib.sha256(after_bytes).hexdigest(),
    "before_visible_fish": 64, "after_visible_fish": 0,
    "unchanged_fish_counts": 64, "non_fish_controls": controls_result,
    "future_configured_fish_hidden": True, "AC_allowlist_preserved": True,
    "config_clear_reflected_on_next_refresh": True,
    "fish_fixture": [{"fish_id": int(row[1]), "item_id": int(row[2]), "before_visible": True,
                       "after_visible": False, "basket_quantity_before_and_after": int(row[5])} for row in fish_result],
    "artifact": str(OUT), "compile_exit": 0, "execution_exit": 0,
}
(TASK / "离线列表验证.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
report = ["# 离线背包列表与钓鱼数量对照", "", result["limits"], "",
          "同一合成库存：改前鱼格子64 → 改后0；鱼篓数量读取仍为原数量。", "",
          "| Fish ID | Item ID | 改前背包 | 改后背包 | 鱼篓数量前后 |", "|---|---|---|---|---|"]
report += ["| %s | %s | 显示 | 隐藏 | %s → %s |" % (row[1], row[2], row[5], row[5]) for row in fish_result]
report += ["", "鱼饵、海螺、鱼币、普通道具和加速的可见性/顺序/数量保持；金砖前后均隐藏。AC过滤、未来新增鱼配置和清空配置后刷新另有执行断言。", "", "源码SHA256：`" + result["source_sha256"] + "`。"]
(TASK / "离线列表对照.md").write_text("\n".join(report) + "\n", encoding="utf-8")
print(json.dumps({k: result[k] for k in ["before_visible_fish", "after_visible_fish", "unchanged_fish_counts", "compile_exit", "execution_exit"]}, ensure_ascii=False))
