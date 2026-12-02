# 决策记录(已敲定)

> 本文件记录构建过程中的全部敲定决策,供人类与智能体对齐;更新需人类确认。
> 本库由 SciKnot-ccfa-skills 蓝本生成,以下决策的默认值 = 蓝本清单(customize.yaml)的填写值;
> 蓝本自带的机制决策(源自源知识库实践)一并列出,便于检索。

## 一、全局细节(Q1–Q6)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| Q1 | 重要性级别 | A/B/C 三级,适用于所有文件类型 |
| Q2 | 非活跃判定 | lint 检查 last_used 超 @INACTIVE_M@ 个月 → 周 lint 报告提示降级(人工确认) |
| Q3 | 降级后处理 | 摘要页归档到 Wiki/Papers/archive/;升级时恢复 |
| Q4 | 超大文件阈值 | >@SIZE_MB@MB 不入库,只记结构化摘要+地址 |
| Q5 | 源卡摘要 | 保留作者原文 Abstract(非 AI 生成,便于检索) |
| Q6 | 增量讨论记录 | 每条 1–3 句、只追加;讨论深入则升格 Concept/Comparison 页并回链 |

## 二、架构决策(D1–D12)
| 编号 | 决策项 | 结论 |
| :--- | :--- | :--- |
| D1 | 主用智能体 | @AGENT@;入口文件 @ENTRY_FILE@(宿主原生支持 AGENTS.md 约定则自动加载;否则用工作区预设注入或会话开始时提示先读) |
| D2 | 目录命名风格 | B 风格(Raw/Wiki/Schema 大写) |
| D3 | 语言 | @LANGUAGE_RULE@;约束文档能用中文处一律用中文 |
| D4 | 文献工具 | @if:zotero Zotero 并用:PDF 由 Zotero/本地管理;Bibkey 对齐 Better BibTeX Citation Key@endif:zotero@if:!zotero 不依赖文献管理器:PDF 本地管理,bibkey 按“第一作者姓氏+年份+关键词”生成 @endif:!zotero |
| D5 | 论文页 frontmatter | 12 步结构 + 三遍读法分层 + 增量讨论记录(见 frontmatter-schema.md) |
| D6 | 研究领域 | @FIELD_ZH@(@FIELD_EN@) |
| D7 | 脚本语言 | Python;核心 wiki_tool.py 纯标准库 |
| D8 | 编辑器 | @if:obsidian 以 Obsidian 为主(GUI:图谱+Dataview)@endif:obsidian@if:!obsidian 以任意 Markdown 编辑器为主(不使用 Obsidian)@endif:!obsidian |
| D9 | PDF 存储 | 只存本地,不入 vault;地址记入源卡 FileLocation |
| D10 | 建设顺序 | 先做文献闭环(P0–P6),科研扩展(P7:会议/周报/实验/Venues)随后 |
| D11 | 实验记录粒度 | 一实验一页 |
| D12 | 项目页划分 | 每篇自己的论文一个 project + 大课题一个 project;开题/答辩素材放对应 project |

## 三、自主归档与科研化决策(①–⑤)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| ① | 自主归档 | observe 技能始终开启:L1 静默归档(增量记录/矛盾/开放问题,执行后一句话告知);L2 提案归档(新 comparison/synthesis/concept 页,自动识别+一句话提案);L3 显式归档;每轮对话后自检 |
| ② | 三类页面科研化 | entity 增 institution/role/research_focus/last_active_year + 研究轨迹/代表工作表/合作网络;comparison 增 comparison_type + 一句话结论 + “适用场景与我的选择”;synthesis 增 synthesis_type + “可切入的研究缺口” |
| ③ | 四操作科研优化 | 见各 SKILL.md:ingest 必填 freshness 与 claim↔证据表;query 时效性义务+研究回答结构;lint 时效扫描+开放问题汇总;maintain 季度时效复核 |
| ④ | 触发词泛化 | 每个技能含“触发识别”段(中文触发模式+边界);用户不必说 ingest/query/lint/maintain |
| ⑤ | 时效性参数 | 所有源卡必填 date_published + freshness(frontier ≤@FRONTIER_M@ 月 / current ≤@CURRENT_Y@ 年 / aging @CURRENT_Y@–@AGING_Y@ 年 / classic >@AGING_Y@ 年或奠基性工作);lint 校验、query 优先新证据、maintain @FRESH_SCHEDULE@复核;概念页/主题页含“最新进展/前沿动态”节 |

