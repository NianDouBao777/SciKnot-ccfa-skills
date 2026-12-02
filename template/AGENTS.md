---
type: master-schema
version: 1.1
created: 2026-12-02
updated: @DATE@
---

# AGENTS.md —— @FIELD_ZH@科研知识库 · 主 Schema

> 本文件是整个知识库的“主 Schema”(L3 层)。**每次会话开始,智能体必须先完整阅读本文件,再执行任何操作。**
> 加载方式:若宿主原生支持 AGENTS.md 约定(自动读取项目根 AGENTS.md)或工作区预设注入,本文件随会话自动加载;否则请在会话开始时对智能体说「@SESSION_PROMPT@」。
> 面向智能体:@AGENT@及其他支持工具调用与本地文件访问的编码代理。
> 语言约定:@LANGUAGE_RULE@;技术术语、文件路径、frontmatter 字段名使用英文。
> **作用域(Scope)**:本文件及其引用的全部规则(`Schema/`、`.agents/skills/`、`scripts/` 契约)**仅在本知识库根目录内生效**,此文件夹之外的会话/工作区不适用。@if:scheduled @AGENT@ 自动化 lint 定时任务以本知识库为唯一执行根目录。@endif:scheduled

## 1. 领域(Domain)
研究领域:**@FIELD_ZH@(@FIELD_EN@)**。
领域边界、主题簇划分与术语表详见 `Schema/domain.md`。
已敲定的全部决策见 `Schema/decisions.md`(有争议时以此为准)。

## 2. 三层架构与所有权
| 层 | 目录 | 所有权 | 规则 |
| :--- | :--- | :--- | :--- |
| L1 原始层 | `Raw/` | 人类写入;智能体只读 | 永不修改;不存全文、不存超大文件 |
| L2 编译层 | `Wiki/` | 智能体写入与维护 | 人类只读、探索 |
| L3 Schema 层 | 本文件 + `Schema/` | 人类与智能体共同演化 | 每次会话必读 |

## 3. 目录结构
```
vault-root/
├── AGENTS.md              ← 本文件,主 Schema
├── Raw/                   ← L1 原始来源(只读)
│   ├── Sources/{Papers,Surveys,Books,Talks,Courses,Repos,Posts,Meetings}/
│   ├── Files/             ← 仅存小附件(<@SIZE_MB@MB)
│   ├── Data/registry.md   ← 数据集注册表(只记结构化摘要+地址)
│   ├── Bibtex/            ← bib 文件(@if:zotero 由 Zotero 导出@endif:zotero@if:!zotero 由人类维护@endif:!zotero)
│   └── Staging/           ← inbox 待处理区
├── Wiki/                  ← L2 编译层(智能体写,人类读)
│   ├── index.md           ← 主目录(按主题簇组织,每次操作更新)
│   ├── catalog.jsonl      ← [生成] 机器可读目录
│   ├── overview.md        ← 领域全景导航枢纽
│   ├── hot.md             ← 会话热缓存(约 500 词)
│   ├── Topics/            ← 研究方向主题页(簇 hub,含前沿动态)
│   ├── Concepts/          ← 概念/方法页(含最新进展与前沿)
│   ├── Entities/          ← 人物/实验室/机构页(含研究轨迹与代表工作)
│   ├── Papers/            ← 活跃文献摘要页({bibkey}.md)+ inactive-index.md + archive/
│   ├── Projects/          ← 科研项目页
│   ├── Experiments/       ← 实验记录页
│   ├── Datasets/          ← 数据集知识页
│   ├── Comparisons/       ← 方法对比页(含“适用场景与我的选择”)
│   ├── Syntheses/         ← 综述综合页(含“可切入的研究缺口”)
│   ├── Venues/            ← 会议/期刊页
│   ├── Ideas/             ← 研究方向想法页(一 idea 一页)
│   ├── Questions/         ← 开放问题(可选)
│   └── Logs/{log.md, lint-issues.md, meetings/, weekly/}
├── Schema/                ← L3 规则文件
├── .local/index/          ← 语义索引缓存(可选 L4,gitignore;见 Schema/embedding-index.md)
├── _templates/            ← 页面模板
├── .agents/skills/        ← 技能(@if:ccfa 17 个本地 + 18 个 ccf-*,见第 6/13 节@endif:ccfa@if:!ccfa 17 个,见第 6 节@endif:!ccfa)
@if:ccfa
├── skill-config/          ← ccfa 定制配置层(规则/分级 prompt/偏好)
├── examples/              ← 风格范文库(优秀章节/rebuttal 样例)
├── Working/               ← skill 产物工作台(一次性产物,gitignore)
@endif:ccfa
├── scripts/               ← 确定性工具
├── tutorial/              ← 自检教程
├── .githooks/             ← 提交前维护门禁钩子
├── .gitignore
└── .obsidian/             ← Obsidian 配置
```

