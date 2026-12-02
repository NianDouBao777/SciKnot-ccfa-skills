# 搭建自检教程(tutorial)

> 按阶段逐项打勾;每个阶段完成即 git 提交(提交前自动跑维护门禁)。
> 本库由 SciKnot 蓝本生成,阶段 1–5 已在生成时完成。

| 阶段 | 验收项 | 状态 |
| :--- | :--- | :--- |
| P0 空仓库 | git init 完成;.gitignore 就位 | ✅ 蓝本生成 |
| P1 核心结构 | Raw/ 与 Wiki/ 全套目录 + 引导文件(log/hot/overview/inactive-index/registry) | ✅ 蓝本生成 |
| P2 Schema | AGENTS.md + Schema/ 规则文档 + 17 个技能 | ✅ 蓝本生成 |
| P3 模板 | _templates/ 15 个模板 | ✅ 蓝本生成 |
| P4 工具 | wiki_tool.py 全部子命令 + audit_public + 提交钩子 | ✅ 蓝本生成 |
| P5 首次摄入 | 第一篇真实论文:源卡 + 摘要页 + 概念/主题页;catalog/index/log 更新 | ⬜ 待完成 |
| P6 查询与体检 | doctor/build/lint/source-lint/audit 全通过;首次查询并归档 | ⬜ 待完成 |

## 维护门禁(提交前自动执行,亦可手动)
```
python scripts/wiki_tool.py --root . doctor
python scripts/wiki_tool.py --root . build
python scripts/wiki_tool.py --root . lint
python scripts/wiki_tool.py --root . source-lint
python scripts/audit_public.py --root .
```
