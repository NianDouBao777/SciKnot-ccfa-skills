---
name: weekly-report
description: 从 log/hot/experiments 生成周报页,可直接用于组会汇报。
when_to_use: 用户说“写周报 / 这周总结”,或每周末例行。
---

# 周报技能 weekly-report

## 触发识别(泛化)
“写周报 / 总结这周 / 周五了” → 本技能。

## 工作流
1. 读 `Wiki/Logs/log.md` 本周条目、`Wiki/hot.md`、`Wiki/Experiments/` 本周页;
2. 按 weekly-report-note 模板生成 `Wiki/Logs/weekly/{YYYY-Www 周报}.md`:
   - 本周进展(对比上周计划)、文献与知识库(新摄入 n 篇)、实验进展、问题与阻塞、下周计划、风险;
3. 更新 hot.md(Current Focus / Open Questions / Last Operations);
4. 若本周有 lint 的降级建议/时效复核建议 → 提醒用户;
5. build / log / 门禁 / 提交。

## 科研优化
- 周报页可直接复制到组会汇报材料;
- 阻塞问题超过 2 周未解决 → 写进相关概念页 open_questions 并在周报标注。