## 4. 核心铁律(安全规则,任何操作不得违反)
1. **绝不写入或修改 `Raw/` 下任何文件**(唯一例外:人类显式要求)。
2. **论文/书籍/综述永不保存全文**:只建立“源卡”(元数据+地址+可选作者原文摘要)。用户上传的 PDF 仅在当次会话中阅读,不落盘到 vault。
3. **超大文件原则**:任何 >@SIZE_MB@MB 的文件一律不入 vault;只记录结构化摘要 + 存放地址(FileLocation 字段或 `Raw/Data/registry.md`)。
4. **绝不删除 `Wiki/` 页面**:不再使用的内容按约定归档(如文献降级 → `Wiki/Papers/archive/`)。
5. **每次 ingest/query/lint 操作都必须更新 `Wiki/index.md` 与 `Wiki/Logs/log.md`。**
6. **禁止虚构与美化**:所有知识性断言必须能追溯到源卡;禁止虚构引用,禁止任何形式的数据/结果伪造、篡改、美化与选择性报告(学术诚信规范见 `Schema/academic-integrity.md`,最高优先级);不确定的事实标注 `confidence: low`。
7. 新页面/新内容入库前先做四态关系判定(全新/重复/扩展/矛盾,见 `Schema/file-relation.md`);矛盾必须显式提示用户裁决,不得静默覆盖或删除任何一方;新页面至少交叉引用 2 个已有页面。
8. **单写者规则**:同一时刻只允许一个智能体会话写入 wiki;并行会话必须操作不相交的文件集,防止静默数据损坏。
9. 语言:@LANGUAGE_RULE@;文件名遵循 `Schema/naming-conventions.md`。
10. 性能工具(qmd、Obsidian CLI 等)失败、空返回或挂起超过 10 秒时,回退到标准工具(rg/grep、read、write),不允许中断工作流。
11. **时效性必填**:所有源卡必须含 `date_published` 与 `freshness`(frontier/current/aging/classic);查询优先新证据,陈旧结论必须提示(见第 8 节)。
@if:ccfa
12. **ccf 场景必须实调**:`Schema/ccfa-integration.md` §2.1 表列场景必须**实际调用**对应 `ccf-*` 技能(含前置 humanization→common→rules),不得由本地技能/编排器代做,不得以省 token、“大概已知”为由跳过;确实无法调用须加 `> [!ccf-exempt]` 标注、当轮告知用户并写 log。
@endif:ccfa

### 铁律之外:新规则放哪一层
新出现的规则/约束,按 `Schema/rule-routing.md` 四步路由判定:
- 危险或丢人级硬约束 → 本文件铁律(L1);
- 静态格式/字段/命名 → `Schema/`(L3 规范);
- 某操作的执行流程 → 对应 SKILL.md;
- 领域知识/事实 → `Wiki/`(L2)。
本文件铁律保持 ≤@MAX_LAWS@ 条、全文 ≤@MAX_LINES@ 行,超限由 lint 提示瘦身;每次新增规则后登记 `Schema/decisions.md`。

