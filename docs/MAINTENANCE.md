# 长期维护指南(MAINTENANCE)

> 本仓库是一个长期项目。本文档约定:仓库结构、版本策略、蓝本与个人库之间的双向更新流程、
> 定制化系统的**占位符/条件块契约**,以及 **CCFA-Skills 联动的更新门禁**(改模板前必读)。

## 1. 仓库结构约定

- `template/` = 蓝本模板(唯一事实源)。含 `@TOKEN@` 占位符与 `@if` 条件块,不能直接当知识库使用;
  - `template/.agents/skills/` 内 18 个 `ccf-*` 目录、`CCFA_VERSION.md`、`.ccfa-release-receipt.json` 为 CCFA-Skills 的 bundle 副本(上游 v0.13.0 lean,MIT),升级走 §3.3 门禁;
  - `template/skill-config/`、`template/examples/` 为 ccfa 联动层(ccfa.enabled=false 时整体跳过);
- `customize.example.yaml` = 定制化清单的示例(默认值 = 源知识库设置),**不要删除注释**;
- `scripts/bootstrap.py` = 生成器,纯 Python 3 标准库,与 template/scripts/ 同风格;仓库根 scripts/audit_public.py 用于蓝本自身推送前隐私自查;
- `docs/` = 原理与维护文档(BLUEPRINT 构建原理 · CCFA 联动手册 · MAINTENANCE 本文件);`CHANGELOG.md` 记录蓝本版本变化;
- 蓝本自身的"门禁":任何改动后,用 `customize.example.yaml` 在临时目录生成一次并确认全部检查通过(见 §4)。

## 2. 版本策略

遵循 SemVer:主版本 = 机制/目录/占位符契约的不兼容变更;次版本 = 新增机制/技能/模板/配置项(向后兼容);
修订版 = 文档与缺陷修复。每次发布:更新 CHANGELOG.md;若新增了占位符或条件块,同步更新本文档 §6、§7 的契约表。

## 3. 更新流程

### 3.1 个人库 → 蓝本(回流:把实践中的改进贡献回蓝本)
1. 在自己的库中先验证改进(机制、技能、模板、脚本),跑通门禁;
2. 把改进"反向参数化":个人内容换回 `@TOKEN@`,领域内容写回 customize.example.yaml 的对应默认值;
3. 写回 `template/` 对应文件,更新 CHANGELOG 与本文档契约表(若有新占位符);
4. 按 §4 自检后提交。

### 3.2 蓝本 → 个人库(升级:蓝本更新后升级自己的库)
1. 备份现有库(git 提交 + 远端推送);
2. 用最新蓝本 + 自己的 customize.yaml 重新 bootstrap 到**新目录**;
3. 把旧库的 `Wiki/`、`Raw/`(数据部分)迁移进新库(这些是数据,蓝本不覆盖);
4. 对新库跑门禁;对比 `Schema/decisions.md` 等规则文件的差异,人工合并自定义规则。

> 原则:蓝本只负责"规则与工具",永远不覆盖用户的 Wiki/Raw 数据。

### 3.3 CCFA-Skills 更新门禁(ccf-* 永不自动更新)
升级是**人工评审事件**(docs/CCFA.md §7):
1. 对新旧 release 做 diff,重点核对四处——技能增删/合并/改名、触发词与 mode 名、preflight 链与文件契约、catalog 冲突规则;
2. 同步 `template/Schema/ccfa-integration.md` 分工表与 `template/Schema/term-mapping-ccfa.md`;
3. 用同版官方安装器重装 bundle 副本(`.ccfa-release-receipt.json` 识别个人修改,发现即停止);
4. 同步更新 `template/.agents/skills/CCFA_VERSION.md` 与 customize.example.yaml 的 `ccfa.version`;
5. CHANGELOG 登记;用 `ccfa.enabled: true` 与 `false` 各生成一次测试库并重跑论文流水线一条链路验证。

## 4. 蓝本自检(每次改动后必做)

```bash
copy customize.example.yaml customize.yaml
python scripts/bootstrap.py --config customize.yaml --out ./_test_vault
python ./_test_vault/scripts/wiki_tool.py --root ./_test_vault doctor
python ./_test_vault/scripts/wiki_tool.py --root ./_test_vault lint
python ./_test_vault/scripts/wiki_tool.py --root ./_test_vault source-lint
python ./_test_vault/scripts/audit_public.py --root ./_test_vault
# 关闭 ccfa 的回退形态同样验证:
python scripts/bootstrap.py --config customize.yaml --out ./_test_vault_plain
python ./_test_vault_plain/scripts/wiki_tool.py --root ./_test_vault_plain lint
# 全部通过后删除 _test_vault*
```

