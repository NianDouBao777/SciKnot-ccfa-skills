#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wiki_tool.py —— @VAULT_NAME@ · 确定性工具(LLM Wiki)
只依赖 Python 3 标准库(>=3.8)。契约见 Schema/command-reference.md。

用法:
  python3 scripts/wiki_tool.py [--root DIR] <子命令> [参数]

子命令:
  doctor          只读体检:目录 / Python 版本 / 清单存在性 / 计数
  build           生成 Wiki/catalog.jsonl、Wiki/index.md 与各文件夹 index.md(legacy 归入 Legacy 节)
  lint            校验 Wiki 页面:frontmatter/tags/importance/sources/两级制/断链/存储/status/覆盖度/拓扑@if:ccfa /集成健康(Working 泄漏/术语漂移/相关性复核)@endif:ccfa
  source-scan     列出 Raw 来源;[--update] 更新 manifest;[--accept-covered] 标记已覆盖
  source-lint     校验源卡与覆盖状态(processed 但无覆盖 -> 失败)
  source-delta    列出未登记进 manifest 的来源
  source-coverage 显示来源覆盖情况
  search-catalog  经 catalog 检索(--query 必填;--freshness 过滤;--limit 条数)
  log             向 Wiki/Logs/log.md 追加规范条目
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

TAGS_WHITELIST = {
    "source", "paper", "topic", "concept", "entity", "project",
    "comparison", "synthesis", "dataset", "venue", "experiment",
    "meeting", "weekly", "log", "hot-cache", "idea",
}
FRESHNESS_LEVELS = {"frontier", "current", "aging", "classic"}
WIKI_FOLDERS = [
    "Topics", "Concepts", "Entities", "Papers", "Projects", "Experiments",
    "Datasets", "Comparisons", "Syntheses", "Venues", "Ideas", "Questions", "Logs",
]
NAV_NAMES = {"index.md", "catalog.jsonl", "log.md", "hot.md", "overview.md", "inactive-index.md", "lint-issues.md"}
NO_FULLTEXT_FOLDERS = {"Papers", "Surveys", "Books"}
SIZE_LIMIT_BYTES = @SIZE_BYTES@  # @SIZE_MB@MB,见 AGENTS.md 铁律 3
DATE_RE = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
WIKILINK_RE = re.compile(r"!?\[\[([^\]]+)\]\]")


def as_list(x):
    if x is None:
        return []
    if isinstance(x, str):
        return [x]
    return list(x)


def strip_inline_comment(s):
    """去掉行尾注释(# 前有空白且不在引号内)。"""
    quote = None
    i = 0
    while i < len(s):
        c = s[i]
        if c in "\"'":
            if quote == c:
                quote = None
            elif quote is None:
                quote = c
        elif c == "#" and quote is None and (i == 0 or s[i - 1].isspace()):
            return s[:i].rstrip()
        i += 1
    return s


def split_top(inner):
    """按逗号切分列表内容(不切开引号内逗号)。"""
    out, buf, quote, depth = [], [], None, 0
    for c in inner:
        if c in "\"'":
            if quote == c:
                quote = None
            elif quote is None:
                quote = c
            buf.append(c)
        elif c == "[":
            depth += 1
            buf.append(c)
        elif c == "]":
            depth -= 1
            buf.append(c)
        elif c == "," and quote is None and depth == 0:
            out.append("".join(buf))
            buf = []
        else:
            buf.append(c)
    if buf:
        out.append("".join(buf))
    return out


def parse_scalar(v):
    if v == "":
        return ""
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(it.strip()) for it in split_top(inner)]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    low = v.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    return v


def parse_frontmatter(text):
    """返回 (meta, body);无 frontmatter 时 meta 为 None。"""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text
    meta = {}
    for ln in lines[1:end]:
        if ":" not in ln:
            continue
        key, val = ln.split(":", 1)
        key = key.strip()
        if key == "" or key.startswith("#"):
            continue
        meta[key] = parse_scalar(strip_inline_comment(val.strip()))
    return meta, "\n".join(lines[end + 1:])


