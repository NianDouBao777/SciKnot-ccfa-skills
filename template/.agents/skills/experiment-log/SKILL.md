---
name: experiment-log
description: 实验记录规范化:一实验一页,假设/设置/结果/结论,大文件只记地址。
when_to_use: 用户说“记录实验 / 实验结果出来了 / 跑完了一个实验”。
---

# 实验记录技能 experiment-log

## 触发识别(泛化)
“记录实验 / 实验结果 / 帮我记一下这次实验 / 跑完了” → 本技能。

## 工作流
1. 按 experiment-note 模板建 `Wiki/Experiments/{日期 主题}.md`(一实验一页):
   - 目的与假设(可证伪)、实验设置(数据集 → registry 条目、超参、硬件、种子)、结果(指标表)、结论、下一步;
2. 大文件原则:模型权重/大结果文件不入 vault,地址记入 `Raw/Data/registry.md`;
3. 关联 project 页(里程碑勾选);失败的实验也记录(结论 = “假设不成立” + 原因分析);
4. 实验结论若对某概念/论文有意义 → observe L1 追加增量讨论记录;
5. build / log / 门禁 / 提交。
