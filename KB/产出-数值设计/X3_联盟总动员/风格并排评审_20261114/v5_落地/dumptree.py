import sys; sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools"); sys.stdout.reconfigure(encoding="utf-8")
from x3_prefab_yaml_edit import Prefab
P = Prefab(r"D:\X3Worktrees\regatta-native-ui-df-20261116\client\Assets\Res\UI\Prefab\ActvGuildRegatta\\" + sys.argv[1] + ".prefab", backup=False)
P.dump(depth=int(sys.argv[3]), root_filter=sys.argv[2])