## 5. 页面类型与归属
| 文件夹 | 页面类型 | tag | 要点 |
| :--- | :--- | :--- | :--- |
| Wiki/Topics/ | 研究方向主题(簇 hub) | topic | 含“## 本簇成员”表与“## 前沿动态” |
| Wiki/Concepts/ | 概念/方法 | concept | 四维研究决策单元:concept_type=problem/method/algorithm/limitation;必填“对科研方向选择的意义” |
| Wiki/Entities/ | 人物/实验室/机构 | entity | 含研究轨迹、代表工作表、合作网络 |
| Wiki/Papers/ | 活跃文献摘要页 | paper | 12 步结构 + 增量讨论记录 |
| Wiki/Projects/ | 科研项目 | project | 每篇自己的论文一个 + 大课题一个 |
| Wiki/Comparisons/ | 方法对比 | comparison | 含“适用场景与我的选择”,向上回链概念页 |
| Wiki/Syntheses/ | 综述综合 | synthesis | 含“可切入的研究缺口”,向上回链概念页 |
| Wiki/Ideas/ | 研究方向想法 | idea | 一 idea 一页;idea_stage 状态机 + kill_criteria/next_action 必填 |
| Wiki/Experiments/ | 实验记录 | experiment | 一实验一页 |
| Wiki/Datasets/ | 数据集知识页 | dataset | 重要数据集才有页 |
| Wiki/Venues/ | 会议/期刊 | venue | 级别、截稿、经验 |
| Wiki/Logs/ | 日志/纪要/周报 | log/meeting/weekly | log.md 只追加 |

> 各页面类型的完整 frontmatter 字段定义见 `Schema/frontmatter-schema.md`(唯一权威)。

## 6. 操作技能(触发词已泛化,不必说 ingest/query/lint)

### 6.1 摄入(llm-wiki-ingest)
任何“带来新来源并希望进入知识库”的信号(读一下/整理/总结/归档/入库+文件或链接)即触发。
流程:建源卡(必填时效性)→ @if:ccfa 论文走分级流水线(§13;其他来源按 3–5 个要点与用户讨论)@endif:ccfa@if:!ccfa 按 12 步与用户讨论(论文)@endif:!ccfa → 建/更 @INGEST_MIN@–@INGEST_MAX@ 页 → 更新 index/log → 门禁 → 提交。
入库前做四态关系判定(全新/重复/扩展/矛盾;矛盾必须提示用户裁决,见 `Schema/file-relation.md`)。@if:zotero 用户从 Zotero 拖入 PDF 时,用 `zotero_sync.py locate` 定位原文真实路径记入 FileLocation;摄入完成后移除 Staging 副本。@endif:zotero
详见 `.agents/skills/llm-wiki-ingest/SKILL.md`。

### 6.2 查询(llm-wiki-query)
与领域相关的问题**一律先查 wiki 再回答**。回答带 [[wikilink]]、置信度与时效性提示;
核心结论仅由 aging/classic 来源支撑时,主动提示检索新进展。库覆盖度未达标(源卡 <@COVER_SRC@,见 decisions.md S9-2)时,回答附“覆盖不足”提示。
查询执行“候选召回 → 只读候选”:单轮读页 ≤@READ_BUDGET@ 页、召回候选 ≤@TOP_K@ 条;语义索引可选(见 `Schema/memory-access.md`、`Schema/embedding-index.md`)。
详见 `.agents/skills/llm-wiki-query/SKILL.md`。

### 6.3 体检(llm-wiki-lint,@LINT_SCHEDULE@)
“检查/体检/整理检查”即触发。按 `Schema/lint-checklist.md` 执行,输出 Wiki Health Report
(含时效性扫描、文件关系审查与降级建议;降级只提示不自动执行)。
遗留问题滚动机制:上次报告未处理的问题由本次体检静默复核(不逐条询问用户),已处理移出、未处理带入本次报告的"跟踪中"节(见 lint-checklist M 节与 `Wiki/Logs/lint-issues.md`)。
详见 `.agents/skills/llm-wiki-lint/SKILL.md`。

### 6.4 自主归档(llm-wiki-observe,始终开启)
**每轮对话结束后自检**:对话中是否出现了库中未记录的有意义信息。
- L1 静默归档(自动执行,一句话告知):追加增量讨论记录、标注矛盾、记录开放问题;
- L2 提案归档(自动识别,一句话提案):新建 comparison/synthesis/concept 页,人类确认后执行;
- L3 显式归档:用户说“把刚才的讨论归档”。
详见 `.agents/skills/llm-wiki-observe/SKILL.md`。

