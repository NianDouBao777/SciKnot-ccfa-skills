#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bibtex_tool.py —— Raw/Bibtex/*.bib 与源卡 bibkey 的校验工具
只依赖 Python 3 标准库。契约见 Schema/command-reference.md。

用法:
  python3 scripts/bibtex_tool.py check --root DIR   # 校验:重复 key / 缺源卡 / 源卡未登记
  python3 scripts/bibtex_tool.py keys  --root DIR   # 列出全部 bibkey
"""
import argparse
import re
import sys
from pathlib import Path

ENTRY_RE = re.compile(r"@\s*\w+\s*\{\s*([^,\s]+)\s*,")


def collect_bibkeys(root):
    keys = {}
    bibdir = root / "Raw" / "Bibtex"
    if not bibdir.is_dir():
        return keys
    for bib in sorted(bibdir.rglob("*.bib")):
        text = bib.read_text(encoding="utf-8", errors="replace")
        for m in ENTRY_RE.finditer(text):
            keys.setdefault(m.group(1), []).append(str(bib.relative_to(root)))
    return keys


def source_keys(root):
    out = set()
    src = root / "Raw" / "Sources"
    if src.is_dir():
        for p in src.rglob("*.md"):
            out.add(p.stem)
    return out


def cmd_check(root):
    keys = collect_bibkeys(root)
    cards = source_keys(root)
    dup = {k: v for k, v in keys.items() if len(v) > 1}
    missing_card = sorted(k for k in keys if k not in cards)
    unused_card = sorted(c for c in cards if c not in keys)
    print("bib 条目 %d 个(去重后 %d);源卡 %d 张" % (sum(len(v) for v in keys.values()), len(keys), len(cards)))
    if dup:
        print("重复 key(需人工处理):")
        for k, v in dup.items():
            print(" -", k, "->", ";".join(v))
    if missing_card:
        print("无对应源卡的 bibkey(%d,可运行 zotero_sync.py cards 补源卡):" % len(missing_card))
        for k in missing_card:
            print(" -", k)
    if unused_card:
        print("源卡未在 bib 中登记(%d,可能为 arXiv 拉取或手动建卡):" % len(unused_card))
        for k in unused_card:
            print(" -", k)
    if not dup and not missing_card and not unused_card:
        print("全部一致:每个 bibkey 对应一张源卡,反之亦然。")
    return 0


def cmd_keys(root):
    for k in sorted(collect_bibkeys(root)):
        print(k)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="bib 与源卡 key 校验")
    ap.add_argument("cmd", choices=["check", "keys"])
    ap.add_argument("--root", default=".", help="vault 根目录")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if args.cmd == "check":
        return cmd_check(root)
    return cmd_keys(root)


if __name__ == "__main__":
    sys.exit(main())
