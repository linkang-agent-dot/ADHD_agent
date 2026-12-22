from __future__ import annotations

import base64
import json
import mimetypes
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "skin_scenes.json").read_text(encoding="utf-8"))

data["assets"] = {}
for shot in data["shots"]:
    for frame in shot["frames"]:
        filename = frame["file"]
        if filename in data["assets"]:
            continue
        path = ROOT / "assets" / filename
        if not path.exists():
            raise FileNotFoundError(path)
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        data["assets"][filename] = {
            "src": f"data:{mime};base64,{encoded}",
            "bytes": path.stat().st_size,
        }

payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
template = (ROOT / "build" / "template_skin.html").read_text(encoding="utf-8")
output = template.replace("__JIMENG_DATA__", payload)
(ROOT / "即梦投喂台_军训白T_V07.html").write_text(output, encoding="utf-8")
print(ROOT / "即梦投喂台_军训白T_V07.html")
