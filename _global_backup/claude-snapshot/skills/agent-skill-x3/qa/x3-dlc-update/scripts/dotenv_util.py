# -*- coding: utf-8 -*-
"""x3-dlc-update Python 脚本共用的配置加载（无三方依赖）。

优先级：环境变量 > skill 根目录 `.env` > `config.json` / 脚本默认值。
本 skill 按内网团队共用处理，config.json 明文即标准配置；`.env` 仅本机临时覆盖。
JS 侧的等价实现是同目录 `dotenv.js`，两边解析规则保持一致。
"""
import json
import os

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_dotenv():
    """把 skill 根目录 .env 里的键值填进 os.environ（已存在的环境变量优先，不覆盖）。"""
    p = os.path.join(SKILL_DIR, ".env")
    if not os.path.exists(p):
        return  # .env 不存在是正常情况（沿用环境变量与 config.json）
    try:
        with open(p, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                    v = v[1:-1]
                os.environ.setdefault(k, v)
    except Exception as ex:
        print(f"  [WARN] 读取 .env 失败（忽略，沿用环境变量）：{ex}", flush=True)


def load_config():
    """读 skill 根目录 config.json；缺失或损坏时返回 {}，由调用方回落到脚本默认值。"""
    p = os.path.join(SKILL_DIR, "config.json")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"  [WARN] 未找到 {p}，沿用脚本默认值", flush=True)
    except Exception as ex:
        print(f"  [WARN] config.json 解析失败（沿用脚本默认值）：{ex}", flush=True)
    return {}
