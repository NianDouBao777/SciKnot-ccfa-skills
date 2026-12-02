# Lint 检查清单(@LINT_SCHEDULE@体检)

> 由智能体在 lint 工作流中逐项执行,输出 Wiki Health Report。
> 涉及“降级建议”的条目只提示,不自动执行。

## A. 基础检查
1. **矛盾**:两页对同一事实陈述冲突 → 列出页面与主张,建议用 `> [!contradiction]` callout 标注。
2. **孤儿页与断链**:0 入链页面列表(导航页 index/overview/hot/log 除外);`[[wikilink]]` 指向不存在页面的断链列表(wiki_tool.py lint 自动检查)。
3. **缺失页**:被提及 ≥3 次却无独立页的概念。
4. **陈旧主张**:已被新来源推翻或修正的旧结论;彻底被推翻的 → 建议走 superseded 流程(见 importance-grading.md 五)。

## B. 结构与簇检查
5. 每个概念/实体/论文页 `topics` 非空;主题页(hub)有“## 本簇成员”表;`Wiki/index.md` 含每个主题簇的节。
6. 每页 `importance` 必填且值合法(A/B/C);active 论文页必须有 importance,且 reading_depth ∈ {skim, deep, critical}。
7. 实体页完整性:每个实体页 sources 非空;代表工作链接指向存在的页面。
8. 增量讨论记录格式:每条带 `### [YYYY-MM-DD]` 日期,1–3 句。
9. **规则层守门**:AGENTS.md 铁律 ≤@MAX_LAWS@ 条、全文 ≤@MAX_LINES@ 行;超限 → 提示 Schema 瘦身(细则外移,铁律只留一句+引用)。
10. **Venue 信息检查**:每个 venue 页 `tier` 与 `cadence` 非空;缺失(尤其 venue-check 查不到截稿节奏的)→ 列入@LINT_SCHEDULE@报告通知用户补充。
11. **概念四维检查**:每个概念页 `concept_type` 必填且合法(problem/method/algorithm/limitation/paradigm/theory);limitation 类概念汇总进周报“研究机会清单”。

## C. 文献两级制检查
9. `inactive-index.md` 每行对应一张源卡、概述非空、无重复行。
10. `archive/` 内页面 activity=inactive;同一 bibkey 不得同时出现在 Papers/ 与 inactive-index。
11. **活跃度**:active 论文 `last_used` 距今超过 @INACTIVE_M@ 个月 → 列入“降级建议”(importance=A 豁免;B/C 阈值放宽为 @INACTIVE_BC_M@ 个月)。

## D. 来源检查
12. 每页 `sources` 指向存在的源卡;`source_count`(若有)与 sources 数量一致。
13. source-lint:源卡 Processed=true 但无 Wiki 覆盖 → 判失败。

## E. 综合页回链
14. 每个 Comparison/Synthesis 页被其取材的概念页回链;≤1 入链的列为“近孤儿”。

## F. 存储原则检查
15. vault 内不得存在 >@SIZE_MB@MB 的文件(检出即列为违规,移出 vault 并在 registry/源卡记地址)。
16. `Raw/Sources/{Papers,Surveys,Books}` 内不得出现全文(只允许源卡;正文为空或仅一行链接)。

## G. 时效性检查(freshness)
17. 所有源卡 `freshness` 必填且合法;`date_published` 格式正确(YYYY-MM-DD);缺失 → 列违规。
18. **级别与年龄不符**:age = today − date_published;如 current 但 >@AGING_Y@ 年、frontier 但远超 @FRONTIER_M@ 个月 → 列“需复核”,交 maintain @FRESH_SCHEDULE@复核。
19. **结论可能过时**:被引用 ≥2 次、但所有来源均为 aging/classic 的页面 → 列出并建议更新或检索新进展。
20. **前沿空白**:近 @FRONTIER_M@ 个月没有任何 frontier 来源的主题簇 → 建议检索该方向最新工作。
21. **自主归档审计**:近一周 observe 产生的归档条目均可追溯来源、无虚构。
22. **superseded 汇总**:本周新增与现存 `status: superseded` 页及被推翻结论清单 → 汇总进周报“研究机会清单”(被推翻处 = 研究缺口)。