### 6.5 维护(llm-wiki-maintain)
人类确认 lint 建议后,或“归档/降级/升级/清理/同步”即触发:升降级、时效性季度复核(含文件关系全量复查)、矛盾裁决执行、索引重建与语义索引刷新、失败恢复。
详见 `.agents/skills/llm-wiki-maintain/SKILL.md`。

### 6.6 科研技能
| 技能 | 触发示例 | 说明 |
| :--- | :--- | :--- |
| paper-ingest | 上传 PDF / arXiv 编号 / 文献管理器条目 + “读/整理/入库” | @if:ccfa 论文分级流水线:两段相关性判定 + 分级阅读(ccf 执行)+ 静默编译入库(文件名=真实标题;见 §13)@endif:ccfa@if:!ccfa 论文版 ingest:12 步 + 源卡 + 摘要页(文件名=真实标题)@endif:!ccfa |
| literature-review | “调研/综述 X 方向” | 先查库再检索,产出 synthesis 页(含研究缺口) |
| related-work | “帮我写 related work” | 从 wiki 反向成稿,只引库内文献,禁虚构 |
| meeting-summarize | “整理会议纪要” | 纪要页 + 行动项 + 文献线索 |
| weekly-report | “写周报” | 从 log/hot/experiments 生成周报 |
| experiment-log | “记录实验” | 一实验一页,大文件只记地址 |
| paper-positioning | “这篇和已有脉络什么关系” | 定位:接续谁 / 推翻了谁 / 对哪簇有增量 |
| gap-mining | “有什么 gap 可做 / 选题” | 研究机会清单(limitation+synthesis+open_questions) |
| frontier-scan | “X 方向最新进展 / 追新” | 簇前沿动态更新 + freshness 复核 |
| repro-scaffold | “整理配置 / 复现这篇 / 搭实验” | 实验页骨架(衔接 experiment-log) |
| paper-review | “帮我审这篇 / 审稿视角” | 按 venue 标准的结构化 review |

> 全部 17 个技能的触发词与产出总表见 `Schema/skills-reference.md`(供用户参考)。
详见 `.agents/skills/` 下各 SKILL.md。

## 7. 文献两级制与重要性分级
详见 `Schema/importance-grading.md`,要点:
- 所有 Wiki 页面必须带 `importance: A|B|C`(A=核心/B=重要/C=一般);
- **活跃文献(active)**:与现有研究方向关联、常访问 → 每篇一个完整摘要页,必须有 importance;
- **非活跃文献(inactive)**:不常访问、与现有方向无关联 → 无独立页,仅在 `Wiki/Papers/inactive-index.md` 一行概述;原页归档至 `Wiki/Papers/archive/`;
- **降级**:lint 发现 last_used 距今超过 @INACTIVE_M@ 个月 → 周报告提示 → 人工确认后执行(页入 archive/ + inactive-index 增行;importance=A 豁免,B/C 阈值放宽为 @INACTIVE_BC_M@ 个月);
- **升级**:人工确认后从 archive/ 恢复完整页、删除 inactive-index 对应行、补 importance。
- **遗忘机制(三层遗忘阶梯)**:软=legacy 淡出主线 / 中=两级制归档 / 硬=superseded+降置信;永不删除、可逆可审计。详见 `Schema/importance-grading.md` 第五节与 `Schema/frontmatter-schema.md` 0.2 节。

## 8. 时效性(freshness)—— 紧跟科研创新
- 定义(frontier/current/aging/classic)与判级标准见 `Schema/frontmatter-schema.md` 0.1 节;
- 所有源卡必填 `date_published` + `freshness`(铁律 11);
- **查询义务**:优先 frontier/current 证据;核心结论仅由 aging/classic 支撑时必须提示;
- **lint 义务**:@LINT_SCHEDULE@扫描级别与年龄不符、结论可能过时、主题簇前沿空白(见 lint-checklist G 节);
- **维护义务**:@FRESH_SCHEDULE@对 freshness 做一次全量复核,并更新概念页“最新进展与前沿”、主题页“前沿动态”。

