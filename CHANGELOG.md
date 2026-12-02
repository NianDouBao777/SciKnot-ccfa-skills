# Changelog

本文件记录 SciKnot-ccfa-skills 蓝本自身的版本变化。版本号遵循 SemVer:

- 主版本:机制/目录/占位符契约的不兼容变更;
- 次版本:新增机制、技能、模板、配置项(向后兼容);
- 修订版:文档修正、脚本缺陷修复。

## [0.1.0] - 2026-12-02

SciKnot 的 **CCFA-Skills 联动版**首发,从"已集成 CCFA-Skills 的真实科研知识库"提炼:

- **CCFA-Skills 联动层(核心特性)**:
  - 18 个 ccf-* 科研技能(上游 mikubaka88/CCFA-Skills v0.13.0 lean,MIT)bundle 分发,含版本锁定(CCFA_VERSION.md)与安装回执(.ccfa-release-receipt.json);
  - 双层架构(知识层 + 操作层)与三接口隔离:ccf 只经 query 读库、observe 提案入库、examples 取范文,永不直写 Raw/Wiki/Schema;
  - 强制实调条款(铁律 12,M1–M17 场景表)+ 前置 preflight 链(humanization→common→rules.md)+ 豁免协议(ccf-exempt 标注 + 告知 + log deviation);
  - 论文分级阅读流水线:三层相关性两段判定 + ccf 分级阅读(tiers 分级 prompt)+ 本地静默编译入库(L0)+ 范文卡提炼必选;
  - 冲突仲裁链 P0–P5、ccfa 更新门禁(永不自动更新、diff 复核、重装、重验);
  - 新增目录:skill-config/(定制配置层)、examples/(范文库,自带 2 张示例卡)、Working/(产物工作台,gitignore);
  - lint 新增 N 节集成健康检查:Working 泄漏、术语漂移、相关性复核提醒、强制实调与豁免审计(wiki_tool.py 同步实现);
- **定制化系统升级**:customize.yaml 新增 `ccfa` 段(enabled/upstream/version/default_tier/preference_profile/examples/auto_update);bootstrap.py 支持 ccfa 层整目录条件生成与回退(ccfa.enabled=false = 纯 SciKnot 形态);新增占位符 @CCFA_VERSION@/@CCFA_COUNT@/@CCFA_UPSTREAM@/@CCFA_TIER@/@CCFA_PREF@/@BLUEPRINT_NAME@/@BLUEPRINT_URL@;
- **规则与技能合并**:AGENTS.md 升级(v1.1,铁律 12 + §13 双层架构);paper-ingest 升级为分级流水线(保留 12 步回退形态);llm-wiki-maintain 新增相关性升级执行与 ccfa 更新门禁;llm-wiki-observe 新增相关性升级提案与 CCFA 会话扩展(产物入库清单);Schema 新增 ccfa-integration.md、term-mapping-ccfa.md;decisions 新增 S12 节(11 项集成决策);
- **文档**:新增 docs/CCFA.md 联动手册;docs/BLUEPRINT.md 升级(双层架构、18+17 技能、设计哲学八条);docs/MAINTENANCE.md 新增 §3.3 ccfa 更新门禁与新契约表;THIRD_PARTY_NOTICES.md 记录上游署名与许可;
- **继承 SciKnot v0.1.1 的全部机制**:三层架构与 11+1 条铁律、17 个本地技能、15 个模板、治理机制(时效/重要性/两级制/遗忘阶梯/覆盖度/拓扑/安全/拐点)、按需记忆、文件关系四态、语义索引层、确定性门禁脚本与隐私审计。

## 与 SciKnot 的关系

- SciKnot = 知识库机制蓝本(知识生命周期);SciKnot-ccfa-skills = SciKnot 机制 + CCFA-Skills 科研动作联动;
- 两仓库独立演进:ccfa 联动层(含 ccf-* bundle)仅在本仓库维护;知识库机制的通用改进可双向回流(见 docs/MAINTENANCE.md §3)。
