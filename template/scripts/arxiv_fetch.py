#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
arxiv_fetch.py —— 从 arXiv API 拉取论文元数据并生成"源卡"草稿
只依赖 Python 3 标准库(urllib + xml.etree)。契约见 Schema/command-reference.md。

用法:
  python3 scripts/arxiv_fetch.py <arXiv编号> [--root DIR] [--out Raw/Staging] [--bibkey xxx]

输出:一份源卡(元数据 + 地址 + 作者原文摘要),不下载 PDF、不存全文。
bibkey 缺省按 第一作者姓氏YYYY关键词 生成(小写),与 Zotero Better BibTeX 风格一致。
"""
import argparse
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

NS_MAP = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}
ENDPOINT = "https://export.arxiv.org/api/query"
TIMEOUT = 30

for prefix, uri in NS_MAP.items():
    ET.register_namespace(prefix, uri)


def normalize_id(raw):
    """arXiv 返回的 id 是完整 URL,如 http://arxiv.org/abs/1706.03762v5。"""
    return raw.split("/abs/")[-1].split("v")[0].strip()


def first_author_surname(authors):
    if not authors:
        return "unknown"
    name = authors[0]
    parts = [p for p in re.split(r"[ ,]+", name) if p]
    # "Last, First" 或 "First Last" 两种格式,取更长的片段作为姓
    return sorted(parts, key=len)[-1].lower()


def make_bibkey(authors, year, title):
    words = re.findall(r"[a-zA-Z]{4,}", title)
    word = words[0].lower() if words else "paper"
    return "%s%d%s" % (first_author_surname(authors), year, word)


def fetch_entry(arxiv_id):
    params = urllib.parse.urlencode({
        "id_list": arxiv_id,
        "max_results": 1,
    }, quote_via=urllib.parse.quote_plus)
    url = ENDPOINT + "?" + params
    req = urllib.request.Request(url, headers={"User-Agent": "llm-wiki-arxiv-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_entry(xml_text, arxiv_id):
    root = ET.fromstring(xml_text)
    for entry in root.findall("atom:entry", NS_MAP):
        entry_id = normalize_id(entry.findtext("atom:id", "", NS_MAP))
        if entry_id and entry_id != arxiv_id:
            continue
        title = re.sub(r"\s+", " ", entry.findtext("atom:title", "", NS_MAP)).strip()
        summary = re.sub(r"\s+", " ", entry.findtext("atom:summary", "", NS_MAP)).strip()
        published = entry.findtext("atom:published", "", NS_MAP)[:10]
        authors = [a.findtext("atom:name", "", NS_MAP).strip()
                   for a in entry.findall("atom:author", NS_MAP)]
        doi = entry.findtext("arxiv:doi", "", NS_MAP) or ""
        return {
            "title": title,
            "authors": authors,
            "published": published,
            "summary": summary,
            "doi": doi,
            "id": entry_id or arxiv_id,
        }
    return None


def judge_freshness(published, today):
    if not published:
        return "current"
    try:
        d = date.fromisoformat(published)
    except ValueError:
        return "current"
    age = (today - d).days / 365.25
    if age <= 1:
        return "frontier"
    if age <= 3:
        return "current"
    if age <= 5:
        return "aging"
    return "classic"


def build_card(info, bibkey, out_path):
    lines = [
        "---",
        'Title: "%s"' % info["title"].replace('"', "'"),
        "Authors: %s" % json_list(info["authors"]),
        "Year: %s" % (info["published"][:4] if info["published"] else ""),
        'date_published: "%s"' % info["published"],
        'Venue: ""               # arXiv 预印本;正式 venue 请手动补',
        "ContentType: paper",
        'PaperType: ""            # theory|system|empirical|benchmark|survey|application',
        'Arxiv: "%s"' % info["id"],
        'DOI: "%s"' % info["doi"],
        'Bibkey: "%s"' % bibkey,
        'Abstract: "%s"' % info["summary"].replace('"', "'"),
        'FileLocation: "https://arxiv.org/abs/%s"' % info["id"],
        "freshness: %s       # 按发布日期初判,请复核" % judge_freshness(info["published"], date.today()),
        "Created: %s" % date.today().isoformat(),
        "Processed: false",
        'tags: ["source"]',
        "---",
        "<!-- 源卡由 arxiv_fetch.py 生成,请人工核对元数据;正文留空(铁律2:不存全文)。 -->",
        "",
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


def json_list(items):
    return "[" + ", ".join('"%s"' % x.replace('"', "'") for x in items) + "]"


def main(argv=None):
    ap = argparse.ArgumentParser(description="arXiv -> 源卡生成器(纯标准库)")
    ap.add_argument("arxiv_id", help="arXiv 编号,如 2401.01234")
    ap.add_argument("--root", default=".", help="vault 根目录")
    ap.add_argument("--out", default="Raw/Staging", help="输出目录(相对 root)")
    ap.add_argument("--bibkey", default="", help="指定 bibkey;缺省自动生成")
    args = ap.parse_args(argv)
    arxiv_id = args.arxiv_id.strip().split("v")[0]
    try:
        xml_text = fetch_entry(arxiv_id)
    except urllib.error.HTTPError as e:
        print("HTTP 错误: %s" % e)
        return 1
    except Exception as e:
        print("获取失败: %s" % e)
        return 1
    info = parse_entry(xml_text, arxiv_id)
    if not info:
        print("未找到编号 %s 的条目" % arxiv_id)
        return 1
    bibkey = args.bibkey.strip() or make_bibkey(info["authors"], int(info["published"][:4] or 0) or 2026, info["title"])
    out_path = Path(args.root) / args.out / (bibkey + ".md")
    build_card(info, bibkey, out_path)
    print("已生成源卡: %s" % out_path)
    print("标题: %s" % info["title"])
    print("作者: %s" % ", ".join(info["authors"]))
    print("arXiv: %s | bibkey: %s" % (info["id"], bibkey))
    print("下一步: python3 scripts/wiki_tool.py --root %s source-scan --update" % args.root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