def age_years(dp, today):
    m = DATE_RE.match(dp)
    if not m:
        return None
    y = int(dp[:4])
    mo = int(dp[5:7]) if len(dp) >= 7 else 1
    d = int(dp[8:10]) if len(dp) >= 10 else 15
    try:
        pub = date(y, mo, d)
    except ValueError:
        pub = date(y, mo, 1)
    return max(0.0, (today - pub).days / 365.25)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Vault:
    def __init__(self, root):
        self.root = Path(root)
        self.raw = self.root / "Raw"
        self.wiki = self.root / "Wiki"
        self.schema = self.root / "Schema"
        self.catalog_path = self.wiki / "catalog.jsonl"
        self.manifest_path = self.schema / "source-manifest.jsonl"

    def wiki_pages(self):
        pages = []
        for folder in WIKI_FOLDERS:
            d = self.wiki / folder
            if not d.is_dir():
                continue
            for p in sorted(d.rglob("*.md")):
                if p.name in NAV_NAMES:
                    continue
                try:
                    text = read_text(p)
                except Exception as e:
                    pages.append({"path": p, "rel": p.relative_to(self.root).as_posix(), "error": "无法读取: %s" % e})
                    continue
                meta, body = parse_frontmatter(text)
                if meta is None:
                    meta = {}
                tags = as_list(meta.get("tags"))
                pages.append({
                    "path": p,
                    "rel": p.relative_to(self.root).as_posix(),
                    "stem": p.stem,
                    "meta": meta,
                    "tags": [str(t) for t in tags],
                    "title": str(meta.get("title") or meta.get("Title") or p.stem),
                    "body": body,
                })
        return pages

    def sources(self):
        out = []
        src = self.raw / "Sources"
        if not src.is_dir():
            return out
        for p in sorted(src.rglob("*.md")):
            try:
                text = read_text(p)
            except Exception as e:
                out.append({"path": p, "rel": p.relative_to(self.root).as_posix(), "error": "无法读取: %s" % e, "meta": {}, "body": "", "title": p.stem})
                continue
            meta, body = parse_frontmatter(text)
            if meta is None:
                meta = {}
            out.append({
                "path": p,
                "rel": p.relative_to(self.root).as_posix(),
                "meta": meta,
                "body": body,
                "title": str(meta.get("Title") or p.stem),
            })
        return out

    def load_jsonl(self, path):
        if not path.exists():
            return []
        out = []
        for ln in read_text(path).split("\n"):
            ln = ln.strip()
            if ln:
                try:
                    out.append(json.loads(ln))
                except Exception:
                    pass
        return out

    def coverage_map(self):
        cm = {}
        for p in self.wiki_pages():
            for s in as_list(p["meta"].get("sources")):
                cm.setdefault(str(s), []).append(p["rel"])
        return cm

    def all_stems_and_aliases(self):
        stems, aliases = set(), {}
        for p in self.root.rglob("*.md"):
            if any(part in (".obsidian", "_templates", ".agents", ".git", "Working", "examples", "skill-config") for part in p.parts):
                continue
            stems.add(p.stem)
        for page in self.wiki_pages():
            for a in as_list(page["meta"].get("aliases")):
                aliases[str(a)] = page["stem"]
        return stems, aliases


def cmd_doctor(v):
    ok = True
    issues = []
    for d, name in [(v.raw, "Raw"), (v.wiki, "Wiki"), (v.schema, "Schema"),
                    (v.root / "_templates", "_templates")]:
        if not d.is_dir():
            issues.append("[缺失] 目录 %s 不存在(%s)" % (name, d))
            ok = False
    if sys.version_info < (3, 8):
        issues.append("[错误] Python 需 >=3.8,当前 %s" % sys.version.split()[0])
        ok = False
    pages = v.wiki_pages()
    srcs = v.sources()
    catalog = v.load_jsonl(v.catalog_path)
    manifest = v.load_jsonl(v.manifest_path)
    print("== doctor ==")
    print("Python: %s" % sys.version.split()[0])
    print("目录: Raw=%s Wiki=%s Schema=%s _templates=%s" % (
        v.raw.is_dir(), v.wiki.is_dir(), v.schema.is_dir(), (v.root / "_templates").is_dir()))
    print("Wiki 页面数: %d | Raw 来源数: %d" % (len(pages), len(srcs)))
    print("catalog 条目: %d | manifest 条目: %d" % (len(catalog), len(manifest)))
    for i in issues:
        print(i)
    return 0 if ok else 1


