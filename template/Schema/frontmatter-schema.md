# Frontmatter Schema(唯一权威)

> 所有 Wiki 页面必须带 YAML frontmatter。字段定义以本文件为准,修改需人类确认。

## 0. 全局字段(所有 Wiki 页面必填)
| 字段 | 值 | 说明 |
| :--- | :--- | :--- |
| importance | A \| B \| C | 见 importance-grading.md |
| created | YYYY-MM-DD | 创建日期 |
| updated | YYYY-MM-DD | 最近修改日期 |

允许的 tags 白名单:
`source, paper, topic, concept, entity, project, comparison, synthesis, dataset, venue, experiment, meeting, weekly, log, hot-cache, idea`

## 0.1 时效性(freshness)—— 所有源卡必填
| 值 | 含义 | 判级标准(按 date_published 距今) |
| :--- | :--- | :--- |
| frontier | 前沿 | ≤@FRONTIER_M@ 个月,需持续跟进 |
| current | 现行有效 | ≤@CURRENT_Y@ 年,暂未过时 |
| aging | 正在老化 | @CURRENT_Y@–@AGING_Y@ 年,引用前需核查新进展 |
| classic | 经典/奠基 | >@AGING_Y@ 年,或奠基性工作;思想常青但方法可能已被取代 |

规则:
- 所有 `Raw/Sources/` 源卡必须同时有 `date_published`(YYYY-MM-DD,至少到月)与 `freshness`;
- freshness 由智能体摄入时初判、人类可调;判级与年龄不符时,lint 会提示复核;
- 维护技能@FRESH_SCHEDULE@做一次时效性复核(见 llm-wiki-maintain);
- Wiki 页面不设 freshness 字段,时效性由其所引源卡推导(lint 检查)。

## 0.2 遗忘状态(status)—— 三层遗忘阶梯
所有 Wiki 页面可选字段(缺省 `active`):

| 值 | 含义 | 对应遗忘层 |
| :--- | :--- | :--- |
| active | 正常活跃(缺省) | — |
| legacy | 软遗忘:方向转移/被新页取代;淡出 index 主线但可检索,可升回 active | 软 |
| superseded | 硬遗忘:结论被推翻/方法被取代;保留页面并标注、降置信 | 硬 |

规则:
- 论文页的中遗忘由 `activity`(两级制)表达,不使用 legacy;论文页结论被推翻时可用 `status: superseded`(与 activity 并存);
- `status: superseded` 的页面正文顶部必须加 `> [!superseded]` callout:被什么推翻、日期、影响范围;相关断言标 `confidence: low`;
- 概念页 `status: legacy` 时,build 自动将其淡出 `Wiki/index.md` 簇主线(归入 Legacy 节);
- status 变更一律需人类确认;详见 importance-grading.md 第五节。

## 0.3 文件关系字段(entry_relation / conflicts_with)
- `entry_relation`(可选,入库时判定):new | duplicate | extension | conflict,记录该页入库时的四态判定(见 file-relation.md);
- `conflicts_with`(可选,数组):与本页存在未裁决矛盾的页面互指列表,**必须成对互指**;矛盾裁决解除后移除;
- 两者不参与 importance/遗忘判断,仅用于关系审计(lint O 节)。
## 1. 源卡 Raw/Sources/Papers/{bibkey}.md(等)
```yaml
---
Title: "论文标题"
Authors: ["第一作者 et al."]
Year: 2024
date_published: "2024-06-15"
Venue: "某会议"
PaperType: method        # theory|system|empirical|benchmark|survey|application
Arxiv: "2401.xxxxx"
DOI: "10.xxxx/xxxx"
Bibkey: "zhang2024example"
Abstract: "(作者原文摘要,可省略;非 AI 生成)"
FileLocation: "zotero://select/library/items/XXXX 或你的本地目录"
freshness: current       # frontier|current|aging|classic
Created: @DATE@
Processed: false
tags: ["source"]
---
```
> 源卡无正文(正文留空或仅一行链接)。FileLocation 只记地址,不存文件。

## 2. 论文摘要页 Wiki/Papers/{真实论文标题}.md
```yaml
---
tags: ["paper"]
topics: ["@EXAMPLE_TOPIC@"]
activity: active          # active|inactive;inactive 页只存在于 archive/
importance: B             # A|B|C,active 必填
reading_depth: skim       # skim(筛读,填1–4)|deep(精读,填1–8)|critical(批判,填全)
last_used: @DATE@         # 查询时若距上次>@LASTUSED_D@天则更新为当天
sources: ["Raw/Sources/Papers/zhang2024example.md"]      # 指向源卡(引用锚点)
bibkey: "zhang2024example"   # 与源卡文件名一致,用于两级制/覆盖检查
aliases: []
created: @DATE@
updated: @DATE@
---
```
> 摘要页文件名 = 真实论文标题(见 naming-conventions.md);正文结构见 `_templates/paper-note.md`(12 步框架 + 三遍读法分层 + 增量讨论记录);§5 方法详解为解读重点(见 decisions.md C2),任何阅读深度均须着重展开,不得三句话带过。结论被推翻时加 `status: superseded`(见 0.2 节)。

