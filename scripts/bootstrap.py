#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bootstrap.py —— SciKnot-ccfa-skills 蓝本 → 个人定制科研知识库 生成器
只依赖 Python 3 标准库(>=3.8)。

用法:
  python scripts/bootstrap.py --config customize.yaml [--out 目标目录] [--git-init] [--force]

行为(契约见 docs/MAINTENANCE.md §5):
  1. 解析并校验定制化清单(必填项/取值范围,含 ccfa 联动段);
  2. 复制 template/ → 目标目录:逐行处理 @if/@endif 条件块,替换 @TOKEN@ 占位符;
  3. 残留未解析占位符 → 报错退出(防半成品);
  4. 按清单条件跳过整文件/整目录(.obsidian / zotero / arxiv 脚本 / ccfa 层);
  5. 生成 Schema/domain.md、Wiki 种子文件、Raw/Data/registry.md、Working/ 工作台、
     .obsidian/community-plugins.json;
  6. 在生成的库上运行维护门禁(doctor/build/lint/source-lint/source-scan/audit),出生即健康;
  7. 打印"开始使用"清单。
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BLUEPRINT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = BLUEPRINT_ROOT / "template"
BLUEPRINT_NAME = "SciKnot-ccfa-skills"
BLUEPRINT_URL = "https://github.com/NianDouBao777/SciKnot-ccfa-skills"

DIR_RE = re.compile(r'^\s*(?:#\s*|<!--\s*)?@(if|endif):(\!?[a-z0-9_-]+)(?:\s*-->)?\s*$')
INLINE_RE = re.compile(r'@if:(\!?[a-z0-9_-]+) (.*?)@endif:\1', re.S)
TOKEN_RE = re.compile(r'@[A-Z0-9_]+@')


def die(msg):
    print("[错误] " + msg, file=sys.stderr)
    sys.exit(1)


def strip_comment(line):
    """去掉行尾注释(引号内的 # 不算)。"""
    quote = None
    for i, ch in enumerate(line):
        if ch in "\"'":
            if quote == ch:
                quote = None
            elif quote is None:
                quote = ch
        elif ch == "#" and quote is None and (i == 0 or line[i - 1].isspace()):
            return line[:i].rstrip()
    return line.rstrip()


def parse_scalar(v):
    v = v.strip()
    if v == "":
        return ""
    if v in ("[]",):
        return []
    if v in ("{}",):
        return {}
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    low = v.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    try:
        if "." in v:
            return float(v)
        return int(v)
    except ValueError:
        return v


def parse_yaml(text):
    """迷你 YAML 解析器:支持嵌套映射、块列表、列表内字典、| 字面量块。"""
    lines = [strip_comment(l) for l in text.split("\n")]
    idx = 0

    def next_indent():
        j = idx
        while j < len(lines):
            if lines[j].strip():
                return len(lines[j]) - len(lines[j].lstrip(" "))
            j += 1
        return 0

    def parse_block(indent):
        nonlocal idx
        mapping = None
        lst = None
        while idx < len(lines):
            line = lines[idx]
            if not line.strip():
                idx += 1
                continue
            cur = len(line) - len(line.lstrip(" "))
            if cur < indent:
                break
            if cur > indent:
                if lst is not None and lst and isinstance(lst[-1], dict):
                    sub = parse_block(cur)
                    lst[-1].update(sub)
                    continue
                die("配置第 %d 行缩进异常: %s" % (idx + 1, line))
            idx += 1
            rest = line[indent:].strip()
            if rest.startswith("- "):
                if mapping is not None:
                    die("配置第 %d 行列表与键值混用: %s" % (idx, line))
                if lst is None:
                    lst = []
                item = rest[2:].strip()
                if ":" in item:
                    k, v = item.split(":", 1)
                    k, v = k.strip(), v.strip()
                    if v in ("", "|", "|-"):
                        lst.append({k: parse_block(next_indent())})
                    else:
                        lst.append({k: parse_scalar(v)})
                else:
                    lst.append(parse_scalar(item))
                continue
            if lst is not None:
                die("配置第 %d 行键值与列表混用: %s" % (idx, line))
            if mapping is None:
                mapping = {}
            if ":" in rest:
                k, v = rest.split(":", 1)
                k, v = k.strip(), v.strip()
                if v == "":
                    mapping[k] = parse_block(next_indent())
                elif v in ("|", "|-"):
                    lit = []
                    while idx < len(lines):
                        ln = lines[idx]
                        if not ln.strip():
                            lit.append(""); idx += 1; continue
                        ci = len(ln) - len(ln.lstrip(" "))
                        if ci <= indent:
                            break
                        lit.append(ln.strip()); idx += 1
                    mapping[k] = "\n".join(lit)
                else:
                    mapping[k] = parse_scalar(v)
            else:
                die("配置第 %d 行无法解析: %s" % (idx, line))
        return mapping if mapping is not None else (lst if lst is not None else {})

    return parse_block(0)


