# 运行安全协议(safety-protocols)—— 自进化循环的三道保险

> 思想来源:Karpathy 蓝本"Automation Safety & Recovery Protocols"。
> 本文件合并散落在技能中的安全规则,供所有写操作遵循;目标:防止部分写入、token 截断与静默腐烂。
> @LINT_SCHEDULE@由 lint L 节自检。

## 协议 1:操作前 log 末尾检查(防部分写入)
- 每次开始写 wiki 操作(ingest / observe / 维护)前,先读 `Wiki/Logs/log.md` 最后一条;
- 若最后一条是 ingest,但对应 `Raw/Sources/` 源卡缺失或对应 Wiki 页不完整 → **先报告失败,建议恢复或回滚,再开始新工作**;
- 未检查直接开始新写入视为违反协议(lint L 节追查)。

## 协议 2:批量 token 预算(防截断)
- 一次摄入 >3 个来源前,先估算总 token;
- 预估超过模型输出上限 @TOKEN_PCT@ → 必须拆成顺序会话,避免中途截断产生半成品页面;
- 拆分点选在来源边界,不在页面中间。

## 协议 3:失败显式记录(防静默腐烂)
- 任何操作失败(hook 失败、脚本非零退出、摄入中断)→ 立即向 `Wiki/Logs/log.md` 写 `!failure` 条目,说明失败的操作与影响范围;
- 未写 `!failure` 的失败 = 静默腐烂,lint L 节@LINT_SCHEDULE@追查;
- 恢复路径:maintain 技能的失败恢复流程(resume 或 rollback,人类确认)。

## 与既有规则的衔接
- 单写者规则见 AGENTS.md 铁律 8(并发层面);
- 性能工具回退见 AGENTS.md 铁律 10(工具层面);
- `!failure` 日志格式见 AGENTS.md §9;
- 本文件由 lint-checklist L 节@LINT_SCHEDULE@自检。