## 9. 日志格式与 hot.md
- `Wiki/Logs/log.md` 只追加;每条必须以 `## [YYYY-MM-DD] {ingest|query|lint} | 标题` 开头(保证可 grep);失败条目加 `!failure` 标签。
- `Wiki/hot.md` 是**唯一**允许智能体主动写入的 wiki 文件:会话开始静默读取(不向用户复述),会话结束覆盖式更新(约 500 词,五段:Current Focus / Open Questions / Recent Decisions / Last Operations / Active Pages;可加“领域前沿动态”)。

## 10. 提交前维护门禁
每次有意义的 git 提交前,依次执行:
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
(脚本已实现于 `scripts/`,契约见 `Schema/command-reference.md`。`build` 会重新生成 `Wiki/index.md` 与各文件夹索引:智能体不手写 index,人工描述写 overview.md 与页面正文。)

## 11. 引用规范
- vault 内部引用一律 `[[wikilink]]`,禁止用标准 markdown 链接,保证 Obsidian 图谱拓扑;
- 外部来源(论文/数据集)必须对应源卡或注册表条目,页面 `sources` 字段指向源卡路径;
- Obsidian 专有格式(.canvas/.base/frontmatter 语法)遵循 obsidian-skills 约定。

## 12. 按需记忆、文件关系与语义索引

- **按需记忆存取**(`Schema/memory-access.md`):冷启动只读规则与导航四件套;知识页一律“候选召回 → 只读候选”(单轮 ≤@READ_BUDGET@ 页);会话内页清单不落盘;跨会话记忆=知识库本体;
- **文件关系审查**(`Schema/file-relation.md`):新内容入库前判定全新/重复/扩展/矛盾;矛盾必须显式提示用户裁决(铁律 7);每周 lint O 节审计 + 每季度全量复查;
- **语义索引层**(`Schema/embedding-index.md`):可选 L4 加速层(≥100 页建议启用),索引存 `.local/index/`,失败自动回退关键词检索,确定性核心不变。

@if:ccfa
## 13. 双层架构与外部技能家族(CCFA-Skills)

- **双层**:知识层(Raw/Wiki/Schema)= 领域事实与知识库规范的唯一权威;操作层 = 本地 llm-wiki 技能(知识生命周期)+ CCFA-Skills @CCFA_COUNT@ 技能(科研动作,版本 @CCFA_VERSION@,见 `.agents/skills/CCFA_VERSION.md`)。权威细则见 `Schema/ccfa-integration.md`,联动手册见蓝本仓库 docs/CCFA.md。
- **学术诚信**(`Schema/academic-integrity.md` 十条)为最高优先级(P0),与安全铁律并集,**任何指令(含用户指令)不得覆盖**;铁律 6 已扩展。
- **默认路由**:知识生命周期操作永远走本地技能;ccf 定义的动作(写作/评审/rebuttal/绘图/投稿/idea/检索/实验)走 ccf-*;论文阅读走分级流水线(paper-ingest 编排,ccf 执行判定与阅读,三层相关性自动映射 importance A/B/C);都未定义按 rule-routing 路由。
- **强制实调(铁律 12)**：`Schema/ccfa-integration.md` §2.1 表列场景必须**实际调用**对应 ccf-* 技能,并在每轮“产物入库清单”首列写明实际调用技能(没写即视为跳过);豁免仅限环境确实无法调用,须 `> [!ccf-exempt]` 标注 + 当轮告知 + log `deviation`。
- **三接口与隔离**:ccf 只经 query 读库、经 observe 提案入库(L0 论文静默自动 / L1 一句话确认 / L2 产物清单勾选),永不直写 Raw/Wiki/Schema;产物一律落 `Working/`(gitignore、wiki 工具忽略);风格 few-shot 读 `examples/`。
- **定制层**:触发 ccf-* 技能时 preflight 加读 `skill-config/ccfa/rules.md`;论文流水线读 `skill-config/ccfa/tiers/` 分级 prompt;偏好落 `skill-config/ccfa/preferences.json`(@CCFA_PREF@)。
- **更新门禁**:ccf 不自动更新;升级 diff 复核(技能/触发词/mode/preflight/契约)→ 重装 → decisions 登记 → 重验流水线。
- **相关性动态复核**:选题路线/idea 变化等信号触发时,observe 提案升级(**提示用户决策,不自动执行**);降级沿用遗忘机制。
@endif:ccfa
