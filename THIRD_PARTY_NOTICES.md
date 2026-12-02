# 第三方组件声明(THIRD PARTY NOTICES)

本仓库(template/ 目录)随附以下第三方组件。使用本蓝本生成知识库时,这些组件的许可条款随生成物一并传递,
请使用者知悉并遵守。

## 1. CCFA-Skills

- 组件:CCFA-Skills v0.13.0(lean 轻量包)——18 个 ccf-* 科研动作技能与 ccf-latex-templates 资源
- 上游仓库:https://github.com/mikubaka88/CCFA-Skills
- 许可:**MIT License**,Copyright (c) 2026 Chaoyue Li
- 在本仓库中的位置:`template/.agents/skills/ccf-*/`(含 `CCFA_VERSION.md` 版本锁定记录与
  `.ccfa-release-receipt.json` 安装回执)
- 分发方式:bundle 原样随附(与上游 v0.13.0 lean 发布一致);升级走人工评审门禁
  (docs/MAINTENANCE.md §3.3、docs/CCFA.md §7),不自动更新

MIT License 全文:

```
MIT License

Copyright (c) 2026 Chaoyue Li

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 2. 会议/期刊 LaTeX 模板(template/.agents/skills/ccf-latex-templates/)

随 CCFA-Skills 一并分发的各会议/期刊官方 LaTeX 模板(AAAI、ACL、ACM、CVPR、ICML、NeurIPS、
IEEE、Springer llncs、USENIX 等)。这些模板的版权归各自会议/期刊/发行方所有,按其各自的
授权条款使用(通常供投稿者自由使用);本仓库仅按上游 CCFA-Skills 的分发方式原样随附。

## 3. SciKnot

本蓝本继承 SciKnot(https://github.com/NianDouBao777/SciKnot)的知识库机制与部分文档结构。
SciKnot 与 SciKnot-ccfa-skills 均为 MIT 许可,可自由使用、修改与分发。

## 4. 思想来源

- Karpathy LLM Wiki Stack:https://github.com/ScrapingArt/Karpathy-LLM-Wiki-Stack
- wanderloots LLM Wiki Core Setup:https://github.com/wanderloots-tutorials/vibe-coding/blob/main/wanderloots-llm-wiki-core-setup-v1.0.0.md
