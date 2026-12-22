// 最小 .env 加载器（无三方依赖）：优先级 环境变量 > .env > config.json/脚本默认值。
// 本 skill 按内网团队共用，config.json 明文即标准配置；.env 只放本机覆盖值（换机改路径等），不进 git。
// Python 侧等价实现是同目录 dotenv_util.py，两边解析规则保持一致。
function loadDotenv(dir) {
  const fs = require("fs");
  const path = require("path");
  try {
    const p = path.join(dir, ".env");
    if (!fs.existsSync(p)) return;
    for (const line of fs.readFileSync(p, "utf8").split("\n")) {
      const m = line.match(/^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$/);
      if (!m) continue;
      let val = m[2];
      if (val.length >= 2 && (val[0] === '"' || val[0] === "'") && val[0] === val[val.length - 1])
        val = val.slice(1, -1);
      if (!(m[1] in process.env)) process.env[m[1]] = val;
    }
  } catch (e) {
    console.error(`[WARN] 读取 .env 失败（忽略）: ${e.message}`);
  }
}

module.exports = { loadDotenv };
