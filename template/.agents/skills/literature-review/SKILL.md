---
name: literature-review
description: 调研某个主题:先查库,再检索新文献,产出 synthesis 综述页(含研究缺口)。
when_to_use: 用户说“调研/综述/梳理一下 X 方向 / X 的现状”。
---

# 文献调研技能 literature-review

## 触发识别(泛化)
“调研 X / X 方向现在做到哪了 / 帮我综述 X / 梳理 X 的研究现状” → 本技能。

## 工作流
1. **先查库**:按 llm-wiki-query 流程读 index/catalog 与相关概念页、synthesis 页(已有综述先复用);
2. **补新文献**:对近 @FRONTIER_M@ 个月无 frontier 来源的簇(见 lint 前沿空白),建议检索 arXiv/Semantic Scholar 等;用户同意后:
@if:arxiv   - 用 `scripts/arxiv_fetch.py` 批量建源卡到 `Raw/Staging/`;@endif:arxiv
   - 逐篇 paper-ingest(或批量摄入 + 人工挑重点精读);
3. **产出综述页** `Wiki/Syntheses/{主题}.md`(synthesis-note 模板,synthesis_type=survey):
   - 脉络与演变、主要方法线(谱系)、共识与争议、**可切入的研究缺口**(必填)、缺口与待读;
   - `related` 回链取材概念页;被取材概念页加 see also 回链;
4. build / log / 门禁 / 提交。

## 科研优化
- 综述页的“可切入的研究缺口”必须与用户课题对照,标注“为什么是机会、谁已接近”;
- 时效意识:优先 frontier/current 来源,aging/classic 仅作脉络梳理。
