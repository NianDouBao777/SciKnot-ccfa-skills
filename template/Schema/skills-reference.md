# 技能总表(供用户参考)

> @if:ccfa 全部 17 个本地技能 + 18 个 ccf-* 科研技能一览@endif:ccfa@if:!ccfa 全部 17 个技能一览@endif:!ccfa:技能名、触发示例、产出。触发词已泛化——说人话即可,不必背命令。
> 新技能落盘流程:建 `.agents/skills/{name}/SKILL.md` → AGENTS.md §6 登记 → 更新本表 → decisions.md 登记。

## 核心技能(5 个,始终可用)
| 技能 | 触发示例 | 产出 |
| :--- | :--- | :--- |
| llm-wiki-ingest | “读一下/整理/入库”+ 文件或链接 | 源卡 + @INGEST_MIN@–@INGEST_MAX@ 页编译 |
| llm-wiki-query | 领域相关问题,默认先查库 | 按需读取(候选召回→只读候选):带 wikilink/置信度/时效/覆盖度提示的答案 |
| llm-wiki-lint | “检查/体检/整理检查” | Wiki Health Report(中文可读版:需确认/跟踪/仅告知/已解决;@LINT_SCHEDULE@定时提醒) |
| llm-wiki-maintain | “归档/降级/升级/清理/同步” | 升降级、遗忘执行(legacy/superseded)、索引重建、失败恢复 |
| llm-wiki-observe | 始终开启,每轮对话后自检 | 静默归档(L1)/ 提案归档(L2,含遗忘提案) |

## 科研技能(6 个)
| 技能 | 触发示例 | 产出 |
| :--- | :--- | :--- |
| paper-ingest | 上传 PDF / arXiv 号 / 文献管理器条目 + “读/整理/入库” | @if:ccfa 分级流水线:相关性判定(ccf)+ 分级阅读(ccf-paper-reviewer)+ 编译入库@endif:ccfa@if:!ccfa 12 步摘要页 + 源卡@endif:!ccfa |
| literature-review | “调研/综述 X 方向” | synthesis 综述页(含研究缺口) |
| related-work | “帮我写 related work” | 只引库内文献的成稿 |
| meeting-summarize | “整理会议纪要” | 纪要页 + 行动项 + 文献线索 |
| weekly-report | “写周报” | 从 log/hot/experiments 生成周报 |
| experiment-log | “记录实验” | 一实验一页 |

## 辅助技能(1 个)
| 技能 | 触发示例 | 产出 |
| :--- | :--- | :--- |
| venue-check | 摄入新论文自动触发 / “查一下这个会” | venue 页(只填 tier + cadence,不编造) |

## 场景技能(5 个)
| 技能 | 触发示例 | 产出 |
| :--- | :--- | :--- |
| paper-positioning(定位) | “这篇和已有脉络什么关系 / 它接续了谁” | 研究线定位:接续 / 推翻 / 增量 |
| gap-mining(找缺口) | “有什么 gap 可做 / 选题” | 研究机会清单(含行动建议) |
| frontier-scan(追新) | “X 方向最新进展 / 追新” | 簇前沿动态更新 + freshness 复核 |
| repro-scaffold(复现) | “整理配置 / 复现这篇 / 搭实验” | 实验页骨架(衔接 experiment-log) |
| paper-review(审稿) | “帮我审这篇 / 审稿视角” | 按 venue 标准的结构化 review |

## 机制配套(按需记忆 / 文件关系 / 语义索引)
- 按需记忆存取:Schema/memory-access.md(冷启动四件套 + 候选召回→只读候选 + 会话内页清单);
- 文件关系四态审查:Schema/file-relation.md(全新/重复/扩展/矛盾;矛盾显式提示用户裁决);
- 语义索引层(可选 L4):Schema/embedding-index.md(.local/index/ 缓存,失败回退关键词检索)。

@if:ccfa
## 外部技能家族(CCFA-Skills @CCFA_VERSION@,18 个 ccf-*)
> 18 个 ccf-* 科研动作技能(写作/评审/rebuttal/绘图/投稿/idea 发展/文献检索与监控/实验设计与工程/完整性审计/范文提炼/项目脚手架与编排/家族维护),全量安装于 `.agents/skills/`,版本锁定见 `CCFA_VERSION.md`。
> 触发路由、与本地技能的 8 组分工、论文分级流水线与冲突仲裁详见 `Schema/ccfa-integration.md` 与 AGENTS.md §13;ccf 侧执行规则见 `skill-config/ccfa/rules.md`;联动手册见蓝本仓库 docs/CCFA.md。
@endif:ccfa