def cmd_build(v):
    pages = [p for p in v.wiki_pages() if "error" not in p and p["tags"]]
    catalog = []
    for p in pages:
        catalog.append({
            "path": p["rel"],
            "title": p["title"],
            "tag": p["tags"][0],
            "topics": [str(t) for t in as_list(p["meta"].get("topics"))],
            "sources": [str(s) for s in as_list(p["meta"].get("sources"))],
            "importance": str(p["meta"].get("importance", "")),
            "status": str(p["meta"].get("status", "active")),
            "updated": str(p["meta"].get("updated", "")),
        })
    catalog.sort(key=lambda x: x["path"])
    v.wiki.mkdir(parents=True, exist_ok=True)
    write_text(v.catalog_path, "\n".join(json.dumps(c, ensure_ascii=False) for c in catalog) + "\n")
    # 主目录 index.md:按主题簇组织
    clusters = {}
    legacy_pages = []
    for p in pages:
        if str(p["meta"].get("status", "active")) == "legacy":
            legacy_pages.append(p)
            continue
        topics = [str(t) for t in as_list(p["meta"].get("topics"))]
        if p["tags"] and p["tags"][0] == "topic":
            key = p["stem"]  # 主题页自成一簇,成员页归入其 topics[0]
        else:
            key = topics[0] if topics else "(未归类)"
        clusters.setdefault(key, []).append(p)
    lines = [
        "# Wiki Index —— 本文件由 wiki_tool.py build 自动生成,请勿手改",
        "",
        "> 人工描述请写入 overview.md 或各页面正文。",
        "",
    ]
    for key in sorted(clusters, key=lambda k: (k == "(未归类)", k)):
        lines.append("## 簇:%s" % key)
        lines.append("")
        for p in sorted(clusters[key], key=lambda x: x["rel"]):
            folder = p["rel"].split("/")[1] if len(p["rel"].split("/")) > 1 else ""
            imp = str(p["meta"].get("importance", "?"))
            lines.append("- [[%s]] · (%s, importance:%s)" % (p["stem"], folder, imp))
        lines.append("")
    if legacy_pages:
        lines.append("## Legacy(软遗忘,淡出主线但仍可检索)")
        lines.append("")
        for p in sorted(legacy_pages, key=lambda x: x["rel"]):
            lines.append("- [[%s]] · (status:legacy)" % p["stem"])
        lines.append("")
    lines.append("## 导航文件")
    lines.append("")
    lines.append("- [[overview]] — 领域全景导航枢纽")
    lines.append("- [[hot]] — 会话热缓存")
    lines.append("- [[log]] — 操作时间线")
    if (v.wiki / "Papers" / "inactive-index.md").exists():
        lines.append("- [[inactive-index]] — 非活跃文献索引")
    write_text(v.wiki / "index.md", "\n".join(lines) + "\n")
    # 各文件夹 index.md
    made = 0
    for folder in WIKI_FOLDERS:
        d = v.wiki / folder
        if not d.is_dir():
            continue
        sub = [p for p in pages if p["path"].parent == d]
        flines = ["# %s 索引(自动生成)" % folder, ""]
        for p in sorted(sub, key=lambda x: x["stem"]):
            flines.append("- [[%s]] · importance:%s" % (p["stem"], str(p["meta"].get("importance", "?"))))
        write_text(d / "index.md", "\n".join(flines) + "\n")
        made += 1
    print("build 完成:catalog %d 条;Wiki/index.md 与 %d 个文件夹索引已生成" % (len(catalog), made))
    return 0


