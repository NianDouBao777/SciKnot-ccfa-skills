#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_public.py —— 开源前隐私审计(契约见 Schema/command-reference.md)
扫描:私钥、疑似密钥/口令、绝对本机路径;FileLocation/stored_at 字段整行放行。

用法: python3 scripts/audit_public.py [--root DIR]
退出码:发现违规 -> 1;通过 -> 0。
"""
import argparse
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".venv", "_meta", "__pycache__", ".agents"}
ALLOW_FIELDS = ("FileLocation", "stored_at", "file_location", "filelocation")
TEXT_SUFFIX = {".md", ".py", ".sh", ".json", ".jsonl", ".yml", ".yaml", ".txt", ".toml", ".js", ".ts", ""}

PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
SECRET_KV = re.compile(r"(api[_-]?key|secret|token|password|passwd)\s*[:=]\s*['\"]?[A-Za-z0-9_\-/+=]{16,}", re.I)
ABS_WIN = re.compile(r"[A-Za-z]:\\(Users|用户|home)[\\/]")
ABS_UNIX = re.compile(r"(^|\s|[:=]\s*['\"]?)/(home|Users)/[^\s'\"]+")


def check_file(path):
    hits = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return hits
    for i, line in enumerate(text.split("\n"), 1):
        if any(f + ":" in line or f + " = " in line for f in ALLOW_FIELDS):
            continue
        if PRIVATE_KEY.search(line):
            hits.append((i, "私钥"))
        elif SECRET_KV.search(line):
            hits.append((i, "疑似密钥/口令"))
        if ABS_WIN.search(line):
            hits.append((i, "绝对本机路径(Win)"))
        if ABS_UNIX.search(line):
            hits.append((i, "绝对本机路径(Unix)"))
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser(description="开源前隐私审计")
    ap.add_argument("--root", default=".", help="vault 根目录")
    args = ap.parse_args(argv)
    root = Path(args.root)
    bad = 0
    for p in sorted(root.rglob("*")):
        if p.is_dir():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() not in TEXT_SUFFIX:
            continue
        for ln, rule in check_file(p):
            print("[违规] %s:%d %s" % (p.relative_to(root), ln, rule))
            bad += 1
    if bad == 0:
        print("audit_public 通过:未发现私钥 / 疑似密钥 / 绝对本机路径")
        return 0
    print("共 %d 处违规,请处理后重新运行" % bad)
    return 1


if __name__ == "__main__":
    sys.exit(main())
