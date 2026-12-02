# 命令参考

> 本文件定义脚本契约,`scripts/` 下工具按此实现。
> 核心原则:`wiki_tool.py` 只用 Python 3 标准库;性能工具失败时回退标准 Unix 工具。

## 1. wiki_tool.py 子命令
| 命令 | 用途 | 用法示例 |
| :--- | :--- | :--- |
| doctor | 只读体检:目录结构、Python 版本、catalog/manifest 存在性与基础计数 | `python3 scripts/wiki_tool.py doctor` |
| build | 生成 `Wiki/catalog.jsonl`、`Wiki/index.md` 与各文件夹 index.md(status=legacy 页归入 index 的 Legacy 节) | `python3 scripts/wiki_tool.py build` |
| lint | 校验 Wiki 页 frontmatter、tags 白名单、sources 指向、source_count、importance、两级制、status 遗忘状态、覆盖度(@COVER_SRC@-source)、拓扑入链/重力井、topic 成员数 | `python3 scripts/wiki_tool.py lint` |
| source-scan | 列出 Raw 来源;`--update --accept-covered` 更新 source-manifest | `python3 scripts/wiki_tool.py source-scan --update --accept-covered` |
| source-lint | 校验源卡 frontmatter 与覆盖状态(processed 但无覆盖 → 失败) | `python3 scripts/wiki_tool.py source-lint` |
| source-delta | 显示未登记进 manifest 的来源 | `python3 scripts/wiki_tool.py source-delta` |
| source-coverage | 显示哪些来源已被 Wiki 页覆盖 | `python3 scripts/wiki_tool.py source-coverage` |
| search-catalog | 经 catalog 检索编译页(关键词/标题/别名);`--freshness frontier,current` 只返回指定时效性来源的页面 | `python3 scripts/wiki_tool.py search-catalog --query "关键词" --freshness frontier,current` |
| log | 向 `Wiki/Logs/log.md` 追加规范条目 | `python3 scripts/wiki_tool.py log --title "ingest | bibkey" --details "..."` |

> 注:`Wiki/index.md` 与各文件夹 index.md 由 build 自动生成,智能体不手写(人工描述写 overview.md 或页面正文);lint 会自动检查断链 wikilink 与 >@SIZE_MB@MB 存储违规。

## 2. 维护门禁(每次有意义的提交前)
```
python3 scripts/wiki_tool.py doctor
python3 scripts/wiki_tool.py build
python3 scripts/wiki_tool.py lint
python3 scripts/wiki_tool.py source-lint
python3 scripts/audit_public.py
```
来源摄入后额外执行:
```
python3 scripts/wiki_tool.py source-scan --update --accept-covered
python3 scripts/wiki_tool.py source-lint
```

## 3. 辅助脚本
@if:arxiv - `arxiv_fetch.py`:`python3 scripts/arxiv_fetch.py 2401.xxxxx` → 拉取元数据+摘要+BibTeX,生成源卡草稿(仅 urllib,无第三方依赖)。@endif:arxiv
@if:zotero - `zotero_sync.py`(推荐):直读 zotero.sqlite,子命令 `list / locate / bib / cards`;`locate --query 标题关键词` 定位库内条目并给出原文真实路径(storage 目录,支持不带 key 子目录的路径回退);`bib` 自动生成 `Raw/Bibtex/zotero.bib`(citekey 冲突自动加字母后缀);`cards` 批量建源卡到 `Raw/Staging`。@endif:zotero
@if:zotero - `paper_import.py`:从 Zotero Better BibTeX JSON 导出批量建源卡(备用方案)。@endif:zotero
- `bibtex_tool.py`:bib 文件去重、key 规范化、与源卡 bibkey 对齐校验。
- `audit_public.py`:扫描密钥、私钥、绝对本机路径(FileLocation 字段除外)、插件缓存;违规即失败。
- `install_hooks.sh`:安装 `.githooks/pre-commit`(提交前自动 doctor/build/lint/source-lint)。

## 4. 机器可读清单契约
`Wiki/catalog.jsonl` 每行:
```json
{"path":"Wiki/Concepts/概念示例.md","title":"概念示例","tag":"concept","topics":["@EXAMPLE_TOPIC@"],"sources":["Raw/Sources/Papers/zhang2024example.md"],"importance":"B","status":"active","updated":"@DATE@"}
```
`Schema/source-manifest.jsonl` 每行:
```json
{"path":"Raw/Sources/Papers/zhang2024example.md","title":"Example Paper","processed":true,"covered_by":["Wiki/Papers/zhang2024example.md"],"updated":"@DATE@"}
```

## 5. 回退工具(工具失效时)
- 搜索:rg / grep -r;读取:read 工具 / cat;写入:write 工具 / 追加重定向。
- Obsidian CLI(启用 obsidian-skills 后可用,注意其静默失败,写完必须 read-back)。
- qmd(阶段 8,本地 BM25+向量+LLM 重排,需 Node.js ≥22)。