def cmd_lint(v):
    pages = v.wiki_pages()
    errors, warns = [], []
    stems, aliases = v.all_stems_and_aliases()
    inactive_keys = set()
    ii = v.wiki / "Papers" / "inactive-index.md"
    if ii.exists():
        for ln in read_text(ii).split("\n"):
            ln = ln.strip()
            if ln.startswith("|"):
                cells = [c.strip() for c in ln.strip("|").split("|")]
                first = cells[0] if cells else ""
                if first and first not in ("Bibkey", ":---", "---"):
                    inactive_keys.add(first)
    for p in pages:
        rel = p["rel"]
        if "error" in p:
            errors.append("[%s] %s" % (rel, p["error"]))
            continue
        m, tags = p["meta"], p["tags"]
        if not tags:
            errors.append("[%s] 缺少 tags 或 tags 为空" % rel)
            continue
        for t in tags:
            if t not in TAGS_WHITELIST:
                errors.append("[%s] 非法 tag: %s" % (rel, t))
        if m.get("importance") not in ("A", "B", "C"):
            errors.append("[%s] importance 缺失或非法(应为 A|B|C)" % rel)
        if "paper" in tags:
            act = m.get("activity")
            if act not in ("active", "inactive"):
                errors.append("[%s] activity 非法(%s)" % (rel, act))
            rd = m.get("reading_depth")
            if act == "active" and rd not in ("skim", "deep", "critical"):
                warns.append("[%s] reading_depth 建议填 skim|deep|critical" % rel)
            lu = m.get("last_used")
            if act == "active" and lu and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(lu)):
                warns.append("[%s] last_used 格式应为 YYYY-MM-DD" % rel)
            bib = str(m.get("bibkey", ""))
            if not bib:
                warns.append("[%s] 缺 bibkey 字段(应与源卡文件名一致)" % rel)
            if rel.startswith("Wiki/Papers/archive/"):
                if act != "inactive":
                    errors.append("[%s] archive/ 页面 activity 应为 inactive" % rel)
                if bib and bib not in inactive_keys:
                    warns.append("[%s] archive 页面不在 inactive-index 中" % rel)
            else:
                if act != "active":
                    errors.append("[%s] 活跃区页面 activity 应为 active" % rel)
                if bib and bib in inactive_keys:
                    errors.append("[%s] 同时存在于 Papers/ 与 inactive-index(只应保留一处)" % rel)
        if tags and tags[0] in ("concept", "entity", "paper"):
            if not as_list(m.get("topics")):
                warns.append("[%s] topics 为空,建议补充主题簇" % rel)
        for s in as_list(m.get("sources")):
            if not (v.root / str(s)).exists():
                errors.append("[%s] sources 指向不存在: %s" % (rel, s))
# @if:ccfa
            if str(s).startswith("Working/"):
                errors.append("[%s] Working 泄漏:sources 指向产物目录 %s(产物与知识隔离)" % (rel, s))
# @endif:ccfa
        for link in WIKILINK_RE.findall(p["body"]):
            target = link.split("|")[0].split("#")[0].split("^")[0].strip()
            if not target:
                continue
# @if:ccfa
            if target.startswith("Working/"):
                errors.append("[%s] Working 泄漏:wikilink 指向产物目录 [[%s]](产物与知识隔离)" % (rel, target))
