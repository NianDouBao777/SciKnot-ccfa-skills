#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
paper_import.py —— 从 Zotero Better BibTeX 导出的 JSON 批量生成"源卡"
只依赖 Python 3 标准库。契约见 Schema/command-reference.md。

Zotero 导出方式:Better BibTeX -> Export -> Format: Better BibTeX JSON。
生成的源卡 Processed=false,放入 Raw/Staging/,由 paper-ingest 逐篇处理。

用法:
  python3 scripts/paper_import.py export.json [--root DIR] [--out Raw/Staging]
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path


def judge_freshness(pub):
    if not pub:
        return "current"
    try:
        d = date.fromisoformat(pub[:10])
    except ValueError:
        return "current"
    age = (date.today() - d).days / 365.25
    if age <= 1:
        return "frontier"
    if age <= 3:
        return "current"
    if age <= 5:
        return "aging"
    return "classic"


def creator_names(item):
    authors = [c for c in item.get("creators", []) if c.get("creatorType") == "author"]
    names = []
    for a in authors:
        if a.get("name"):
            names.append(a["name"])
        else:
            names.append((a.get("lastName", "") + " " + a.get("firstName", "")).strip())
    return names


def build_card(item, out_dir):
    citekey = (item.get("citekey") or "").strip()
    title = (item.get("title") or "").strip()
    if not citekey or not title:
        return None, "缺 citekey 或 title,跳过"
    pub = (item.get("date") or "")[:10]
    venue = item.get("publicationTitle") or item.get("conferenceName") or ""
    abstract = (item.get("abstractNote") or "").replace('"', "'").replace("\n", " ")[:2000]
    card = "\n".join([
        "---",
        'Title: "%s"' % title.replace('"', "'"),
        "Authors: %s" % json.dumps(creator_names(item), ensure_ascii=False),
        "Year: %s" % (pub[:4] if pub else ""),
        'date_published: "%s"' % pub,
        'Venue: "%s"' % venue.replace('"', "'"),
        "ContentType: paper",
        'PaperType: ""',
        'Arxiv: ""',
        'DOI: "%s"' % (item.get("DOI") or ""),
        'Bibkey: "%s"' % citekey,
        'Abstract: "%s"' % abstract,
        'FileLocation: "zotero://select/library/items/%s"' % (item.get("itemID") or ""),
        "freshness: %s" % judge_freshness(pub),
        "Created: %s" % date.today().isoformat(),
        "Processed: false",
        'tags: ["source"]',
        "---",
        "<!-- 由 paper_import.py 从 Zotero 导出生成;请人工核对,并由 paper-ingest 处理。 -->",
        "",
    ])
    path = out_dir / (citekey + ".md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(card, encoding="utf-8")
    return path, None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zotero Better BibTeX JSON -> 源卡")
    ap.add_argument("export_json", help="Better BibTeX JSON 导出文件")
    ap.add_argument("--root", default=".", help="vault 根目录")
    ap.add_argument("--out", default="Raw/Staging", help="输出目录(相对 root)")
    args = ap.parse_args(argv)
    data = json.loads(Path(args.export_json).read_text(encoding="utf-8"))
    items = data.get("items", data if isinstance(data, list) else [])
    out_dir = Path(args.root) / args.out
    ok = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        path, err = build_card(item, out_dir)
        if path:
            ok += 1
            print("生成:", path)
        elif err:
            print("跳过:", err)
    print("共生成 %d 张源卡到 %s;下一步:paper-ingest 逐篇处理" % (ok, out_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
