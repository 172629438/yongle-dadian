# 依赖与环境 · planning-oracle-to-postgres-migration-integration-testing

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**零依赖。** 不需要装任何东西，直接读同目录的 `SKILL.md` 就能用。

判定依据：目录内没有 `requirements.txt` / `package.json`，脚本无第三方 import，
SKILL.md 里没有安装指令、没有外部命令调用、没有 API 密钥要求。

> 如果实际用起来报错说缺某个命令，**那是本文件的判定错了**——把缺的东西补进 `tools/deps_scan.py` 的词表，重跑一遍。