> 同时检查生成的 `Schema/domain.md`、`Wiki/overview.md`、`.obsidian/community-plugins.json` 是否与清单一致;
> ccfa 开启时确认 `.agents/skills/` 下 18 个 ccf-* 目录、`skill-config/`、`examples/`、`Working/` 已生成。

## 5. 生成器(bootstrap.py)的行为契约

> 注:template/ 下的 .py 与 .md 含 @TOKEN@ 占位符,**不能直接运行**,必须经 bootstrap 渲染;这是模板与生成物的本质区别。

1. 读取 customize.yaml,校验必填项与取值范围(非法即报错退出;ccfa 段校验 enabled/default_tier/preference_profile/examples);
2. 复制 `template/` → 目标目录,逐行替换 `@TOKEN@`,处理 `@if/@endif` 条件块;二进制文件(LaTeX 模板中的 pdf/png/cls 等)原样复制;
3. 残留未解析的 `@…@` 一律报错(防半成品);
4. 按清单条件跳过整文件/整目录:zotero_sync.py / paper_import.py / arxiv_fetch.py / .obsidian;ccfa.enabled=false 时跳过 skill-config/、examples/、ccf-* 技能、ccfa 相关 Schema 与回执;ccfa.examples=clean 时跳过 examples/cards;
5. 生成 `Schema/domain.md`、`Wiki/` 种子文件、`Raw/Data/registry.md`、`Working/` 工作台、`.obsidian/community-plugins.json`、vault README;
6. 在生成的库上运行 doctor/build/lint/source-lint/source-scan/隐私审计(出生即健康);
7. 打印"开始使用"清单(Obsidian 插件安装、智能体工作区设置、会话提示语、CCFA 联动说明)。

## 6. 占位符契约(@TOKEN@)

在 template/ 中新增占位符必须:①在 bootstrap.py 的 build_tokens 表中注册;②在 customize.yaml 中给出对应的
默认值(或由运行时生成);③更新下表。

| 占位符 | 含义 | 来源(清单路径) |
| :--- | :--- | :--- |
| @DATE@ | 生成日期 YYYY-MM-DD | 运行时 |
| @VAULT_NAME@ | 知识库名称 | project.vault_name |
| @LANGUAGE_RULE@ | 库内语言约定句 | project.language |
| @FIELD_ZH@ / @FIELD_EN@ | 研究领域中/英文名 | field.name_zh / name_en |
| @AGENT@ / @ENTRY_FILE@ | 主用智能体名 / 入口文件 | agent |
| @SESSION_PROMPT@ | 会话开始提示语 | agent.session_prompt |
| @LINT_SCHEDULE@ / @FRESH_SCHEDULE@ | 体检/时效复核节奏 | agent |
| @SIZE_MB@ / @SIZE_BYTES@ | 大文件阈值 | thresholds.size_limit_mb |
| @COVER_SRC@ / @COVER_CLUSTER@ | 覆盖度门槛(源卡数/簇论文数) | thresholds |
| @INACTIVE_M@ / @INACTIVE_BC_M@ | 降级提示阈值(通用/BC 放宽) | thresholds |
| @LASTUSED_D@ | last_used 刷新间隔(天) | thresholds |
| @FRONTIER_M@ / @CURRENT_Y@ / @AGING_Y@ | freshness 分级年限 | thresholds |
| @HUB_MAX@ / @GRAV_RATIO@ | 簇成员上限 / 重力井倍数 | thresholds |
| @TOKEN_PCT@ | 批量摄入 token 预算(百分比字符串) | thresholds.token_budget_ratio |
| @INGEST_MIN@ / @INGEST_MAX@ | 一次摄入建/更页面数范围 | thresholds |
| @MAX_LAWS@ / @MAX_LINES@ | AGENTS.md 铁律条数/行数上限 | thresholds |
| @EXAMPLE_TOPIC@ | 第一个主题簇 hub 名(用于 frontmatter 示例) | field.clusters[0].hub |
| @USER_NAME@ 等 | 用户信息 | user.* |
| @REMOTE_STRATEGY@ | 远端策略描述句 | publishing.remote |
| @AUDIT_POLICY@ | 隐私审计要求描述句 | publishing |
| @BLUEPRINT_NAME@ / @BLUEPRINT_URL@ | 蓝本项目名 / 仓库地址 | 常量(scripts/bootstrap.py) |
| @CCFA_VERSION@ / @CCFA_COUNT@ | CCFA-Skills 版本 / 技能数 | ccfa.version / 常量 18 |
| @CCFA_UPSTREAM@ | CCFA-Skills 上游地址 | ccfa.upstream |
| @CCFA_TIER@ | 分级流水线档位描述句 | ccfa.default_tier |
| @CCFA_PREF@ | 偏好档描述句(均衡档/自定义档) | ccfa.preference_profile |