## 四、工具与目录决策(S4 / S5)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S4-1 | index 生成方式 | Wiki/index.md 与文件夹索引由 wiki_tool.py build 自动生成,智能体不手写(人工描述写 overview.md) |
| S4-2 | 断链检查 | lint 自动检查 [[wikilink]] 断链与 >@SIZE_MB@MB 存储违规 |
| S4-3 | 脚本实现 | scripts/ 纯 Python 3 标准库;全部子命令在测试库全量验证 |
| S5-1 | 规则分层路由 | 新增 Schema/rule-routing.md:四步判定(危险或丢人→L1 铁律;静态规范→Schema;操作流程→技能;知识→Wiki);L1 守门:铁律 ≤@MAX_LAWS@ 条、全文 ≤@MAX_LINES@ 行;observe 自动识别新规则并路由提案,maintain 负责落盘与瘦身 |
| S5-2 | 目录落地 | Raw/Wiki 全套目录 + 引导文件(log/hot/overview/inactive-index/registry)+ .gitignore + tutorial;git 维护门禁启用 |

## 五、命名与 Zotero 决策(S7)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S7-1 | 论文摘要页命名 | 文件名 = 真实论文标题(英文论文用英文标题);bibkey 入 frontmatter `bibkey` 字段;源卡仍为 {bibkey}.md |
| S7-2 | 作者姓名 | 每篇论文的第一、第二作者一律记英文全名(不写中文名);人物实体页用英文文件名,中文名入 aliases |
@if:zotero
| S7-3 | PDF 自动定位 | 用户从 Zotero 拖入 PDF 后,用 zotero_sync.py locate 按标题定位条目,FileLocation 记 Zotero storage 真实路径(不记拖拽临时路径) |
| S7-4 | bib 自动生成 | 不再要求手工导出:zotero_sync.py bib 直读 zotero.sqlite 生成 Raw/Bibtex/zotero.bib;citekey 冲突自动消歧 |
| S7-5 | Staging 清理 | paper-ingest 完成后,Staging 中的拖入副本移除(信息已编译进 wiki,原文在 Zotero) |
@endif:zotero
## 六、页面机制决策(S8)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S8-1 | venue 自动检查 | 摄入新论文时自动检查 venue:Wiki 无记录则搜索并创建 venue 页,**只填级别(tier)与大致截稿节奏(cadence)两项**;cadence 查不到 → 留空,@LINT_SCHEDULE@ lint 提示用户;不编造 |
| S8-2 | 概念四维化 | 概念页改为研究决策单元:concept_type=problem(解决的问题)/method(创新点)/algorithm(算法特点)/limitation(局限性),必填“对科研方向选择的意义”;limitation 概念由@LINT_SCHEDULE@ lint 汇总进研究机会清单 |
| S8-3 | 实验页状态字段 | 实验运行状态用 `experiment_status`(planned/running/done/failed);全局 `status` 专表遗忘状态(active/legacy/superseded),两者不复用(模板 experiment-note.md 同步) |

## 七、治理机制决策(S9:遗忘/覆盖度/场景技能/安全协议/拓扑/拐点/插件)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S9-1 | 遗忘机制 | 三层遗忘阶梯:软=legacy 淡出主线 / 中=文献两级制归档 / 硬=superseded+降置信;触发信号四类(时效老化/被推翻/方向漂移/last_used 辅助);importance=A 豁免降级建议、B/C 阈值放宽 @INACTIVE_BC_M@ 个月;永不删除、可逆可审计。定义见 importance-grading.md 五,字段见 frontmatter-schema.md 0.2 |
| S9-2 | 覆盖度门槛 | @COVER_SRC@-source 测试:源卡 ≥@COVER_SRC@ 且目标主题簇 ≥@COVER_CLUSTER@ 篇后,库结论方可作决策依据;未达标时 query 回答附“覆盖不足”提示;lint J 节每周检查 |
| S9-3 | 场景技能 | 新增 5 个:paper-positioning(定位)/gap-mining(找缺口)/frontier-scan(追新)/repro-scaffold(复现)/paper-review(审稿);技能总表 Schema/skills-reference.md(共 17 技能) |
| S9-4 | 运行安全协议 | 三协议合并进 Schema/safety-protocols.md:操作前 log 末尾检查、批量 token 预算 @TOKEN_PCT@、失败写 !failure;ingest/observe 技能加预检步骤;lint L 节自检 |
| S9-5 | 图谱拓扑 | 树优于簇:hub 成员 >@HUB_MAX@ 拆簇、单页入链 >@GRAV_RATIO@× 次大预警、新页必归簇、synthesis 回链;规则入 lint-checklist K 节与 domain.md §8;wiki_tool.py lint 增加入链统计与重力井预警 |
| S9-6 | 规模拐点 | 拐点表:@COVER_SRC@ 源卡(覆盖度验证)/50 页(概念页按簇分子目录)/100 页(启用 qmd 语义预载)/200+ 页(技能与 Schema 外移,本库已提前模块化);lint/doctor 输出规模对照 |
| S9-7 | 提效配套 | Obsidian 插件清单 Schema/obsidian-plugins.md(含配置要点与防污染边界);@if:scheduled @AGENT@ 定时任务:@LINT_SCHEDULE@ lint 提醒、@FRESH_SCHEDULE@ 时效复核@endif:scheduled |

