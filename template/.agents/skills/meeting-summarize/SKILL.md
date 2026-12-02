---
name: meeting-summarize
description: 把导师会议/组会内容编译为纪要页:决定、行动项、文献线索。
when_to_use: 用户粘贴/上传会议记录,或口述“今天的会…”,说“整理会议纪要”。
---

# 会议纪要技能 meeting-summarize

## 触发识别(泛化)
“整理今天的会议 / 组会纪要 / 把导师说的话记下来” → 本技能。

## 工作流
1. 原始记录(若有)存 `Raw/Sources/Meetings/`(保留原文);
2. 按 meeting-note 模板编译 `Wiki/Logs/meetings/{YYYY-MM-DD 主题}.md`:
   - 讨论要点、决定、行动项表格(事项/负责人/截止)、**文献线索**(提到的论文/数据集/工具);
3. 行动项关联:涉及实验 → 提示建 experiment 页;涉及项目 → 更新 project 页里程碑;
4. 文献线索 → 放入 `Raw/Staging/` 或直接走 paper-ingest 摄入;
5. build / log / 门禁 / 提交。

## 科研优化
- 导师反复强调的约束/偏好 → 按 `Schema/rule-routing.md` 路由:危险级进 AGENTS.md 铁律,否则 Schema 或 decisions;
- 会议中的领域观点 → observe L1 记入相关概念页“增量讨论记录”或 open_questions。
