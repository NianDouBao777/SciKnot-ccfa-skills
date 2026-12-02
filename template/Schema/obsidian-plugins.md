# Obsidian 提效插件清单与配置要点

> 供用户安装参考;建议先在副本库验证,再作用于本 vault。
> 原则:插件只做"入口与展示",知识编译与维护仍由 @AGENT@ 技能完成;任何会自动写库的插件必须与 Schema 对齐,防止污染 L2。
> 若未使用 Obsidian(清单 editor.use_obsidian=false),本文件仅作参考。

## 已规划(README 阶段 8)
| 插件 | 用途 | 备注 |
| :--- | :--- | :--- |
| Dataview | 仪表盘:研究机会清单 / freshness 看板 / 活跃文献表 | frontmatter schema 已为它设计,性价比最高 |
| qmd | 本地 BM25+向量检索,@AGENT@ 预加载 | 需 Node ≥22;100 页拐点后启用 |
| Web Clipper / defuddle | 网页来源捕获 | 阶段 8 |
| Marp | 幻灯片 | 阶段 8 可选 |

## 新增建议(按优先级)
| 插件 | 用途 | 配置要点 / 风险 |
| :--- | :--- | :--- |
| QuickAdd | 一键捕获:arXiv 号/DOI/灵感 → `Raw/Staging/` | 模板指向 `_templates/`;捕获路径必须落在 Raw/Staging,不直接进 Wiki |
| obsidian-shellcommands | 编辑器内按钮直接跑 `wiki_tool.py` 门禁、文献管线 | 命令:`python scripts/wiki_tool.py --root {vault} lint` 等;按钮命名与子命令一致 |
| obsidian-git | 桌面端自动提交 | 确认是否执行 `.githooks/pre-commit`(不执行则门禁仍靠 Git Bash);禁用自动 pull,防与单写者规则冲突 |
| Zotero Integration + Better BibTeX | 引用拖拽插入 | 与 zotero_sync.py 互补;citekey 对齐 Better BibTeX |
| Linter | 保存时规范 frontmatter | 必须严格按 frontmatter-schema.md 配置,防止改写 @AGENT@ 字段(importance/freshness/status 等) |
| Calendar + Periodic Notes | 周报/组会节奏 | 文件落入 `Wiki/Logs/weekly` 与 `Wiki/Logs/meetings` |

## 谨慎 / 不建议
| 插件 | 理由 |
| :--- | :--- |
| 编辑器内 LLM(Copilot / Smart Composer 等) | 蓝本黄金法则 2:AI"想法"不进 vault,否则污染 L2 与 @AGENT@ 编译的边界;要用则限定 Drafts 目录,产出经 @AGENT@ 编译后才进 Wiki |
| 多端自动同步类(官方 Sync 冲突场景) | 与单写者规则(铁律 8)冲突,多端并行写入易静默损坏;移动端如需访问,建议只读 |

## @AGENT@ 侧配套
@if:scheduled - 定时任务:@LINT_SCHEDULE@ lint 提醒、@FRESH_SCHEDULE@ 时效复核(由生成时创建);@endif:scheduled
- MCP(阶段 8):Obsidian Local REST API ↔ @AGENT@ 直连活库,规避 Obsidian CLI 静默失败;Zotero Local API 同理;
- 并行子代理须遵守单写者铁律(文件集不相交)。