## 八、作用域与遗留问题决策(S10)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S10-1 | 规则作用域 | AGENTS.md 及全部引用规则(Schema/、.agents/skills/、scripts/ 契约)仅在本知识库根目录内生效,目录外不适用;@if:scheduled @AGENT@ 自动化 lint 定时任务绑定本知识库为唯一执行根目录@endif:scheduled |
| S10-2 | lint 遗留问题滚动 | 新增 Wiki/Logs/lint-issues.md 遗留问题清单;lint 前静默复核验收判据、已处理移出(记入"已解决"节)、未处理带入下次报告("跟踪中"节,含滞留周数);规则见 lint-checklist M 节;wiki_tool.py NAV_NAMES 收录该文件 |

## 九、报告、阅读深度与 Idea 页决策(S11 / C)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S11-1 | 周报格式改版 | Wiki Health Report 改为中文可读版:总评 + 一句话结论 → "需要你确认 / 跟踪中 / 本周新发现 / 已解决"四节 → 建议下一步 → 技术明细折叠区;每条 ≤2 行、确认项 ≤5 条、正文 ≤60 行;用户只读前三节。规则见 lint-checklist H 节与 lint 技能输出纪律 |
| S11-2 | idea_stage 与 status 分离 | `idea_stage`(seed/exploring/validated/committed/parked/abandoned)描述想法成熟度;全局 `status`(active/legacy/superseded)仍表示页面遗忘状态,两者不复用 |
| S11-3 | Idea 页类型 | 新增 `Wiki/Ideas/` + tag `idea`:一 idea 一页(不是一对话一页),对话/会议原文进 `Wiki/Logs/meetings/`;字段见 frontmatter-schema.md §9,模板 `_templates/idea-note.md`;lint 校验 `idea_stage` 合法性与 `novelty_claim/kill_criteria/next_action` 非空 |
@if:depth-auto | C1 | 阅读深度判定 | 默认由智能体按“读前三问”自行判定筛读/精读/批判;用户明确要求时以用户要求为准,不自行更改 @endif:depth-auto@if:!depth-auto | C1 | 阅读深度判定 | 阅读深度由用户明确指定;未指定时默认筛读,并在摘要页提示可要求精读/批判读 @endif:!depth-auto |
@if:method-focus | C2 | 方法部分着重展开 | 解读论文时方法部分是重点:§5 方法详解任何阅读深度都必须展开到“能讲清机制”的程度,不得三句话带过(结构 A–E 见模板 paper-note.md;流程规则见 paper-ingest SKILL.md);筛读填 A–D、精读补 E、批判补复现级细节;已有论文页同步按此补强 @endif:method-focus |

## 十、待定事项(后续再敲)
- 目标会议/期刊列表(Venues 种子数据;蓝本已按清单 target_venues 生成种子页,可继续补充);
- 主题簇 taxonomy 最终确认(见 domain.md 初稿);
- 大课题名称与在写的论文(Projects 种子;蓝本已按清单 big_projects 生成);
- 仓库是否推远端(当前约定:@REMOTE_STRATEGY@);
- archive/ 的 index 生成策略(随 build 一并生成)。