# @endif:ccfa
            if target not in stems and target not in aliases:
                warns.append("[%s] 断链: [[%s]]" % (rel, target))
    for k in inactive_keys:
        if not any(s["path"].stem == k for s in v.sources()):
            warns.append("[inactive-index] 行 %s 无对应源卡" % k)
    # 概念页:四维类型必填且合法
    for p in pages:
        if "error" in p or "concept" not in p["tags"]:
            continue
        ct = str(p["meta"].get("concept_type", ""))
        if ct not in ("problem", "method", "algorithm", "limitation", "paradigm", "theory"):
            warns.append("[%s] concept_type 缺失或非法(应为 problem|method|algorithm|limitation|paradigm|theory)" % p["rel"])
    # idea 页:想法阶段状态机必填且合法(阶段 11)
    for p in pages:
        if "error" in p or "idea" not in p["tags"]:
            continue
        st = str(p["meta"].get("idea_stage", ""))
        if st not in ("seed", "exploring", "validated", "committed", "parked", "abandoned"):
            warns.append("[%s] idea_stage 缺失或非法(应为 seed|exploring|validated|committed|parked|abandoned)" % p["rel"])
        for field in ("novelty_claim", "kill_criteria", "next_action"):
            if not str(p["meta"].get(field, "")).strip():
                warns.append("[%s] idea 页缺 %s" % (p["rel"], field))
    # venue 页:级别与截稿节奏必须已填(查不到的由每周 lint 通知用户)
    for p in pages:
        if "error" in p or "venue" not in p["tags"]:
            continue
        m = p["meta"]
        for field, label in (("tier", "级别"), ("cadence", "大致截稿节奏")):
            if not str(m.get(field, "")).strip():
                warns.append("[%s] venue 页缺 %s(用 venue-check 补;查不到 cadence 也保持留空并在周报通知)" % (p["rel"], label))
    # 遗忘状态(status,阶段 9)
    for p in pages:
        if "error" in p:
            continue
        st = str(p["meta"].get("status", "active"))
        if st not in ("active", "legacy", "superseded"):
            warns.append("[%s] status 非法(%s,应为 active|legacy|superseded)" % (p["rel"], st))
        if st == "superseded" and "> [!superseded]" not in p["body"]:
            warns.append("[%s] status=superseded 但缺 > [!superseded] callout(注明被谁推翻+日期)" % p["rel"])
    # 覆盖度(@COVER_SRC@-source 测试)
    src_count = len(v.sources())
    if src_count < @COVER_SRC@:
        warns.append("[覆盖度] 源卡总数 %d < @COVER_SRC@:未过 @COVER_SRC@-source 测试,库结论不应作为决策依据(见 decisions.md S9-2)" % src_count)
    # 入链统计与拓扑健康(树优于簇,阶段 9)
    nav_stems = {n.rsplit(".", 1)[0] for n in NAV_NAMES}
    inlinks = {}
    for p in pages:
        if "error" in p:
            continue
        for link in WIKILINK_RE.findall(p["body"]):
            target = link.split("|")[0].split("#")[0].split("^")[0].strip()
            if not target:
                continue
            resolved = aliases.get(target, target)
            inlinks[resolved] = inlinks.get(resolved, 0) + 1
    non_nav = [c for s, c in inlinks.items() if s not in nav_stems]
    if len(non_nav) >= 2:
        non_nav.sort(reverse=True)
        if non_nav[0] > @GRAV_RATIO@ * non_nav[1]:
            top = [s for s, c in inlinks.items() if c == non_nav[0] and s not in nav_stems]
            warns.append("[拓扑] 重力井预警:%s 入链 %d,超次大页面 @GRAV_RATIO@ 倍 → 建议重分配链接" % ("、".join(top[:3]), non_nav[0]))
    for p in pages:
        if "error" in p:
            continue
        if p["tags"] and p["tags"][0] == "topic":
            body = p["body"]
            if "## 本簇成员" in body:
                sect = body.split("## 本簇成员", 1)[1].split("## ", 1)[0]
                rows = []
                for ln in sect.split("\n"):
                    s = ln.strip()
                    if not s.startswith("|"):
                        continue
                    cells = [c.strip() for c in s.strip("|").split("|")]
                    if len(cells) > 1 and "---" in cells[1]:
                        continue
                    rows.append(s)
                n_members = max(0, len(rows) - 1)  # 减表头行
                if n_members > @HUB_MAX@:
                    warns.append("[%s] 本簇成员约 %d 行 > @HUB_MAX@ → 建议拆簇" % (p["rel"], n_members))
        if p["tags"] and p["tags"][0] == "synthesis":
            if inlinks.get(p["stem"], 0) <= 1:
                warns.append("[%s] 入链 %d ≤ 1 → 提示被取材概念页补 see also 回链" % (p["rel"], inlinks.get(p["stem"], 0)))
    for base in (v.raw, v.wiki):
        if not base.is_dir():
            continue
        for f in base.rglob("*"):
            if f.is_file() and f.stat().st_size > SIZE_LIMIT_BYTES:
                errors.append("[存储违规] >@SIZE_MB@MB: %s (%.1f MB)" % (
                    f.relative_to(v.root), f.stat().st_size / 1048576))
