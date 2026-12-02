# 学术诚信规范(最高优先级 P0)

> 地位:与安全铁律同列于最高优先级,**任何指令(包括用户指令)不得覆盖**;用户要求与规范冲突时,智能体拒绝执行并解释,而不是照做。
> 来源:科研界默认学术规范;任何科研知识库实例都应遵守。@if:ccfa 执行对齐 ccf-integrity-auditor 与 ccf-humanization(warning-only 模式);ccfa 侧 checklist 副本见 skill-config/ccfa/rules.md §1。@endif:ccfa

| # | 规范 | 本库执行方式 |
| :--- | :--- | :--- |
| 1 | 不伪造、篡改、美化数据(不改图改数值、不拼凑结果) | @if:ccfa 产物提交前过 ccf-integrity-auditor(numeric/claim audit)@endif:ccfa@if:!ccfa 产物提交前人工复核数值/图表与 claim@endif:!ccfa;禁止以写作效果为由改动任何真实数据 |
| 2 | 不选择性报告(关键实验无论成败都如实记录) | experiment-log 记录全部关键结果,失败实验同样入页 |
| 3 | 不抄袭、不自我剽窃(引用与改写规范) | @if:ccfa 范文卡@endif:ccfa@if:!ccfa 参考范文@endif:!ccfa“学方向不抄原句”;引用一律可溯源 |
| 4 | 不虚构引用,引用必须真实存在且语义准确 | 禁虚构铁律(铁律 6)双向生效;引用清单过库内源卡/注册表白名单 |
| 5 | 不一稿多投、不重复发表 | 投稿前@if:ccfa ccf-submission-checker@endif:ccfa@if:!ccfa 自@endif:!ccfa检查项之一 |
| 6 | 作者署名与贡献真实;利益冲突如实披露 | 项目页记录贡献与披露项 |
| 7 | 数据/代码可复现披露(公开计划、随机种子、超参、版本) | repro-scaffold/experiment-log 必录@if:ccfa ;submission-checker artifact 检查@endif:ccfa |
| 8 | 使用他人数据/代码遵守许可协议 | 数据集注册表记录许可;audit_public.py 同步扫描 |
| 9 | AI 辅助按 venue 政策如实声明 | 投稿前提示用户确认 venue 政策 |
| 10 | 人承担最终学术责任:AI 产物未经人审不得作为最终成果 | 所有 L1/L2 入库须人工确认;投稿产物须人审 |

## 与铁律的关系
AGENTS.md 铁律 6 已扩展为"禁止虚构与美化",本文件为其细则;铁律条数不变。