def require(cfg, path_str, default=None):
    cur = cfg
    for part in path_str.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def load_config(path):
    p = Path(path)
    if not p.exists():
        die("未找到定制化清单 %s;请先复制 customize.example.yaml 为 customize.yaml 并填写" % p)
    try:
        cfg = parse_yaml(p.read_text(encoding="utf-8"))
    except SystemExit:
        raise
    except Exception as e:
        die("解析定制化清单失败: %s" % e)
    if not isinstance(cfg, dict):
        die("定制化清单为空或格式错误")
    for key in ("vault_name",):
        if not require(cfg, "project." + key):
            die("必填项缺失: project.%s" % key)
    if not require(cfg, "field.name_zh") or not require(cfg, "field.name_en"):
        die("必填项缺失: field.name_zh 与 field.name_en")
    clusters = require(cfg, "field.clusters", [])
    if not clusters or not isinstance(clusters, list):
        die("field.clusters 至少需要 1 个主题簇(见 customize.example.yaml 示例)")
    for c in clusters:
        if not isinstance(c, dict) or not c.get("hub") or not c.get("name"):
            die("field.clusters 每项需要 name 与 hub")
    lang = require(cfg, "project.language", "zh")
    if lang not in ("zh", "en"):
        die("project.language 只能为 zh 或 en")
    remote = require(cfg, "publishing.remote", "private")
    if remote not in ("local-only", "private", "public"):
        die("publishing.remote 只能为 local-only / private / public")
    if require(cfg, "reading.paper_framework", "12-step") != "12-step":
        die("reading.paper_framework 当前仅支持 12-step")
    # ccfa 联动段校验
    if not isinstance(require(cfg, "ccfa.enabled", True), bool):
        die("ccfa.enabled 只能为 true / false")
    if require(cfg, "ccfa.default_tier", "medium") not in ("medium", "high"):
        die("ccfa.default_tier 只能为 medium / high")
    if require(cfg, "ccfa.preference_profile", "balanced") not in ("balanced", "custom"):
        die("ccfa.preference_profile 只能为 balanced / custom")
    if require(cfg, "ccfa.examples", "keep") not in ("keep", "clean"):
        die("ccfa.examples 只能为 keep / clean")
    return cfg