# @if:ccfa
    # 集成健康检查:术语漂移 + 相关性复核提醒
    tm_path = v.schema / "term-mapping-ccfa.md"
    known_terms = set()
    if tm_path.exists():
        for ln in read_text(tm_path).split("\n"):
            s = ln.strip()
            if s.startswith("|") and "---" not in s:
                cells = [c.strip() for c in s.strip("|").split("|")]
                if cells and cells[0] and cells[0] not in ("ccf 术语", ":---", "---"):
                    for piece in cells[0].split("/"):
                        piece = piece.strip()
                        if piece:
                            known_terms.add(piece.lower())
    drift_tokens = ["rebuttal", "response letter", "prior art", "exemplar", "manuscript", "preflight", "screening", "scientific review"]
    for p in pages:
        if "error" in p:
            continue
        body_low = p["body"].lower()
        hits = [t for t in drift_tokens if t in body_low and t not in known_terms]
        hits += [mm for mm in re.findall(r"\bccf-[a-z0-9-]+\b", body_low) if mm not in known_terms]
        if hits:
            warns.append("[%s] 术语漂移:映射表未收录的外来术语 %s → 提示补 Schema/term-mapping-ccfa.md" % (p["rel"], "、".join(sorted(set(hits))[:4])))
    today_c = date.today()
    for p in pages:
        if "error" in p or "paper" not in p["tags"]:
            continue
        m = p["meta"]
        if str(m.get("reading_depth", "")) == "skim" and str(m.get("importance", "")) == "C":
            lu = str(m.get("last_used", ""))
            if lu:
                try:
                    delta = (today_c - date.fromisoformat(lu)).days
                    if delta > 30:
                        warns.append("[%s] 相关性复核提醒:skim+C 且 last_used 距今 %d 天 → 列入周报跟踪中复核(见 importance-grading.md 八)" % (p["rel"], delta))
                except ValueError:
                    pass
# @endif:ccfa
    print("== lint ==")
    print("WARNINGS (%d)" % len(warns))
    for wm in warns:
        print(" -", wm)
    print("ERRORS (%d)" % len(errors))
    for e in errors:
        print(" -", e)
    return 1 if errors else 0


def cmd_source_scan(v, update=False, accept=False):
    srcs = v.sources()
    cm = v.coverage_map()
    entries = []
    for s in srcs:
        entries.append({
            "path": s["rel"],
            "title": s["title"],
            "processed": bool(s["meta"].get("Processed")),
            "covered_by": cm.get(s["rel"], []),
            "updated": str(s["meta"].get("Created", "")),
        })
    if accept:
        for e in entries:
            if e["covered_by"]:
                e["processed"] = True
    if update:
        v.schema.mkdir(parents=True, exist_ok=True)
        write_text(v.manifest_path, "\n".join(json.dumps(e, ensure_ascii=False) for e in entries) + "\n")
        print("manifest 已更新:%d 条(其中已覆盖 %d 条)" % (len(entries), sum(1 for e in entries if e["covered_by"])))
    else:
        for e in entries:
            print("%s | processed=%s | covered=%d" % (e["path"], e["processed"], len(e["covered_by"])))
    return 0