## I. 遗忘审计(三层遗忘阶梯)
23. `status` 值合法(active|legacy|superseded,缺省 active);非法值 → 列违规;
24. `status: superseded` 页面须含 `> [!superseded]` callout(注明被谁推翻 + 日期);缺失 → 提示补;
25. `status: legacy` 页面必须出现在 `Wiki/index.md` 的 Legacy 节(可检索性);缺失 → 提示 build;
26. 遗忘可逆性:archive/ 与 inactive-index 一一对应;升级/撤销 superseded 路径畅通;被遗忘内容有迹可循。

## J. 覆盖度检查(@COVER_SRC@-source 测试)
27. 源卡总数 <@COVER_SRC@ → 报告“覆盖度未达标:库结论不应作为决策依据”(阈值见 decisions.md S9-2);达标后按“目标主题簇 ≥@COVER_CLUSTER@ 篇”逐簇核查;
28. 用 `source-scan` / `source-coverage` 输出每簇覆盖分布:0 覆盖的簇、“被提及 ≥3 次却无源卡支撑”的概念列表。

## K. 拓扑健康(树优于簇)
29. 主题页(hub)“本簇成员”表 >@HUB_MAX@ 行 → 建议拆簇(建子 hub);
30. 单页入链 >@GRAV_RATIO@× 次大页面(排除导航页)→ 重力井预警,建议重分配链接;
31. topics 为空或未归簇的页面 → 列“孤儿预备”;
32. synthesis 页入链 ≤1 → 提示被取材概念页补 see also 回链;overview.md 入链为 0 → 从 index.md 链接它。

## L. 运行安全自检(安全协议)
33. log.md 末尾是 ingest 但对应 sources 页缺失/不完整 → 提示恢复/回滚(见 Schema/safety-protocols.md);
34. 近一周批量摄入(>3 来源)未先估算 token 或超 @TOKEN_PCT@ 未拆分 → 提示;
35. 存在未处理的 `!failure` 条目 → 列出并建议处理。

## M. 遗留问题滚动机制(静默审查)
36. **体检前静默复核**:开始 lint 前先读 `Wiki/Logs/lint-issues.md`,不与用户逐条确认;
37. 逐条按“验收判据”核对:已满足 → 移出清单,记入本次报告"已解决"节;未满足 → 保留并累计滞留周数;
38. 本次新发现的未处理问题与遗留清单合并去重(位置 + 判据相同视为同一条);新增项分配 ID(L{YYYYMMDD}-{NN})与首次发现日期;
39. **体检后回写**:覆盖式更新 `Wiki/Logs/lint-issues.md`,只保留未处理项,不追加历史;
40. 未处理项写入报告"跟踪中"节:含首次发现日期、滞留周数,按严重度排序。

## H. 输出格式:Wiki Health Report(中文可读版)

> 面向用户的周报:**用中文、说人话、先结论后明细**。用户只需要读前三节,不必逐条回复。
> 用户不熟悉的术语(如"入链""孤儿页")首次出现时附一句白话解释。

```
# 知识库体检报告 · YYYY-MM-DD

**总评**:健康(无错误)/ 有提醒(无错误,有待确认项)/ 需处理(有错误或需修复项)
**本期一句话**:……(例:库状态良好;1 项等你确认,1 项在跟踪)

**库规模**:Wiki 页面 N 个 · 源卡 N 篇(门槛 @COVER_SRC@ 篇)· 问题合计 X 条(需确认 A / 跟踪 B / 仅告知 C)

## 🔴 需要你确认(A)
> 这些操作我不会自动做。回复编号(如 D1)或说"都处理"即可。
- D1【文献降级】papers/xxx.md 已 45 天未使用 → 建议归档为非活跃(移出活跃区,保留一行摘要)
- D2【补充信息】venues/xxx.md 缺"截稿节奏" → 请补一句(如"每年 3/6/9/12 月截稿")
- D3【内容更新】concepts/xxx.md 结论可能过时(来源全是 5 年前的)→ 可检索最新进展后更新

## 🟡 我在跟踪的遗留问题(B,不需要你回复)
- C1. 覆盖度 3/@COVER_SRC@,未达 @COVER_SRC@ 篇门槛(YYYY-MM-DD 起,已 1 周)→ 等新来源摄入即可
- C2. ……

## 🔵 本周新发现(仅告知,无需操作)
- 断链:concepts/a.md 引用了不存在的 [[B]](1 处)
- 时效:主题簇"某簇"近 @FRONTIER_M@ 个月无新来源 → 值得留意

## 🟢 已解决(本周)
- L20261126-01 覆盖度 3/@COVER_SRC@ → 已处理(现 @COVER_SRC@ 篇)

## 💡 建议下一步(3–5 条)
- ……

<details>
<summary>技术明细(排查时展开)</summary>

- 检查项 A–O 执行结果与编号对照
- 矛盾/断链/孤儿页/缺失页的精确位置与原始输出
- superseded 清单、遗忘审计、运行安全自检细节
</details>
```