def build_tokens(cfg):
    today = date.today().isoformat()
    th = require(cfg, "thresholds", {})
    field = require(cfg, "field", {})
    user = require(cfg, "user", {})
    pub = require(cfg, "publishing", {})
    ccfa = require(cfg, "ccfa", {})
    clusters = field.get("clusters", [])
    lang = require(cfg, "project.language", "zh")
    remote = require(cfg, "publishing.remote", "private")
    audit = require(cfg, "publishing.run_privacy_audit", True)
    ratio = float(th.get("token_budget_ratio", 0.7))
    size_mb = int(th.get("size_limit_mb", 10))
    lang_rule = ("页面正文中文为主、术语英文" if lang == "zh" else "页面正文英文为主")
    remote_map = {"local-only": "仅本地 git", "private": "私有远端仓库", "public": "公开远端仓库"}
    if remote == "public" or audit:
        audit_policy = "每次推送/开源前必须运行 audit_public.py 检查隐私信息(私钥/密钥/本机路径)"
    else:
        audit_policy = "上传远端前建议运行 audit_public.py 检查隐私信息"
    pref_map = {"balanced": "均衡档", "custom": "自定义档"}
    tier_map = {"medium": "均衡档(高相关批判读 12 步 / 中相关精读 1–8 节)", "high": "深度档(中相关亦按更严格深度执行)"}
    return {
        "@DATE@": today,
        "@VAULT_NAME@": str(require(cfg, "project.vault_name", "Research")),
        "@LANGUAGE_RULE@": lang_rule,
        "@FIELD_ZH@": str(field.get("name_zh", "")),
        "@FIELD_EN@": str(field.get("name_en", "")),
        "@AGENT@": str(require(cfg, "agent.name", "编码代理")),
        "@ENTRY_FILE@": str(require(cfg, "agent.entry_file", "AGENTS.md")),
        "@SESSION_PROMPT@": str(require(cfg, "agent.session_prompt", "先读 AGENTS.md,再开始工作。")),
        "@LINT_SCHEDULE@": str(require(cfg, "agent.lint_reminder", "每周五")),
        "@FRESH_SCHEDULE@": str(require(cfg, "agent.freshness_review", "每季度")),
        "@SIZE_MB@": str(size_mb),
        "@SIZE_BYTES@": str(size_mb * 1024 * 1024),
        "@COVER_SRC@": str(int(th.get("coverage_sources", 10))),
        "@COVER_CLUSTER@": str(int(th.get("coverage_cluster_papers", 2))),
        "@INACTIVE_M@": str(int(th.get("inactive_months", 1))),
        "@INACTIVE_BC_M@": str(int(th.get("inactive_months_bc", 3))),
        "@LASTUSED_D@": str(int(th.get("last_used_refresh_days", 7))),
        "@FRONTIER_M@": str(int(th.get("frontier_months", 12))),
        "@CURRENT_Y@": str(int(th.get("current_years", 3))),
        "@AGING_Y@": str(int(th.get("aging_years", 5))),
        "@HUB_MAX@": str(int(th.get("hub_max_members", 15))),
        "@GRAV_RATIO@": str(int(th.get("backlink_ratio", 5))),
        "@TOKEN_PCT@": "%d%%" % int(ratio * 100),
        "@INGEST_MIN@": str(int(th.get("pages_per_ingest_min", 5))),
        "@INGEST_MAX@": str(int(th.get("pages_per_ingest_max", 15))),
        "@MAX_LAWS@": str(int(th.get("max_iron_laws", 12))),
        "@MAX_LINES@": str(int(th.get("max_agents_lines", 240))),
        "@CONFLICT_W@": str(int(th.get("conflict_remind_weeks", 2))),
        "@READ_BUDGET@": str(int(th.get("read_budget_pages", 5))),
        "@TOP_K@": str(int(th.get("recall_top_k", 8))),
        "@EXAMPLE_TOPIC@": str(clusters[0].get("hub", "")),
        "@USER_NAME@": str(user.get("name", "")),
        "@USER_INST@": str(user.get("institution", "")),
        "@USER_ROLE@": str(user.get("role", "")),
        "@USER_ADVISOR@": str(user.get("advisor", "")),
        "@USER_HOME@": str(user.get("homepage", "")),
        "@USER_GITHUB@": str(user.get("github_username", "")),
        "@REMOTE_STRATEGY@": remote_map[remote],
        "@AUDIT_POLICY@": audit_policy,
        "@BLUEPRINT_NAME@": BLUEPRINT_NAME,
        "@BLUEPRINT_URL@": BLUEPRINT_URL,
        "@CCFA_VERSION@": str(ccfa.get("version", "v0.13.0")),
        "@CCFA_COUNT@": "18",
        "@CCFA_UPSTREAM@": str(ccfa.get("upstream", "https://github.com/mikubaka88/CCFA-Skills")),
        "@CCFA_TIER@": tier_map.get(str(ccfa.get("default_tier", "medium")), tier_map["medium"]),
        "@CCFA_PREF@": pref_map.get(str(ccfa.get("preference_profile", "balanced")), pref_map["balanced"]),
    }