## 3. 概念页 Wiki/Concepts/
```yaml
---
tags: ["concept"]
concept_type: method   # problem|method|algorithm|limitation|paradigm|theory(四维研究决策单元)
topics: ["@EXAMPLE_TOPIC@"]
importance: B
status: active        # 遗忘状态:active|legacy|superseded(可选,见 0.2 节)
aliases: ["英文术语", "缩写"]
sources: ["Raw/Sources/Papers/zhang2024example.md"]
contradictions: []      # 列相互冲突的来源
open_questions: []      # 未解决的开放问题
created: @DATE@
updated: @DATE@
---
```
> 正文按四维结构组织(解决的问题/创新点/算法特点/局限性 + “对科研方向选择的意义”),见模板;limitation 类概念会被@LINT_SCHEDULE@ lint 汇总进研究机会清单。

## 4. 主题页(簇 hub)Wiki/Topics/
```yaml
---
tags: ["topic"]
importance: A
aliases: ["英文名"]
created: @DATE@
updated: @DATE@
---
```
> 正文必须含“## 本簇成员”表与“## 前沿动态”节。

## 5. 实体页 Wiki/Entities/
```yaml
---
tags: ["entity"]
entity_type: person      # person|lab|company|org
institution: "某机构"
role: "PI"              # PI/博士生/实验室/公司…
research_focus: ["方向关键词"]
topics: []               # 研究方向对应的主题簇
last_active_year: 2026
importance: B
sources: []
aliases: []
created: @DATE@
updated: @DATE@
---
```
> 人物实体页文件名用英文名(如 `Zhiyong Yu.md`),中文名放 aliases;正文含“研究方向与研究轨迹”“代表工作(表格)”“合作网络”“与我的关系”(见模板)。

## 6. 项目页 Wiki/Projects/
```yaml
---
tags: ["project"]
importance: A
status: active          # active|paused|done
project_type: thesis    # thesis(自己的论文)|major(大课题)|side
topics: []
sources: []
created: @DATE@
updated: @DATE@
---
```
> 约定:每篇自己的论文一个 project;大课题一个 project;开题/中期/答辩素材放对应 project 页。

## 7. 对比页 / 综合页
```yaml
---
tags: ["comparison"]      # 或 synthesis
comparison_type: method   # comparison 专属:method|dataset|venue|setting
synthesis_type: survey    # synthesis 专属:survey|related-work|idea-map|timeline
topics: []
importance: B
sources: ["Raw/Sources/Papers/a.md", "Raw/Sources/Papers/b.md"]
related: ["[[概念甲]]"]   # 必填:向上回链取材的概念页
filed_from_query: true
created: @DATE@
updated: @DATE@
---
```
> 被取材的概念页正文需回链 `see also: [[本页]]`;synthesis 正文必须含“可切入的研究缺口”节。

## 8. 阶段 7 启用的页面(先行定义,模板见阶段 2)
- 数据集页(dataset):`name/task/scale/format/stored_at(地址)/license/importance`;
- 会议期刊页(venue):`full_name/short_name/tier(级别,如 CCF-A/B/C 或 SCI 分区)/cadence(大致截稿节奏)/frequency/deadline/importance`;venue-check 自动创建时**只填 tier 与 cadence 两项**;cadence 查不到时留空,@LINT_SCHEDULE@ lint 提示用户。
- 实验页(experiment):`project/hypothesis/config/result/conclusion/date/importance`;
- 会议纪要(meeting):`date/attendees/type(导师|组会)/decisions/action_items`;
- 周报(weekly):`week/YYYY-Www/project/summary/plan`;
- 日志(log):仅 `## [YYYY-MM-DD] {ingest|query|lint} | 标题` 前缀条目,无 frontmatter 亦可。


## 9. Idea 页
研究方向想法页:一个 idea 一页(**不是一次对话一页**)。对话原文/会议录音进 `Wiki/Logs/meetings/`,Idea 页只存提炼后的判断。

```yaml
---
tags: ["idea"]
idea_stage: exploring      # seed|exploring|validated|committed|parked|abandoned(必填)
topics: ["@EXAMPLE_TOPIC@"]
importance: A|B|C
origin: meeting            # meeting|paper-gap|discussion|replication
novelty_claim: "一句话说清与最近那篇的差别"
closest_work: ["[[最接近的页或文献名]]"]
advisor_feedback: "导师原话要点(不改写)"
kill_criteria: "什么情况下这个 idea 该死(必填)"
next_action: "下一步最小验证(必填)"
related: ["[[上游概念页]]"]
created: @DATE@
updated: @DATE@
---
```
> `idea_stage` 与全局 `status`(遗忘阶梯)分离:前者描述想法成熟度,后者描述页面是否被淡出/推翻。
> `kill_criteria` 与 `next_action` 必填——记录"为什么该死"比记录"它多好"更有用。
> Idea 页是叶子页,须向上回链至少一个 Concept 或 Topic 页;synthesis 页可汇总多个 Idea。