### 报告编写规则
- **总评判定**:有 error 级问题 → "需处理";否则有"需要你确认"项 → "有提醒";否则 → "健康";
- 每条 ≤2 行:【类别】位置 · 现状 → 建议动作;
- "需要你确认"最多列 5 条,超出部分写"其余 N 条见技术明细";
- 报告正文 ≤60 行(不含技术明细);用户只读前三节;
- 与 lint-issues.md 的对应:A 类=本次新增待确认,B 类=遗留清单未处理项(带滞留周数),已解决项从清单移除并列入"已解决";
- 结束后覆盖式回写 `Wiki/Logs/lint-issues.md`(只留未处理项)。

@if:ccfa
## N. 集成健康检查(ccfa)

37. **Working 泄漏**:Wiki 页面 wikilink 或 sources 指向 `Working/` → 违规(产物与知识隔离);
38. **术语漂移**:页面正文出现 `Schema/term-mapping-ccfa.md` 未收录的外来术语 → 提示补表;
39. **相关性复核提醒**:skim+C 级论文页在选题路线/idea 变更后 30 天内未复核 → 列入周报"跟踪中"提示(见 importance-grading.md 八);
40. **强制实调与豁免审计**(铁律 12):① 检查 `Wiki/` 内 `> [!ccf-exempt]` 标注条目,逐条核对"是否环境确不可调用 + 是否已告知用户 + log 有无 deviation",缺任一项 → 列"需确认";② 检查 `Wiki/Logs/log.md` 近一周是否出现现象级信号(整轮 ccf 场景零调用、产物无技能名),有则提示补跑(见 `Schema/ccfa-integration.md` §2.1)。
@endif:ccfa

@if:ccfa
## O. 文件关系审查与语义索引状态

41. **入库判定记录**:近一周新增 Wiki 页面均有 `entry_relation` 字段或 log 中的 relation 判定记录(见 file-relation.md);缺失 → 列“需补记”;
42. **矛盾互指完整性**:`conflicts_with` / `contradictions` 必须成对互指(单方指向 → 违规);
43. **未裁决矛盾**:存在 `> [!contradiction]` 标注且超 @CONFLICT_W@ 周未裁决 → 列入报告“需要你确认”,提示用户裁决;
44. **重复文件检测**:同 bibkey 双页、同标题近似双页、同一来源重复源卡 → 提案合并(人工确认后由 maintain 执行);
45. **索引状态**:报告语义索引层状态(未启用 / 启用且新鲜 / 启用但过期;见 embedding-index.md);单轮读页数远超 @READ_BUDGET@ 的全库/整目录读取线索 → 一并提示。
@endif:ccfa
@if:!ccfa
## O. 文件关系审查与语义索引状态

37. **入库判定记录**:近一周新增 Wiki 页面均有 `entry_relation` 字段或 log 中的 relation 判定记录(见 file-relation.md);缺失 → 列“需补记”;
38. **矛盾互指完整性**:`conflicts_with` / `contradictions` 必须成对互指(单方指向 → 违规);
39. **未裁决矛盾**:存在 `> [!contradiction]` 标注且超 @CONFLICT_W@ 周未裁决 → 列入报告“需要你确认”,提示用户裁决;
40. **重复文件检测**:同 bibkey 双页、同标题近似双页、同一来源重复源卡 → 提案合并(人工确认后由 maintain 执行);
41. **索引状态**:报告语义索引层状态(未启用 / 启用且新鲜 / 启用但过期;见 embedding-index.md);单轮读页数远超 @READ_BUDGET@ 的全库/整目录读取线索 → 一并提示。
@endif:!ccfa
