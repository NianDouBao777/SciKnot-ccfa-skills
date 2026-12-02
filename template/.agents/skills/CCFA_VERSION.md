# CCFA-Skills 安装记录(版本锁定)

> 本目录 18 个 ccf-* 技能由 SciKnot-ccfa-skills 蓝本以 bundle 方式随附(与上游 v0.13.0 lean 一致,含安装回执用于识别个人修改);升级门禁见蓝本仓库 docs/CCFA.md §7。

- 来源:<https://github.com/mikubaka88/CCFA-Skills>
- 版本/标签:v0.13.0(lean 轻量包)
- 安装日期:2026-11-28
- 安装方式:官方 tools/install_release.py(18 个 runtime 技能 + ccf-latex-templates 等相邻资源)
- lean.zip SHA256:abc72baff5de43a22a3cef41eb1c1a73fadce744923c0b18a022f8fec59b6cff
- 安装回执:.agents/skills/.ccfa-release-receipt.json(安装器记录的文件哈希,更新时用于识别未改文件与个人修改)

## 更新门禁(不自动更新)
1. 升级是人工评审事件:先对新旧 release 做 diff,重点核对四处——技能增删/合并/改名、触发词与 mode 名、preflight 链与文件契约、catalog 冲突规则;
2. 同步更新 Schema/ccfa-integration.md 的分工表与模式映射、Schema/term-mapping-ccfa.md;
3. 用同版安装器重装(识别个人修改并停止);变更记入 Wiki/Logs/log.md 与 Schema/decisions.md;
4. 更新后重跑论文分级流水线一条链路验证。