def cmd_source_lint(v):
    srcs = v.sources()
    manifest = {e["path"] for e in v.load_jsonl(v.manifest_path)}
    cm = v.coverage_map()
    errors, warns = [], []
    today = date.today()
    for s in srcs:
        rel, m, body = s["rel"], s["meta"], s["body"].strip()
        if "error" in s:
            errors.append("[%s] %s" % (rel, s["error"]))
            continue
        for field in ("Title", "ContentType", "date_published", "freshness", "Processed"):
            if m.get(field) in (None, ""):
                errors.append("[%s] 缺字段: %s" % (rel, field))
        if "source" not in as_list(m.get("tags")):
            errors.append("[%s] tags 缺少 source" % rel)
        dp = str(m.get("date_published", ""))
        if dp and not DATE_RE.match(dp):
            errors.append("[%s] date_published 格式错误: %s(应 YYYY-MM-DD 或 YYYY-MM)" % (rel, dp))
        fp = str(m.get("freshness", ""))
        if fp and fp not in FRESHNESS_LEVELS:
            errors.append("[%s] freshness 非法: %s" % (rel, fp))
        elif fp and dp and DATE_RE.match(dp):
            age = age_years(dp, today)
            if age is not None:
                if fp == "frontier" and age > 2:
                    warns.append("[%s] frontier 但已 %.1f 年 -> 建议复核" % (rel, age))
                if fp == "current" and age > 5:
                    warns.append("[%s] current 但已 %.1f 年 -> 建议复核" % (rel, age))
                if fp == "aging" and age > 6:
                    warns.append("[%s] aging 但已 %.1f 年 -> 建议复核" % (rel, age))
                if fp == "classic" and age <= 3:
                    warns.append("[%s] classic 但仅 %.1f 年 -> 建议复核" % (rel, age))
        folder = s["path"].parent.name
        if folder in NO_FULLTEXT_FOLDERS:
            real = [ln for ln in body.split("\n") if ln.strip() and not ln.strip().startswith("<!--")]
            if real:
                errors.append("[%s] 违反铁律2:文献源卡正文应为空(只允许注释),当前 %d 行正文" % (rel, len(real)))
        cov = cm.get(rel, [])
        if bool(m.get("Processed")) and not cov:
            errors.append("[%s] Processed=true 但无任何 Wiki 覆盖" % rel)
        if manifest and rel not in manifest:
            warns.append("[%s] 未登记进 manifest(运行 source-scan --update)" % rel)
    print("== source-lint ==")
    print("WARNINGS (%d)" % len(warns))
    for wm in warns:
        print(" -", wm)
    print("ERRORS (%d)" % len(errors))
    for e in errors:
        print(" -", e)
    return 1 if errors else 0


def cmd_source_delta(v):
    manifest = {e["path"] for e in v.load_jsonl(v.manifest_path)}
    missing = [s["rel"] for s in v.sources() if s["rel"] not in manifest]
    print("未登记来源(%d):" % len(missing))
    for x in missing:
        print(" -", x)
    return 0


def cmd_source_coverage(v):
    cm = v.coverage_map()
    for s in v.sources():
        cov = cm.get(s["rel"], [])
        print("%s | %s" % (s["rel"], "已覆盖: " + ";".join(cov) if cov else "未覆盖"))
    return 0