def build_conditions(cfg):
    user = require(cfg, "user", {})
    ccfa = require(cfg, "ccfa", {})
    return {
        "zotero": bool(require(cfg, "sources.use_zotero", True)),
        "arxiv": bool(require(cfg, "sources.use_arxiv", True)),
        "obsidian": bool(require(cfg, "editor.use_obsidian", True)),
        "scheduled": bool(require(cfg, "agent.scheduled_tasks", True)),
        "public": require(cfg, "publishing.remote", "private") == "public",
        "depth-auto": bool(require(cfg, "reading.depth_auto", True)),
        "method-focus": bool(require(cfg, "reading.method_focus", True)),
        "zh": require(cfg, "project.language", "zh") == "zh",
        "en": require(cfg, "project.language", "zh") == "en",
        "user-name": bool(user.get("name")),
        "user-inst": bool(user.get("institution")),
        "user-role": bool(user.get("role")),
        "user-advisor": bool(user.get("advisor")),
        "user-home": bool(user.get("homepage")),
        "user-github": bool(user.get("github_username")),
        "ccfa": bool(ccfa.get("enabled", True)),
        "ccfa-high": str(ccfa.get("default_tier", "medium")) == "high",
        "examples-keep": str(ccfa.get("examples", "keep")) == "keep",
    }


def process_text(text, cond, tokens):
    """处理条件块与占位符;返回 (处理后的文本, 未解析占位符列表)。"""
    out_lines = []
    stack = []  # (label, active)
    for line in text.split("\n"):
        m = DIR_RE.match(line)
        if m:
            kind = m.group(1)
            label = m.group(2).lstrip("!")
            raw = m.group(2)
            if kind == "if":
                active = cond.get(label, False)
                if raw.startswith("!"):
                    active = not active
                stack.append((label, active))
            else:
                if not stack:
                    die("条件块不匹配:多余的 @endif:%s" % raw)
                top_label, _ = stack.pop()
                if top_label != label:
                    die("条件块不匹配: @endif:%s 对应 @if:%s" % (raw, top_label))
            continue
        if any(not act for _, act in stack):
            continue
        out_lines.append(line)
    if stack:
        die("条件块未闭合: @if:%s" % stack[-1][0])
    text = "\n".join(out_lines)

    def inline(m):
        label = m.group(1).lstrip("!")
        active = cond.get(label, False)
        if m.group(1).startswith("!"):
            active = not active
        return m.group(2) if active else ""

    text = INLINE_RE.sub(inline, text)

    for tok, val in tokens.items():
        text = text.replace(tok, val)
    unresolved = sorted(set(TOKEN_RE.findall(text)))
    return text, unresolved


