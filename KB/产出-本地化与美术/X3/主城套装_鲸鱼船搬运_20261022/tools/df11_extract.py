import subprocess, os
REPO = r"C:\x3-project"; REF = "origin/dev_festival_11"; ST = r"D:\tmp_whale\stage"
FILES = ["gdconfig/tsv/Ship__ShipSkin.tsv", "gdconfig/tsv/Ship__ShipSkinSuit.tsv", "gdconfig/tsv/UnitTroop__UnitConfigTroop.tsv",
         "gdconfig/tsv/Item__Item.tsv", "gdconfig/tsv/i18n/Text__Text.tsv",
         "client/Assets/Editor/Config/DisplayKey/Display_Item.asset", "client/Assets/Editor/Config/DisplayKey/Display_Model.asset",
         "client/Assets/Res/Config/DisplayKey/Path_Item.asset", "client/Assets/Res/Config/DisplayKey/Path_Model.asset",
         "client/Assets/Editor/Config/tableResInfo.txt"]
print(subprocess.run(["git", "-C", REPO, "rev-parse", REF], capture_output=True, text=True).stdout.strip())
for f in FILES:
    b = subprocess.run(["git", "-C", REPO, "cat-file", "blob", f"{REF}:{f}"], capture_output=True, check=True).stdout
    dst = os.path.join(ST, f.replace("/", os.sep)); os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(b); print(len(b), f)
