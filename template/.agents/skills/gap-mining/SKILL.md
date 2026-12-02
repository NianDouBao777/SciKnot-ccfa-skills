---
name: gap-mining
description: 从库中挖掘可切入的研究缺口:limitation 概念页 + synthesis 缺口节 + open_questions,产出研究机会清单。
when_to_use: 用户问"现在有什么可做的 / 找找 gap / 选题方向"。
---

# 研究缺口挖掘技能 gap-mining

## 触发识别(泛化)
"有什么 gap / 可做什么 / 选题 / 下一步做什么 / 研究机会" → 本技能。

## 工作流
1. 汇总三个来源:
   - limitation 类概念页(concept_type=limitation)的"对科研方向选择的意义";
   - synthesis 页"可切入的研究缺口"节;
   - 概念页 open_questions、主题页开放问题、superseded 页清单(被推翻处 = 机会);
2. 按主题簇分组,对每条机会标注:为什么是机会 / 谁已接近(库内已有工作)/ 需要什么能力(数据/算力/理论);
3. 输出"研究机会清单":按与用户课题相关度排序,前 3 条各给一句行动建议;
4. 库覆盖不足(源卡 <@COVER_SRC@)时,提示先补覆盖再定选题,可提议用 literature-review 检索该簇 frontier;
5. 用户选定方向后,可提议建 project 页;记 log(query 条目)。

## 科研优化
- 只基于库内记录的缺口,不凭空编造;外部文献缺口必须注明来源;
- @FRESH_SCHEDULE@时效复核后更新清单。