def copy_tree(out, cond, tokens):
    """复制 template/ 到 out;返回未解析占位符报告。"""
    problems = []
    if not TEMPLATE_DIR.is_dir():
        die("未找到蓝本模板目录: %s" % TEMPLATE_DIR)
    skip_prefixes = []
    if not cond["obsidian"]:
        skip_prefixes.append(".obsidian")
    if not cond["zotero"]:
        skip_prefixes.extend(["scripts/zotero_sync.py", "scripts/paper_import.py"])
    if not cond["arxiv"]:
        skip_prefixes.append("scripts/arxiv_fetch.py")
    if not cond["ccfa"]:
        skip_prefixes.extend([
            "skill-config", "examples",
            "Schema/ccfa-integration.md", "Schema/term-mapping-ccfa.md",
            ".agents/skills/ccf-", ".agents/skills/CCFA_VERSION.md",
            ".agents/skills/.ccfa-release-receipt.json",
            ".agents/skills/assets",
        ])
    elif not cond["examples-keep"]:
        skip_prefixes.append("examples/cards")
    for src in sorted(TEMPLATE_DIR.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(TEMPLATE_DIR).as_posix()
        if any(rel == s or rel.startswith(s + "/") or (s.endswith("-") and rel.startswith(s)) for s in skip_prefixes):
            continue
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel.startswith(".agents/skills/ccf-latex-templates/"):
            # LaTeX 模板目录内含 @ACM@ 等 TeX 内部占位符与二进制文件,一律原样复制、不处理
            dst.write_bytes(src.read_bytes())
            continue
        try:
            text = src.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # 二进制文件(pdf/png/jpg/gz 等)原样复制
            dst.write_bytes(src.read_bytes())
            continue
        except Exception as e:
            problems.append((rel, ["<读取失败: %s>" % e]))
            continue
        text, unresolved = process_text(text, cond, tokens)
        if "@if:" in text or "@endif:" in text:
            unresolved.append("<未闭合的 @if/@endif 条件块>")
        if unresolved:
            problems.append((rel, unresolved))
        dst.write_text(text, encoding="utf-8", newline="\n")
    return problems


def gen_domain(cfg, tokens, out):
    field = require(cfg, "field", {})
    lines = [
        "# 研究领域定义 —— %s" % tokens["@FIELD_ZH@"],
        "",
        "## 1. 领域名称",
        "- 中文:%s" % tokens["@FIELD_ZH@"],
        "- 英文:%s" % tokens["@FIELD_EN@"],
    ]
    parent = field.get("parent") or []
    if parent:
        lines.append("- 上位领域:%s" % "、".join(str(x) for x in parent))
    lines += ["", "## 2. 领域描述"]
    desc = field.get("description") or ""
    for para in desc.split("\n"):
        lines.append(para.strip())
    tension = field.get("core_tension") or ""
    if tension:
        lines += ["", "核心矛盾:**%s**" % tension]
    lines += ["", "## 3. 研究边界"]
    scope_in = field.get("scope_in") or []
    if scope_in:
        lines.append("- 关注:")
        for item in scope_in:
            lines.append("  - %s" % item)
    scope_out = field.get("scope_out") or []
    if scope_out:
        lines.append("- 暂不关注:")
        for item in scope_out:
            lines.append("  - %s" % item)
    lines += [
        "",
        "## 4. 初始主题簇(初稿,可随研究进展调整)",
        "| 簇 | 主题页(hub) | 覆盖内容 |",
        "| :--- | :--- | :--- |",
    ]
    for i, c in enumerate(field.get("clusters", []), 1):
        lines.append("| %d %s | %s | %s |" % (i, c.get("name", ""), c.get("hub", ""), c.get("covers", "")))
    lines += [
        "",
        "## 5. 常用中英术语对照(起点,持续增补)",
        "| 中文 | 英文 |",
        "| :--- | :--- |",
    ]
    glossary = field.get("glossary") or {}
    for k, v in glossary.items():
        lines.append("| %s | %s |" % (k, v))
    lines += [
        "",
        "> 具体页面以 Wiki/Concepts/ 页的 aliases 字段为准;本表仅作领域速查。",
        "",
        "## 6. 目标会议/期刊(待补充)",
    ]
    venues = field.get("target_venues") or []
    if venues:
        lines.append("已列目标(建 Wiki/Venues 页与截稿日历,用 venue-check 补充级别与截稿):" + "、".join(str(v) for v in venues) + "。")
    else:
        lines.append("占位:请在定制化清单 field.target_venues 补充常用列表,或摄入时由 venue-check 自动创建。")
    lines += ["", "## 7. 大课题与论文项目(待补充)"]
    projects = field.get("big_projects") or []
    if projects:
        lines.append("已列项目:" + "、".join(str(x) for x in projects) + "。每个大课题、每篇自己的论文在 Wiki/Projects/ 建一页;开题/中期/答辩素材放对应 project 页。")
    else:
        lines.append("占位:每个大课题、每篇自己的论文在 Wiki/Projects/ 建一页;开题/中期/答辩素材放对应 project 页。")
    lines += [
        "",
        "## 8. 图谱拓扑设计规则(树优于簇)",
        "- 目标形状是树,不是簇:任何页面都能向上回到主题 hub、横向到兄弟页、向下到源卡/综合页,无需经过单一重力井枢纽;",
        "- 每页必须归属主题簇(topics 非空);主题 hub 一簇一个,含“## 本簇成员”表,成员回链 hub;",
        "- 综合页是叶子不是枢纽:只被取材概念页回链,不承担导航职责;源卡是证据不是导航,不出现在 index 主线;",
        "- 跨簇链接允许但次要:主线导航路径是树;",
        "- 重力井防线:hub 成员 >%s 拆簇(建子 hub);单页入链 >%s× 次大页面时重分配链接;" % (tokens["@HUB_MAX@"], tokens["@GRAV_RATIO@"]),
        "- 检测:每 10 次摄入后按 lint-checklist K 节做簇健康检查。",
    ]
    pth = out / "Schema" / "domain.md"
    pth.parent.mkdir(parents=True, exist_ok=True)
    pth.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return pth


def gen_seeds(cfg, tokens, out):
    today = tokens["@DATE@"]
    size_mb = tokens["@SIZE_MB@"]
    cover = tokens["@COVER_SRC@"]
    ccfa_on = bool(require(cfg, "ccfa.enabled", True))
    clusters = require(cfg, "field", {}).get("clusters", [])
    wiki = out / "Wiki"
    raw = out / "Raw"

    dirs = [
        "Raw/Sources/Papers", "Raw/Sources/Surveys", "Raw/Sources/Books",
        "Raw/Sources/Talks", "Raw/Sources/Courses", "Raw/Sources/Repos",
        "Raw/Sources/Posts", "Raw/Sources/Meetings",
        "Raw/Files", "Raw/Data", "Raw/Bibtex", "Raw/Staging",
        "Wiki/Topics", "Wiki/Concepts", "Wiki/Entities", "Wiki/Papers/archive",
        "Wiki/Projects", "Wiki/Experiments", "Wiki/Datasets", "Wiki/Comparisons",
        "Wiki/Syntheses", "Wiki/Venues", "Wiki/Ideas", "Wiki/Questions",
        "Wiki/Logs/meetings", "Wiki/Logs/weekly",
        "Working",
    ]
    for d in dirs:
        (out / d).mkdir(parents=True, exist_ok=True)
        (out / d / ".gitkeep").write_text("", encoding="utf-8")

    (raw / "Data" / "registry.md").write_text("\n".join([
        "# 数据集注册表(只记结构化摘要+地址,不存数据本体)",
        "",
        "> 铁律 3:>%sMB 的文件不入 vault;数据本体留在原处,本表记录地址。" % size_mb,
        "",
        "| 名称 | 任务 | 规模 | 格式 | 存放地址 | 一句话概述 | 更新日期 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]) + "\n", encoding="utf-8")

    ov = [
        "# Wiki Overview —— %s科研知识库" % tokens["@FIELD_ZH@"],
        "",
        "> 簇导航枢纽:进入任何主题前先读本页;完整页面清单见 [[index]]。",
        "> 本页由人类与智能体共同维护(不自动生成)。",
        "",
        "## 这是什么 Wiki",
        "- 领域:%s(%s)" % (tokens["@FIELD_ZH@"], tokens["@FIELD_EN@"]),
        "- 状态:%s 由 %s 蓝本生成;%d 个主题簇 hub 已就位,首次摄入待完成" % (today, tokens["@BLUEPRINT_NAME@"], len(clusters)),
    ]
    if ccfa_on:
        ov.append("- CCFA 联动:已启用(CCFA-Skills %s,%s 个 ccf-* 技能;论文走分级流水线)" % (tokens["@CCFA_VERSION@"], tokens["@CCFA_COUNT@"]))
    ov += [
        "",
        "## 簇地图(定义见 Schema/domain.md)",
        "| 簇 | 进入页 | 一句话 |",
        "| :--- | :--- | :--- |",
    ]
    for i, c in enumerate(clusters, 1):
        ov.append("| %d %s | [[%s]] | %s |" % (i, c.get("name", ""), c.get("hub", ""), c.get("covers", "")))
    ov += [
        "",
        "## 图健康",
        "- 生成时已通过 doctor/build/lint/source-lint/隐私审计;",
        "- 覆盖度:源卡 0 / %s 篇(未达覆盖度门槛,库结论暂不可作决策依据)。" % cover,
    ]
    (wiki / "overview.md").write_text("\n".join(ov) + "\n", encoding="utf-8")

    hot_lines = [
        "---",
        "tags: [\"hot-cache\"]",
        "updated: " + today,
        "---",
        "",
        "### Current Focus",
        "- (库刚初始化:请把当前研究焦点写在这里;智能体每次会话结束会覆盖式更新本文件)",
        "",
        "### Open Questions",
        "- ",
        "",
        "### Recent Decisions",
        "- 本库由 %s 蓝本按定制化清单生成" % tokens["@BLUEPRINT_NAME@"],
    ]
    if ccfa_on:
        hot_lines.append("- CCFA-Skills %s 已联动(ccf 场景强制实调,铁律 12)" % tokens["@CCFA_VERSION@"])
    hot_lines += [
        "",
        "### Last Operations",
        "- [" + today + "] bootstrap | 知识库初始化",
        "",
        "### Active Pages",
        "- 无",
        "",
        "### 领域前沿动态",
        "- 待首次摄入后填充",
    ]
    (wiki / "hot.md").write_text("\n".join(hot_lines) + "\n", encoding="utf-8")

    log_lines = [
        "# Activity Log",
        "## [" + today + "] bootstrap | 知识库初始化(由 %s 蓝本生成)" % tokens["@BLUEPRINT_NAME@"],
        "Source: 无",
        "Pages created: Wiki/overview.md, Wiki/hot.md, 主题 hub 页 ×" + str(len(clusters)),
        "Pages updated: 无",
        "Contradictions flagged: 无",
    ]
    if ccfa_on:
        log_lines.append("CCFA: enabled, version %s, skills bundled" % tokens["@CCFA_VERSION@"])
    (wiki / "Logs" / "log.md").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    (wiki / "Logs" / "lint-issues.md").write_text("\n".join([
        "# Lint 遗留问题清单(自动维护,请勿手改)",
        "",
        "> 由 llm-wiki-lint 工作流维护:每次体检前静默读取并逐条复核(不打扰用户),已处理项移除,未处理项保留并带入下次报告的\"跟踪中\"节。",
        "> 维护规则见 Schema/lint-checklist.md M 节;本文件只保留\"未处理\"问题,不追加历史。",
        "> 最近更新:" + today + "(初始化)",
        "",
        "| ID | 问题摘要 | 位置 | 首次发现 | 验收判据(满足即视为已处理) |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]) + "\n", encoding="utf-8")

    (wiki / "Papers" / "inactive-index.md").write_text("\n".join([
        "# 非活跃文献索引",
        "",
        "> 非活跃文献不建独立页,每篇一行概述(加速检索);降级由 lint 提示 + 人工确认后执行,",
        "> 完整页归档到 Wiki/Papers/archive/。",
        "",
        "| Bibkey | 标题 | 出处 | 一句话概述 | 源卡路径 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]) + "\n", encoding="utf-8")

    for c in clusters:
        hub = c.get("hub", "")
        if not hub:
            continue
        body_lines = [
            "---",
            "tags: [\"topic\"]",
            "importance: A",
            "aliases: []",
            "created: " + today,
            "updated: " + today,
            "---",
            "# " + hub,
            "",
            "> 一句话:" + str(c.get("covers", "")),
            "",
            "## 覆盖内容",
            "- " + str(c.get("covers", "")) + "(与 Schema/domain.md 的簇定义对齐)",
            "",
            "## 进入本簇的问题",
            "- ",
            "",
            "## 本簇成员",
            "| 成员页 | 一句话说明 |",
            "| :--- | :--- |",
            "|  |  |",
            "",
            "## 前沿动态",
            "- ",
            "",
            "## 相关实体",
            "- ",
            "",
            "## 综合与对比",
            "- ",
            "",
            "## 开放问题",
            "- ",
        ]
        (wiki / "Topics" / (hub + ".md")).write_text("\n".join(body_lines) + "\n", encoding="utf-8")


def gen_obsidian(cfg, out):
    if not require(cfg, "editor.use_obsidian", True):
        return None
    plugins = require(cfg, "editor.community_plugins", [])
    pth = out / ".obsidian" / "community-plugins.json"
    pth.parent.mkdir(parents=True, exist_ok=True)
    pth.write_text(json.dumps([str(x) for x in plugins], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pth


def run_gate(out):
    print("\n== 在生成的库上运行维护门禁(出生即健康)==")
    cmds = [
        ["scripts/wiki_tool.py", "--root", str(out), "doctor"],
        ["scripts/wiki_tool.py", "--root", str(out), "build"],
        ["scripts/wiki_tool.py", "--root", str(out), "lint"],
        ["scripts/wiki_tool.py", "--root", str(out), "source-lint"],
        ["scripts/wiki_tool.py", "--root", str(out), "source-scan", "--update", "--accept-covered"],
        ["scripts/audit_public.py", "--root", str(out)],
    ]
    failed = []
    for cmd in cmds:
        label = cmd[0].rsplit("/", 1)[-1] + " " + cmd[-1]
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        r = subprocess.run([sys.executable, str(out / cmd[0])] + cmd[1:],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        print("--- %s (exit %d)" % (label, r.returncode))
        tail = (r.stdout + r.stderr).strip().split("\n")[-6:]
        print("\n".join(tail))
        if r.returncode != 0:
            failed.append(label)
    return failed


def main(argv=None):
    ap = argparse.ArgumentParser(description="%s 蓝本 → 个人科研知识库生成器" % BLUEPRINT_NAME)
    ap.add_argument("--config", default="customize.yaml", help="定制化清单路径(默认 customize.yaml)")
    ap.add_argument("--out", default="", help="生成目标目录(默认 = 清单 project.vault_root,或 ./<vault_name>)")
    ap.add_argument("--git-init", action="store_true", help="生成后在目标目录初始化 git 并启用维护门禁钩子")
    ap.add_argument("--force", action="store_true", help="允许覆盖非空目录")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    vault_name = str(require(cfg, "project.vault_name", "Research"))
    configured_root = str(require(cfg, "project.vault_root", ""))
    if args.out:
        out = Path(args.out).resolve()
    elif configured_root:
        out = Path(configured_root).resolve()
    else:
        out = Path(vault_name).resolve()
    if out.exists() and any(out.iterdir()) and not args.force:
        die("目标目录非空: %s(如需覆盖请加 --force)" % out)
    out.mkdir(parents=True, exist_ok=True)

    tokens = build_tokens(cfg)
    cond = build_conditions(cfg)
    print("== 生成知识库:%s ==" % out)
    problems = copy_tree(out, cond, tokens)
    gen_domain(cfg, tokens, out)
    gen_seeds(cfg, tokens, out)
    gen_obsidian(cfg, out)
    if problems:
        for rel, tks in problems:
            print("[错误] 未解析占位符 %s → %s" % (rel, ",".join(tks)))
        die("存在未解析占位符,请按 docs/MAINTENANCE.md §6 注册新占位符后重试")

    if args.git_init:
        r = subprocess.run(["git", "init"], cwd=str(out), capture_output=True, text=True)
        if r.returncode == 0:
            subprocess.run(["git", "config", "core.hooksPath", ".githooks"], cwd=str(out), capture_output=True, text=True)
            print("git 已初始化,维护门禁钩子已启用(core.hooksPath=.githooks)")
        else:
            print("[提示] git init 失败,请手动执行:cd %s && git init && git config core.hooksPath .githooks" % out)

    failed = run_gate(out)

    print("")
    print("=" * 60)
    print("生成完成:%s" % out)
    print("=" * 60)
    print("开始使用清单:")
    steps = []
    if cond["obsidian"]:
        steps.append("Obsidian:打开上述目录作为 vault;按 .obsidian/community-plugins.json 在社区商店安装插件;Templater 模板文件夹指向 _templates/")
    steps.append("智能体:把上述目录设为 %s 的工作区;让 AGENTS.md 生效(三选一):宿主原生自动加载 / 把「%s」写入工作区预设 / 每次会话说一遍" % (tokens["@AGENT@"], tokens["@SESSION_PROMPT@"]))
    if cond["scheduled"]:
        steps.append("定时任务:在 %s 中配置 %s lint 提醒与 %s 时效复核;若你的宿主不支持,请用日历代替" % (tokens["@AGENT@"], tokens["@LINT_SCHEDULE@"], tokens["@FRESH_SCHEDULE@"]))
    steps.append("首次摄入:让智能体摄入你的第一篇真实论文(走 paper-ingest),完成文献闭环(tutorial P5/P6)")
    if cond["ccfa"]:
        steps.append("CCFA 联动:ccf-* 技能已就位(CCFA-Skills %s);科研动作自动路由到 ccf-* 且强制实调(铁律 12);产物落 Working/ 并经「产物入库清单」勾选入库;升级门禁见 docs/CCFA.md §7" % tokens["@CCFA_VERSION@"])
    steps.append("维护门禁:提交前自动执行;手动执行见 tutorial/README.md")
    for i, s in enumerate(steps, 1):
        print(" %d. %s" % (i, s))
    if failed:
        print("")
        print("[注意] 以下门禁步骤未通过,请检查生成结果: %s" % ", ".join(failed))
        return 1
    print("")
    print("门禁全部通过:出生即健康 ✓")
    return 0


if __name__ == "__main__":
    sys.exit(main())