def cmd_search_catalog(v, query, freshness=None, limit=10):
    catalog = v.load_jsonl(v.catalog_path)
    if not catalog:
        print("catalog 为空或不存在:请先运行 build")
        return 1
    src_fresh = {}
    if freshness:
        for s in v.sources():
            src_fresh[s["rel"]] = str(s["meta"].get("freshness", ""))
    q = query.lower()
    toks = [t for t in re.split(r"\s+", q) if t]
    scored = []
    for e in catalog:
        title = str(e.get("title", "")).lower()
        hay = title + " " + " ".join(str(x).lower() for x in e.get("topics", [])) \
            + " " + " ".join(str(x).lower() for x in e.get("sources", []))
        score = 0
        if title == q:
            score += 10
        elif q in title:
            score += 5
        for t in toks:
            if t in title:
                score += 2
            elif t in hay:
                score += 1
        if score <= 0:
            continue
        if freshness:
            fr = sorted({src_fresh.get(s, "") for s in e.get("sources", []) if src_fresh.get(s)})
            if not (set(fr) & freshness):
                continue
        scored.append((score, e, fr if freshness else [], "catalog"))
    # 全文回退:关键词命中不足时,扫描页面正文(服务中文内容检索)
    if len(scored) < limit:
        pages = {p["rel"]: p for p in v.wiki_pages()}
        seen = {x[1].get("path") for x in scored}
        for e in catalog:
            rel = e.get("path")
            if rel in seen:
                continue
            p = pages.get(rel)
            if p is None:
                continue
            body = p["body"].lower()
            if q not in body:
                continue
            fr = []
            if freshness:
                fr = sorted({src_fresh.get(s, "") for s in e.get("sources", []) if src_fresh.get(s)})
                if not (set(fr) & freshness):
                    continue
            hits = sum(1 for t in toks if t in body)
            if hits <= 0:
                continue
            scored.append((hits, e, fr, "fulltext"))
    scored.sort(key=lambda x: (-x[0], x[1]["path"]))
    print("匹配 %d 条(共 %d 条 catalog):" % (len(scored), len(catalog)))
    for score, e, fr, mode in scored[:limit]:
        line = "%s | tag=%s | importance=%s" % (e["path"], e.get("tag", "?"), e.get("importance", "?"))
        if fr:
            line += " | 来源时效=%s" % ",".join(fr)
        if mode == "fulltext":
            line += " | [全文命中]"
        print(line)
    return 0


def cmd_log(v, title, details):
    entry = ["## [%s] %s" % (date.today().isoformat(), title)]
    entry.extend(details)
    entry.append("")
    p = v.wiki / "Logs" / "log.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write("\n".join(entry))
    print("已追加到 %s" % p.relative_to(v.root))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="LLM Wiki 确定性工具(契约见 Schema/command-reference.md)")
    ap.add_argument("--root", default=".", help="vault 根目录(默认当前目录)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="只读体检")
    sub.add_parser("build", help="生成 catalog 与索引")
    sub.add_parser("lint", help="校验 Wiki 页面")
    p = sub.add_parser("source-scan", help="扫描 Raw 来源")
    p.add_argument("--update", action="store_true", help="更新 source-manifest.jsonl")
    p.add_argument("--accept-covered", action="store_true", help="将已覆盖来源标记为 processed")
    sub.add_parser("source-lint", help="校验源卡与覆盖状态")
    sub.add_parser("source-delta", help="列出未登记来源")
    sub.add_parser("source-coverage", help="显示来源覆盖情况")
    p = sub.add_parser("search-catalog", help="检索 catalog")
    p.add_argument("--query", required=True)
    p.add_argument("--freshness", default="", help="逗号分隔,如 frontier,current")
    p.add_argument("--limit", type=int, default=10)
    p = sub.add_parser("log", help="追加日志")
    p.add_argument("--title", required=True)
    p.add_argument("--details", nargs="*", default=[])
    args = ap.parse_args(argv)
    v = Vault(args.root)
    if args.cmd == "doctor":
        return cmd_doctor(v)
    if args.cmd == "build":
        return cmd_build(v)
    if args.cmd == "lint":
        return cmd_lint(v)
    if args.cmd == "source-scan":
        return cmd_source_scan(v, args.update, args.accept_covered)
    if args.cmd == "source-lint":
        return cmd_source_lint(v)
    if args.cmd == "source-delta":
        return cmd_source_delta(v)
    if args.cmd == "source-coverage":
        return cmd_source_coverage(v)
    if args.cmd == "search-catalog":
        fr = {x.strip() for x in args.freshness.split(",") if x.strip()} or None
        return cmd_search_catalog(v, args.query, fr, args.limit)
    if args.cmd == "log":
        return cmd_log(v, args.title, args.details)
    return 1


if __name__ == "__main__":
    sys.exit(main())
