---
name: llm-wiki-query
description: 从 Wiki 检索并回答问题,带时效性意识、科研回答结构与自主归档联动。
when_to_use: 用户提问时;与领域相关的问题默认先查库。
---

# 查询技能 llm-wiki-query

## 触发识别(泛化,用户不必说“query”)
- 任何可能由知识库回答的问题:“我们库里怎么看 X”“总结一下 X”“X 和 Y 有什么区别”“哪些论文讲过 Z”“帮我回忆一下”;
- 默认策略:**与@FIELD_ZH@/研究相关的问题,一律先查 wiki 再回答**,不询问用户要不要查;
- 明显与库无关的闲聊/编程问题不触发,按正常对话处理(但仍运行 observe 自检)。

## 工作流
0. **冷启动导航**(仅本会话首次):读 `Wiki/overview.md` + `Wiki/hot.md` + `Wiki/index.md`(只读导航层,不读知识页正文;见 memory-access.md);
1. **候选召回**:经 `search-catalog`(或语义索引,见 embedding-index.md)召回 ≤@TOP_K@ 条候选,按 freshness/importance 排序(优先 frontier/current 来源);
2. **只读候选**:单轮读页 ≤@READ_BUDGET@ 页,超出 → 列出候选清单按需扩读;读过的页(论文页 `last_used` 距上次 >@LASTUSED_D@ 天则更新为当天);
3. 回答:用 [[wikilink]] 引用;给出置信度;注明证据来源的时效性;
4. **时效性义务**:若核心结论仅由 aging/classic 来源支撑,主动提示“该结论基于 X 年前的工作,建议检索近 @FRONTIER_M@ 个月新进展;需要我帮你搜 arXiv 吗?”;
5. **归档联动**:回答后运行 llm-wiki-observe 自检(见该技能);
6. 更新 `Wiki/Logs/log.md`(query 条目)。

## 科研优化
- **覆盖度义务**:源卡总数 <@COVER_SRC@ 或目标主题簇 <@COVER_CLUSTER@ 篇(见 decisions.md S9-2)时,回答末尾附一句“库覆盖度未达标(当前 N 篇源卡),本结论仅作参考、不宜直接作为决策依据”;
- **研究性问题的回答结构**(找 gap/方法适用性/场景迁移类):相关页要点 → 矛盾提示 → 开放问题 → 建议跟进方向;
- 回答很有价值但库中无对应页面 → 主动提议归档为 comparison/synthesis(见 observe 的 L2);
- 不编造:库中无记录就明说“库中无记录”,可提议检索新文献再入库;
- 用户问“我们有什么 gap 可做”时,汇总各页 open_questions 与 synthesis 的“可切入的研究缺口”。
