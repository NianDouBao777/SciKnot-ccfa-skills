# @VAULT_NAME@ —— @FIELD_ZH@科研知识库 · 构建档案

> 本知识库由 [SciKnot-ccfa-skills 蓝本](https://github.com/NianDouBao777/SciKnot-ccfa-skills)(联动 CCFA-Skills 科研技能家族的知识库构建蓝本)按定制化清单(customize.yaml)生成;
> 生成后由使用方维护:一切机制与参数的说明见 `Schema/decisions.md` 与蓝本仓库的 docs/。

## 目录策略
| 位置 | 角色 |
| :--- | :--- |
| 本文件夹 | 实际知识库(vault)根目录,一切修改以这里为准 |
| 蓝本仓库(SciKnot-ccfa-skills) | 规则、工具与 CCFA 技能家族的来源;升级流程见蓝本 docs/MAINTENANCE.md §3.2 |

同步规则:规则文件(AGENTS.md/Schema/技能/模板/脚本)的改进,建议回流到蓝本仓库;
个人论文、个人数据与本机路径信息永不进入公开仓库;`.obsidian/` 机器生成配置只存在于 vault。

## 参考来源
- Karpathy LLM Wiki Stack:https://github.com/ScrapingArt/Karpathy-LLM-Wiki-Stack
- wanderloots LLM Wiki Core Setup:https://github.com/wanderloots-tutorials/vibe-coding/blob/main/wanderloots-llm-wiki-core-setup-v1.0.0.md
- SciKnot-ccfa-skills 蓝本(本库的构建源):https://github.com/NianDouBao777/SciKnot-ccfa-skills
@if:ccfa - CCFA-Skills(联动的科研技能家族):https://github.com/mikubaka88/CCFA-Skills@endif:ccfa

## 阶段划分(按序推进)
| 阶段 | 内容 | 状态 |
| :--- | :--- | :--- |
| 1 | 元层约束文件:AGENTS.md + Schema/ 全套 | ✅ 蓝本生成 |
| 2 | _templates/ 全套模板(含 12 步 paper-note) | ✅ 蓝本生成 |
| 3 | .agents/skills/ @if:ccfa 17 个本地技能 + 18 个 ccf-* 科研技能@endif:ccfa@if:!ccfa 17 个技能(核心+科研+场景)@endif:!ccfa | ✅ 蓝本生成 |
| 4 | scripts/ 确定性工具(wiki_tool.py 9 子命令 + 辅助脚本 + Git 钩子) | ✅ 蓝本生成 |
| 5 | 核心目录结构落地(Raw/Wiki + 引导文件)+ .obsidian 配置 + tutorial + git 门禁 | ✅ 蓝本生成 |
| 6 | 首次摄入验收(第一篇真实论文,完成文献闭环) | ⬜ 待完成 |
| 7 | 科研扩展启用(会议纪要/周报/实验/Venues 种子补充) | ⬜ 待完成 |
| 8 | 进阶模块(按需:qmd、Dataview 仪表盘、Marp、Web Clipper/defuddle、MCP) | 未开始 |
| 9 | 治理机制(遗忘三层阶梯 + 覆盖度门槛 + 场景技能 + 安全协议 + 拓扑规则 + 拐点表 + 插件清单 + 定时任务) | ✅ 蓝本生成 |
| 10 | 规则作用域声明 + lint 遗留问题滚动机制 | ✅ 蓝本生成 |
@if:ccfa
| 11 | CCFA-Skills 联动(18 个 ccf-* 技能 + skill-config 配置层 + 论文分级流水线 + 强制实调条款) | ✅ 蓝本生成 |
@endif:ccfa

## 已敲定决策速查
详见 Schema/decisions.md。要点:
- 目录风格:B 风格(Raw/Wiki/Schema 大写);
- 语言:@LANGUAGE_RULE@;
- 智能体:@AGENT@,入口文件 @ENTRY_FILE@;
- 研究领域:@FIELD_ZH@(@FIELD_EN@);
- 重要性:A/B/C 三级;文献两级制(活跃/非活跃);
- 大文件原则:>@SIZE_MB@MB 不入库;论文永不存全文,只存源卡 + 摘要页;
- 降级标准:last_used 超 @INACTIVE_M@ 个月 → 周 lint 报告提示,人工确认后归档;
- 遗忘机制:三层阶梯(软=legacy / 中=两级制归档 / 硬=superseded),永不删除、可逆可审计;
- 覆盖度门槛(@COVER_SRC@-source 测试):源卡 ≥@COVER_SRC@ 且目标主题簇 ≥@COVER_CLUSTER@ 篇后,库结论才作决策依据;
@if:ccfa - CCFA 联动:CCFA-Skills @CCFA_VERSION@(18 个 ccf-* 技能,版本锁定);论文走分级流水线;ccf 场景强制实调(铁律 12,见 Schema/ccfa-integration.md)@endif:ccfa

## 使用说明
- **规则加载(三选一,让 AGENTS.md 在每个会话自动生效)**:① 智能体原生支持自动读取项目根 AGENTS.md(如 Claude Code / Codex CLI / Cursor),无需任何设置;② 把「@SESSION_PROMPT@」写入该工作区的预设/说明/会话模板,每个新会话自动携带;③ 通用兜底:每次会话开始对智能体说「@SESSION_PROMPT@」;
- 规则作用域:AGENTS.md 及全部规则仅在本文件夹内生效;在本文件夹建立智能体工作区后,该工作区内的对话即默认按本库规则进行(文件夹外的会话不受本库规则约束);
@if:scheduled - 定时任务:@AGENT@ 已配置 @LINT_SCHEDULE@ lint 提醒与 @FRESH_SCHEDULE@ 时效复核(生成时创建;若你的宿主不支持,请用日历代替);@endif:scheduled
@if:obsidian - Obsidian:插件安装与配置要点见 `Schema/obsidian-plugins.md`;社区插件清单见 .obsidian/community-plugins.json;@endif:obsidian
@if:zotero - Zotero 管线:`python scripts/zotero_sync.py list|locate|bib|cards --root .` 直读 zotero.sqlite;@endif:zotero
@if:ccfa - CCFA 联动:科研动作(写作/评审/rebuttal/绘图/投稿/idea/检索/实验)自动路由到 ccf-* 技能(强制实调,铁律 12);技能产物一律落 Working/ 并经“产物入库清单”勾选入库;@endif:ccfa
- 维护命令:`python scripts/wiki_tool.py --root . <子命令>`;
- @AUDIT_POLICY@。

## 主人信息
- 姓名:@USER_NAME@
- 机构:@USER_INST@
- 身份:@USER_ROLE@
@if:user-advisor
- 导师:@USER_ADVISOR@
@endif:user-advisor