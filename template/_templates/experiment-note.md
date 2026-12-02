---
tags: ["experiment"]
importance: B
project: ""            # 所属项目页标题(必填,保证实验可归因)
experiment_status: planned   # planned|running|done|failed(注意:全局 status 专表遗忘状态,不可复用;见 decisions S8-3)
hypothesis: ""          # 一句话假设(可证伪)
date: <% tp.date.now("YYYY-MM-DD") %>
created: <% tp.date.now("YYYY-MM-DD") %>
updated: <% tp.date.now("YYYY-MM-DD") %>
---
# 实验名

%% 约定:一实验一页;文件名建议 日期+主题,如 "2026-11-25 采样率敏感性实验"。
涉及的大文件(模型权重/大结果文件)不入 vault,地址记入 Raw/Data/registry.md。%%

## 目的与假设
- 目的:
- 假设:

## 实验设置
- 数据集/数据划分:(链接 Raw/Data/registry.md 条目)
- 模型/方法/超参:
- 硬件与环境(版本、随机种子):
- 对比 baseline:

## 结果
- 指标表/图:
- 观察:

## 结论
- 假设是否成立:
- 意外发现:

## 下一步
- 