## 7. 条件块契约(@if / @endif)

语法:`<!-- @if:条件 --> … <!-- @endif:条件 -->`(Markdown/HTML);`# @if:条件` / `# @endif:条件`(Python/Bash/.gitignore)。
两种形式:①整行指令(该行只有 `@if:x` 或 `@endif:x`,可加注释前缀),控制整段;②行内/跨行片段 `@if:x 内容@endif:x`(可跨多行,label 后必须跟一个空格;条件取反写 `@if:!x`)。
条件必须成对、可嵌套;未配对或处理后残留 `@if:`/`@endif:` 由 bootstrap 报错。

| 条件 | 为真时 | 用途示例 |
| :--- | :--- | :--- |
| zotero | sources.use_zotero | Zotero 管线段落、脚本条目 |
| arxiv | sources.use_arxiv | arXiv 拉取段落 |
| obsidian | editor.use_obsidian | Obsidian 使用说明 |
| scheduled | agent.scheduled_tasks | 定时任务段落 |
| public | publishing.remote == public | 公开仓库专属警告 |
| depth-auto | reading.depth_auto | 读前三问自判段落 |
| method-focus | reading.method_focus | 方法着重展开段落 |
| zh / en | project.language | 语言相关措辞 |
| ccfa | ccfa.enabled | CCFA 联动层全部内容(铁律 12/§13/skill-config/examples/流水线/集成健康检查等) |
| ccfa-high | ccfa.default_tier == high | 深度档专属措辞 |
| examples-keep | ccfa.examples == keep | 保留示例范文卡 |

## 8. 常见问题(FAQ)

- **规则文档是中文,想用英文怎么办?** 蓝本的规则文档以中文为规范语言(源知识库决策 D3)。可以贡献英文版翻译(如 template/en/ 目录),或生成后在本地翻译;机制与字段名不受影响。
- **不用 Obsidian 可以吗?** 可以。清单 `editor.use_obsidian: false`,生成的库仍可用任何 Markdown 编辑器;图谱等 Obsidian 特性放弃。
- **不用 Zotero 可以吗?** 可以。`sources.use_zotero: false`,不生成 Zotero 脚本;bibkey 按"第一作者姓氏+年份+关键词"手动指定。
- **目录风格想用小写(raw/wiki/schema)?** 当前蓝本固定 B 风格(大写)。改法:生成后统一改名并全局替换文档中的 `Raw/`、`Wiki/`、`Schema/`,同时修改 scripts/wiki_tool.py 中的 WIKI_FOLDERS 与路径引用。若多人需要,可作为后续版本的配置项。
- **论文摘要页文件名想用 bibkey 而不是真实标题?** 当前固定 S7-1 决策(真实标题)。改法:改 _templates/paper-note 与 paper-ingest/naming-conventions 中的相应段落。
- **想接入别的智能体?** 清单 `agent.name` 换成你的智能体;AGENTS.md 面向"支持工具调用与本地文件访问的编码代理"的通用表述已就绪;定时任务改由你的宿主/日历实现。
- **不想要 CCFA 联动?** 清单 `ccfa.enabled: false`,生成纯 SciKnot 形态的库(17 个本地技能 + 12 步论文摄入),行为与 SciKnot 蓝本一致。
- **ccf-* 技能想升级到新版?** 不自动升级;按 §3.3 人工评审门禁执行。
- **bootstrap 报"存在未解析占位符"?** 说明 template/ 中新增了 `@…@` 文本但未在 bootstrap.py 注册——按 §6 补注册。
