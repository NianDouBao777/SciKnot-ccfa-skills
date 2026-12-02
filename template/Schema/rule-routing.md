# 规则分层路由(rule-routing)—— 一条新规则/新知识该放哪一层

> 目的:精确、可执行地回答“这条东西该放哪”。
> 思想来源:Karpathy 蓝本的 L1/L2 路由测试(“危险或丢人”测试 + “行为 L1 vs 知识 L2”分层),
> 结合本库实际文件布局扩展为四层路由。

## 0. 本库的四层(规则与知识的存放位置)
| 层 | 位置 | 加载时机 | 放什么 |
| :--- | :--- | :--- | :--- |
| L1 行为铁律 | AGENTS.md「核心铁律」 | 每会话开始必读 | 危险/丢人级硬约束:违反会损坏数据、破坏图谱、泄露隐私 |
| L3 规范细则 | Schema/*.md | 执行对应操作时按需读 | 格式、字段、命名、清单、命令契约(可以很长,不占每会话上下文) |
| 技能层 | .agents/skills/*/SKILL.md | 触发对应操作时读 | 操作工作流(一步步怎么做) |
| L2 领域知识 | Wiki/ | 查询时按需读 | “智能体知道什么”:概念、论文、实体、对比、综合(不是规则) |

## 1. 路由决策流程(四步判定,按顺序走,别跳步)
**第 0 步:先分类**
- 是“知识/事实”(某方法是什么、某论文的结论、某数据集的规模)→ 直接进 **Wiki/(L2)**,走 ingest/observe;流程到此结束。
- 是“规则/约束”(智能体应该怎么做、不能做什么、格式如何)→ 继续第 1 步。

**第 1 步:危险或丢人测试(决定是否进 L1)**
问:如果智能体不知道这条规则就犯错,后果是:
- **危险或丢人**(数据损坏、覆盖 Raw、破坏图谱拓扑、泄露隐私、虚构引用、静默丢信息)→ **必须进 AGENTS.md 核心铁律(L1)**;
- **只是不方便**(格式不统一、少一句描述、流程绕一点)→ 不进 L1,继续第 2 步。
补充判据:规则是否必须在**第一条操作发生之前**就生效(预防性)?是 → 倾向 L1。

**第 2 步:内容性质测试(决定 L3 规范 vs 技能层)**
- 静态规范(格式/字段/命名/分级/阈值)→ **Schema/**(frontmatter-schema / naming-conventions / importance-grading / rule-routing 自身);
- 某个操作的执行流程(摄入/查询/体检/维护/归档的具体步骤)→ **对应 SKILL.md**;
- 跨操作的已敲定决策 → **Schema/decisions.md**。

**第 3 步:频率与体积守门(L1 防膨胀)**
- L1(AGENTS.md)必须保持精简:**铁律 ≤ @MAX_LAWS@ 条;全文 ≤ @MAX_LINES@ 行**;
- 再重要的细则也只放 Schema/,在铁律里留一句 + 引用;
- 若 L1 超限,lint 会提示“Schema 瘦身”(把细则外移,铁律只留指向)。

**第 4 步:落盘与登记**
- 放入目标文件后:更新文件间交叉引用;把“新增了哪条规则、放在哪、为什么”记入 `Schema/decisions.md`。

## 2. 决策速查表
| 情形 | 放哪 | 例子 |
| :--- | :--- | :--- |
| 危险/丢人级硬约束 | AGENTS.md 铁律 | “绝不写 Raw/”“论文永不存全文”“禁虚构引用” |
| 静态格式/字段规范 | Schema/frontmatter-schema.md 等 | “源卡必填 freshness”“日期格式 YYYY-MM-DD” |
| 操作流程规则 | 对应 SKILL.md | “摄入先建源卡再讨论”“query 优先 frontier 证据” |
| 已敲定决策/阈值 | Schema/decisions.md | “降级阈值 @INACTIVE_M@ 个月”“>@SIZE_MB@MB 不入库” |
| 领域知识/事实 | Wiki/(L2) | “某方法是什么”“某论文的 claim” |

## 3. 现有规则索引(已按本流程归档,新增规则以此对齐)
| 规则 | 当前所在层 |
| :--- | :--- |
| @if:ccfa 铁律 1–12(写 Raw、全文、大文件、删页、index/log、引用、交叉引用、单写者、语言、回退、时效性、ccf 强制实调)@endif:ccfa@if:!ccfa 铁律 1–11(写 Raw、全文、大文件、删页、index/log、引用、交叉引用、单写者、语言、回退、时效性)@endif:!ccfa | L1 AGENTS.md §4 |
| frontmatter 字段定义与 freshness 判级 | L3 Schema/frontmatter-schema.md |
| 命名 / bibkey / 日期 / 禁止字符 | L3 Schema/naming-conventions.md |
| 重要性分级与文献两级制 | L3 Schema/importance-grading.md |
| 按需记忆与上下文管理 | L3 Schema/memory-access.md |
| 文件关系四态审查 | L3 Schema/file-relation.md |
| 语义索引层契约 | L3 Schema/embedding-index.md |
| lint 检查项 A–O | L3 Schema/lint-checklist.md |
| 命令契约与门禁序列 | L3 Schema/command-reference.md |
| 触发识别与操作流程 | 技能层 .agents/skills/* |
| 已敲定决策 Q/D/S | L3 Schema/decisions.md |
| 领域定义与主题簇 | L3 Schema/domain.md |
@if:ccfa
| CCFA 集成细则(双层/路由/三接口/仲裁链/更新门禁) | L3 Schema/ccfa-integration.md |
| 跨家族术语映射 | L3 Schema/term-mapping-ccfa.md |
@endif:ccfa
| 领域知识 | L2 Wiki/ |

## 4. 反面案例(放错层的后果)
- 把“源卡必填 freshness”只写进某个技能 → 其他操作建源卡时不知道 → 静态规范应放 Schema/;
- 把长清单塞进 AGENTS.md → 每会话白烧 token、铁律被淹没 → 细则必须外置;
- 把“某方法的定义”写进 AGENTS.md → 领域知识误入行为层 → 应进 Wiki/Concepts/;
- 把“绝不写 Raw/”只放在技能里 → 新会话在触发技能前就可能犯错 → 危险规则必须 L1。

## 5. 与新规则的协同
- 用户在对话中提出新规则(如“以后实验页都要记录随机种子”)→ observe 技能自动识别:
  按本文件路由,一句话报“建议放 X,原因:静态规范/操作流程/危险约束”,人类确认后落盘 + decisions.md 登记;
- lint @LINT_SCHEDULE@检查:L1 是否超限(铁律条数、行数)→ 提示瘦身;新规则是否已登记到 decisions.md。

@if:ccfa
## 6. 跨家族冲突(CCFA-Skills)
- CCFA-Skills 与本库规则冲突时,不按本文件四步路由,按 `Schema/ccfa-integration.md` §9 仲裁链 P0–P5 裁决(安全与诚信 > 用户指令 > 知识 > 流程 > 格式 > 未覆盖);裁决结果登记 decisions.md 并写 log(arbitration 条目);
- CCFA 家族内部冲突(SKILLS_CATALOG vs SKILL.md)按 SKILL.md 权威处理,本库不仲裁。
@endif:ccfa
