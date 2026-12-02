---
name: frontier-scan
description: 扫描某主题簇的最新进展:检索新文 + 文献管理器,更新主题页"前沿动态"与 freshness。
when_to_use: 用户说"看看 X 方向最新进展 / 最近有什么新工作 / 帮我追新"。
---

# 前沿追踪技能 frontier-scan

## 触发识别(泛化)
"X 方向最新进展 / 最近有什么新工作 / 追新 / 更新前沿动态" → 本技能。

## 工作流
1. 确定目标主题簇;查库:该簇当前 frontier 来源(最近一篇的时间)与主题页"前沿动态"节现状;
2. 检索新来源(用户确认后执行):
@if:arxiv   - arXiv:用 `scripts/arxiv_fetch.py` 按关键词拉取,建源卡到 `Raw/Staging/`;@endif:arxiv
@if:zotero   - 文献管理器:`zotero_sync.py list` 查找近期新增条目;@endif:zotero
3. 逐篇判定 freshness 与相关性;值得入库的走 paper-ingest(批量时遵守 safety-protocols 协议 2);
4. 更新主题页"前沿动态"节、相关概念页"最新进展与前沿"节;
5. build / log / 门禁 / 提交。

## 科研优化
- 输出:该簇近 @FRONTIER_M@ 个月动态小结(3–5 条)+ 对用户方向的影响;
- 检索失败或结果少时如实报告,不编造论文。
