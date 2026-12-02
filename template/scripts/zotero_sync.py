#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
zotero_sync.py —— Zotero 本地库直读工具(定位原文 / 生成 bib / 批量源卡)
只依赖 Python 3 标准库(sqlite3)。读取前先复制 zotero.sqlite 到临时文件,不影响 Zotero 运行。

用法:
  python3 scripts/zotero_sync.py list   [--limit N] [--query 关键词]
  python3 scripts/zotero_sync.py locate [--query 标题关键词 | --key itemKey]
  python3 scripts/zotero_sync.py bib    [--out Raw/Bibtex/zotero.bib]
  python3 scripts/zotero_sync.py cards  [--out Raw/Staging] [--limit N]

说明:
- locate:用户从 Zotero 拖出 PDF 后,用标题关键词定位库内条目,输出元数据与原文真实路径(FileLocation 用它);
- bib:全库论文生成 BibTeX(未装 Better BibTeX 时按"第一作者姓氏+年份+关键词"生成 citekey,与命名约定一致);
- cards:全库论文批量生成源卡(Processed=false),放入 Staging 由 paper-ingest 逐篇处理。
"""
import argparse
import re
import shutil
import sqlite3
import sys
import tempfile
from datetime import date
from pathlib import Path

DEFAULT_ZOTERO_DIR = str(Path.home() / "Zotero")  # 默认 = 用户主目录下的 Zotero 数据目录
PAPER_TYPES = {"journalArticle", "conferencePaper", "preprint", "bookSection", "report", "thesis", "webpage"}
BIB_TYPE = {
    "journalArticle": "article", "conferencePaper": "inproceedings", "preprint": "misc",
    "bookSection": "incollection", "report": "techreport", "thesis": "phdthesis", "webpage": "misc",
}
CARD_CONTENT_TYPE = {
    "journalArticle": "paper", "conferencePaper": "paper", "preprint": "paper", "report": "paper",
    "bookSection": "book", "thesis": "book", "webpage": "post",
}


def load_db(zotero_dir):
    src = Path(zotero_dir) / "zotero.sqlite"
    if not src.exists():
        sys.exit("未找到 zotero.sqlite: %s" % src)
    tmp = Path(tempfile.gettempdir()) / "zotero_sync_copy.sqlite"
    shutil.copy2(src, tmp)
    return sqlite3.connect(str(tmp))


def fetch_papers(con, zotero_dir):
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    inner = con.cursor()  # 子查询专用游标:避免打断外层结果集迭代
    type_ids = {r["typeName"]: r["itemTypeID"] for r in cur.execute("SELECT itemTypeID, typeName FROM itemTypes")}
    field_map = {r["fieldName"]: r["fieldID"] for r in cur.execute("SELECT fieldID, fieldName FROM fields")}
    ctype_map = {r["creatorType"]: r["creatorTypeID"] for r in cur.execute("SELECT creatorTypeID, creatorType FROM creatorTypes")}
    storage_root = Path(zotero_dir) / "storage"

    def field_value(item_id, name):
        fid = field_map.get(name)
        if fid is None:
            return ""
        row = inner.execute(
            "SELECT v.value FROM itemData d JOIN itemDataValues v ON d.valueID=v.valueID "
            "WHERE d.itemID=? AND d.fieldID=?", (item_id, fid)).fetchone()
        return row[0] if row else ""

    def authors(item_id):
        aid = ctype_map.get("author", 10)
        rows = inner.execute(
            "SELECT c.firstName, c.lastName FROM itemCreators ic JOIN creators c ON ic.creatorID=c.creatorID "
            "WHERE ic.itemID=? AND ic.creatorTypeID=? ORDER BY ic.orderIndex", (item_id, aid)).fetchall()
        return [(fn or "", ln or "") for fn, ln in rows]

    def attachment(item_id):
        rows = inner.execute(
            "SELECT path FROM itemAttachments WHERE parentItemID=? "
            "AND contentType LIKE 'application/pdf%' AND linkMode IN (0,2) LIMIT 1", (item_id,)).fetchall()
        for (path,) in rows:
            if not path:
                continue
            if path.startswith("storage:"):
                rel = path[len("storage:"):]
                p = storage_root / rel
                if p.exists():
                    return str(p)
                # 部分条目路径不带 key 子目录:按文件名在 storage 下搜索
                name = Path(rel).name
                for cand in storage_root.rglob(name):
                    if cand.is_file():
                        return str(cand)
                return str(p)
            if path.startswith("attachments:"):
                continue
            if Path(path).exists():
                return path
        return ""

    papers = []
    for r in cur.execute("SELECT itemID, key, itemTypeID FROM items").fetchall():
        tn = next((tn for tn, tid in type_ids.items() if tid == r["itemTypeID"]), None)
        if tn not in PAPER_TYPES:
            continue
        papers.append({
            "item_id": r["itemID"],
            "key": r["key"],
            "type": tn,
            "title": (field_value(r["itemID"], "title") or "").strip(),
            "date": (field_value(r["itemID"], "date") or "")[:10],
            "venue": (field_value(r["itemID"], "publicationTitle")
                      or field_value(r["itemID"], "conferenceName")
                      or field_value(r["itemID"], "proceedingsTitle")
                      or field_value(r["itemID"], "university") or "").strip(),
            "doi": (field_value(r["itemID"], "DOI") or "").strip(),
            "abstract": (field_value(r["itemID"], "abstractNote") or "").strip(),
            "authors": authors(r["itemID"]),
            "attachment": "",
        })
    for p in papers:
        p["attachment"] = attachment(p["item_id"])
    papers.sort(key=lambda x: x["date"], reverse=True)
    return papers


def make_citekey(authors, year, title, used=None):
    surname = "unknown"
    if authors:
        parts = [p for p in re.split(r"[ ,]+", (authors[0][1] or authors[0][0])) if p]
        if parts:
            surname = sorted(parts, key=len)[-1].lower()
    words = re.findall(r"[a-zA-Z]{4,}", title)
    word = words[0].lower() if words else "paper"
    base = re.sub(r"[^a-z0-9]", "", "%s%s%s" % (surname, year or "0000", word))
    if used is None:
        return base
    key = base
    if key in used:
        for ch in "abcdefghijklmnopqrstuvwxyz":
            if base + ch not in used:
                key = base + ch
                break
        else:
            n = 2
            while (base + str(n)) in used:
                n += 1
            key = base + str(n)
    used.add(key)
    return key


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


def latex_escape(s):
    return s.replace("\\", "\\textbackslash ").replace("{", "\\{").replace("}", "\\}").replace("&", "\\&").replace("%", "\\%")


def bib_entry(p, key):
    lines = ["@%s{%s," % (BIB_TYPE.get(p["type"], "misc"), key)]
    if p["title"]:
        lines.append("  title = {%s}," % latex_escape(p["title"]))
    if p["authors"]:
        names = " and ".join("%s, %s" % (ln, fn) if ln and fn else (ln or fn) for fn, ln in p["authors"])
        lines.append("  author = {%s}," % names)
    if p["venue"]:
        field = "journal" if p["type"] in ("journalArticle", "preprint") else "booktitle"
        lines.append("  %s = {%s}," % (field, latex_escape(p["venue"])))
    if p["date"]:
        lines.append("  year = {%s}," % p["date"][:4])
    if p["doi"]:
        lines.append("  doi = {%s}," % p["doi"])
    if p["abstract"]:
        lines.append("  abstract = {%s}," % latex_escape(p["abstract"][:800]))
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def build_card(p, citekey, out_dir):
    author_str = "[" + ", ".join('"%s"' % ("%s %s" % (fn, ln)).strip().replace('"', "'") for fn, ln in p["authors"]) + "]"
    card = "\n".join([
        "---",
        'Title: "%s"' % p["title"].replace('"', "'"),
        "Authors: %s" % author_str,
        "Year: %s" % (p["date"][:4] if p["date"] else ""),
        'date_published: "%s"' % p["date"],
        'Venue: "%s"' % p["venue"].replace('"', "'"),
        "ContentType: %s" % CARD_CONTENT_TYPE.get(p["type"], "paper"),
        'PaperType: ""',
        'Arxiv: ""',
        'DOI: "%s"' % p["doi"],
        'Bibkey: "%s"' % citekey,
        'Abstract: "%s"' % p["abstract"].replace('"', "'").replace("\n", " ")[:2000],
        'FileLocation: "%s"' % p["attachment"].replace('"', "'"),
        "freshness: %s" % judge_freshness(p["date"]),
        "Created: %s" % date.today().isoformat(),
        "Processed: false",
        'tags: ["source"]',
        "---",
        "<!-- 由 zotero_sync.py 生成;请人工核对,并由 paper-ingest 处理。 -->",
        "",
    ])
    path = out_dir / (citekey + ".md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(card, encoding="utf-8")
    return path


def cmd_list(papers, limit, query):
    shown = 0
    for p in papers:
        if query and query.lower() not in p["title"].lower():
            continue
        print("%s | %s | %s | %s | %s" % (p["date"], p["type"][:14], p["title"][:70], p["venue"][:30], p["key"]))
        shown += 1
        if limit and shown >= limit:
            break
    print("共显示 %d 条(库中论文类条目 %d 个)" % (shown, len(papers)))
    return 0


def cmd_locate(papers, query, key):
    hits = []
    for p in papers:
        if key and p["key"] == key:
            hits.append(p)
        elif query and query.lower() in p["title"].lower():
            hits.append(p)
    if not hits:
        print("未找到匹配条目(query=%s key=%s)" % (query, key))
        return 1
    for p in hits:
        print("标题:", p["title"])
        print("作者:", ", ".join("%s %s" % (fn, ln) for fn, ln in p["authors"]))
        print("日期: %s | venue: %s | DOI: %s" % (p["date"], p["venue"], p["doi"]))
        print("Zotero key: %s | 类型: %s" % (p["key"], p["type"]))
        if p["attachment"]:
            print("原文路径:", p["attachment"])
        else:
            print("原文路径: 未找到(该条目可能没有 PDF 附件)")
        print("")
    return 0


def cmd_bib(papers, out):
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["%% 由 zotero_sync.py 生成于 %s;共 %d 条" % (date.today().isoformat(), len(papers)), ""]
    used = set()
    for p in papers:
        key = make_citekey(p["authors"], p["date"][:4] if p["date"] else "", p["title"], used)
        lines.append(bib_entry(p, key))
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print("已生成 %s(%d 条)" % (out_path, len(papers)))
    print("校验:python3 scripts/bibtex_tool.py check --root .")
    return 0


def cmd_cards(papers, out, limit):
    out_dir = Path(out)
    ok = 0
    used = set()
    for p in papers:
        citekey = make_citekey(p["authors"], p["date"][:4] if p["date"] else "", p["title"], used)
        build_card(p, citekey, out_dir)
        ok += 1
        if limit and ok >= limit:
            break
    print("已生成 %d 张源卡到 %s;下一步:paper-ingest 逐篇处理" % (ok, out_dir))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zotero 本地库直读(定位/bib/源卡)")
    ap.add_argument("cmd", choices=["list", "locate", "bib", "cards"])
    ap.add_argument("--zotero-dir", default=DEFAULT_ZOTERO_DIR, help="Zotero 数据目录")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--query", default="")
    ap.add_argument("--key", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)
    con = load_db(args.zotero_dir)
    papers = fetch_papers(con, args.zotero_dir)
    con.close()
    if args.cmd == "list":
        return cmd_list(papers, args.limit, args.query)
    if args.cmd == "locate":
        return cmd_locate(papers, args.query, args.key)
    if args.cmd == "bib":
        return cmd_bib(papers, args.out or "Raw/Bibtex/zotero.bib")
    if args.cmd == "cards":
        return cmd_cards(papers, args.out or "Raw/Staging", args.limit)
    return 1


if __name__ == "__main__":
    sys.exit(main())