## 十一、上下文记忆与文件关系决策(M)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| M1 | 按需记忆存取 | 会话冷启动只读规则+导航四件套(AGENTS/overview/hot/index);知识页一律“候选召回 → 只读候选”(候选 ≤@TOP_K@ 条、单轮读页 ≤@READ_BUDGET@ 页);会话内“已读页+一句话要点”草稿不落盘;跨会话记忆=知识库本体,禁止碎片记忆文件。细则见 Schema/memory-access.md |
| M2 | 文件关系四态审查 | 新文件/新内容入库前判定全新/重复/扩展/矛盾(file-relation.md);矛盾必须显式提示用户裁决、双方 [!contradiction]+conflicts_with 互指、未裁决不得删除任一方;周 lint O 节审计(未裁决超 @CONFLICT_W@ 周列入“需确认”),季度复核全量复查。铁律 7 同步扩展 |
| M3 | 语义索引层(可选 L4) | embedding 索引存 .local/index/(gitignore),≥100 页建议启用;契约:只读 Wiki/ 与 Raw/Sources/、只写 .local/index/、失败回退关键词检索;wiki_tool.py 保持纯标准库,索引由宿主工具承担(qmd 等)。细则见 Schema/embedding-index.md |

@if:ccfa
## 十二、CCFA-Skills 集成决策(S12)
| 编号 | 决策 | 结论 |
| :--- | :--- | :--- |
| S12-1 | 集成对象与安装 | mikubaka88/CCFA-Skills @CCFA_VERSION@(lean,MIT),18 个 ccf-* 技能全装至 `.agents/skills/`(bundle 分发,版本锁定与安装回执见该目录 CCFA_VERSION.md 与 .ccfa-release-receipt.json);`ccf-latex-templates` 为相邻资源目录 |
| S12-2 | 双层架构 | 知识层权威不变;操作层 = 本地 llm-wiki + ccf;默认路由/三接口/写权限矩阵见 `Schema/ccfa-integration.md` |
| S12-3 | 学术诚信 | 十条入 `Schema/academic-integrity.md`,P0 最高级(任何指令不可覆盖);AGENTS.md 铁律 6 措辞扩展(仍 12 条) |
| S12-4 | 产物隔离 | 新增 `Working/`(gitignore)、`examples/`、`skill-config/`;每轮 ccfa 产物输出"入库清单"由用户勾选(L2) |
| S12-5 | 入库自动化 | L0=论文阅读编译静默自动(白名单唯一,门禁照跑);L1=一句话确认;L2=清单勾选;原"12 步讨论确认 importance"正式修订为分级流水线自动判定、事后可调 |
| S12-6 | 论文流水线 | 三层相关性(高A/中B/低C)→ 两段判定(本地粗判+ccf screening 详判)→ ccf-paper-reviewer(scientific review+分级 prompt)→ 本地编译;范文卡提炼必选(中/高);低相关建 C 级简版页 |
| S12-7 | 配置层 | `skill-config/ccfa/{rules.md,tiers/paper-medium.md,tiers/paper-high.md,preferences.json}`;preflight=humanization→common→rules.md→目标技能;偏好默认 @CCFA_PREF@(必选,启用);两份分级 prompt 经源知识库实践审核定稿 |
| S12-8 | 动态相关性 | 五类信号→observe 提案升级(用户决策,不自动执行);降级沿用遗忘机制;lint 复核提醒 |
| S12-9 | 更新门禁 | ccfa 不自动更新;升级 diff 复核(技能/触发词/mode/preflight/契约)后重装并重验流水线 |
| S12-10 | ccf 场景强制实调(铁律 12) | `Schema/ccfa-integration.md` §2.1 表列场景(M1–M17)必须实际调用对应 ccf-* 技能,禁止由本地技能/编排器代做、禁止静默跳过;前置 humanization→common→rules 缺一即违规;唯一豁免=环境确实无法调用,须 `> [!ccf-exempt]` 标注+当轮告知+log deviation;每轮产物清单首列须写实际调用技能。同步落 AGENTS.md 铁律 12 与 §13、skill-config/ccfa/rules.md §8、lint-checklist N 节 |
| S12-11 | A 级论文必调 ccf-paper-reviewer | 高相关(A 级)论文的 Stage 3 必须实际调用 ccf-paper-reviewer,不得由编排器代读、不得以省 token 为由跳过;确因环境限制无法调用时,须在论文页顶部标注"未经 ccf-paper-reviewer 复核"并告知用户 |
@endif:ccfa