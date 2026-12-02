---
name: paper-review
description: 按审稿人视角评估一篇论文:按 venue 页级别与标准输出 review 意见。
when_to_use: 用户说"帮我审一下这篇 / 按审稿人视角看 / 这篇有什么问题"。
---

# 论文评审技能 paper-review

## 触发识别(泛化)
"审这篇 / 审稿视角 / 这篇有什么问题 / 帮我挑刺" → 本技能。

## 工作流
1. 读论文摘要页与源卡(未入库先 paper-ingest 至少到筛读深度);
2. 查 venue 页(tier/cadence)确定评审尺度:顶会按创新性+严谨性,期刊按完整性+实验充分性;
3. 输出结构化 review:
   - Summary(3 句);Strengths;Weaknesses(问题/设定/实验/写作);Questions to Authors;
   - 每条 weakness 标注对应库内证据(limitation 概念页中的记录、对比页结论);
   - 结论:accept / borderline / reject + 理由;
4. 与用户方向相关时,标注"对我们有什么启发 / 可攻击点";
5. 评审结论可归档到论文页增量讨论记录;记 log(query 条目)。

## 科研优化
- 引用库内 limitation 概念页与 comparison 页作证据,不凭印象挑刺;
- 不虚构评审标准:venue 页无记录的会议用一般标准并注明。
