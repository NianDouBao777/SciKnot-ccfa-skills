---
Title: ""
Authors: []
Year:                     # 发表年份(BibTeX 兼容)
date_published: ""       # 精确日期 YYYY-MM-DD,至少到月(如 2024-06);影响时效性计算
Venue: ""
ContentType: paper        # paper|survey|book|talk|course|repo|post|meeting
PaperType: ""            # 仅 paper/survey:theory|system|empirical|benchmark|survey|application
Arxiv: ""
DOI: ""
Bibkey: ""               # 小写;与你的文献管理器 citation key 一致,或按"第一作者姓氏+年份+关键词"生成
Abstract: ""             # 作者原文摘要(可省略;必须是原文,非 AI 生成)
FileLocation: ""         # 只记地址:本地路径 / zotero:// 链接 / 云盘 URL,绝不存放文件本体
freshness: current        # 时效性:frontier|current|aging|classic(判级见 Schema/frontmatter-schema.md)
Created: <% tp.date.now("YYYY-MM-DD") %>
Processed: false
tags: ["source"]
---
<!-- 源卡正文留空。此卡是"引用锚点":Wiki 页面通过 sources 字段指向本文件。 -->
<!-- 时效性判级:frontier=近@FRONTIER_M@个月,需持续跟进;current=近@CURRENT_Y@年,当前有效;aging=@CURRENT_Y@–@AGING_Y@年,引用前需核查新进展;classic=奠基性,思想常青但方法可能已过时。 -->
<!-- 大文件原则:>@SIZE_MB@MB 一律不入 vault,只在本卡 FileLocation 记录地址。 -->
