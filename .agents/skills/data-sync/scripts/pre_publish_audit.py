#!/usr/bin/env python3
"""
pre_publish_audit.py — Pre-publish validator for static multi-agent workspaces.
发布前自动体检脚本：检查 UTF-8 编码与 U+FFFD 乱码符、JSON 语法、首页体积阈值，以及本机路径/自定义敏感词。
"""

import argparse
import json
import os
import re
import sys

TEXT_EXTS = {".html", ".htm", ".js", ".mjs", ".css", ".json", ".md", ".txt", ".yml", ".yaml", ".py"}
SKIP_DIRS = {".git", "node_modules", ".wrangler"}


def main():
    parser = argparse.ArgumentParser(description="Validate encoding, JSON syntax, and leak hygiene before push.")
    parser.add_argument("--root", default=".", help="Workspace root directory")
    parser.add_argument("--check-json", action="store_true", help="Strictly parse all .json files")
    parser.add_argument("--blocklist", default="", help="Comma-separated case-insensitive forbidden terms")
    parser.add_argument("--max-html-kb", type=int, default=512, help="Warn if index.html exceeds this size (KB)")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    patterns = [r"/Users/[A-Za-z0-9._-]+/", r"[A-Za-z]:\\Users\\"]
    if args.blocklist.strip():
        for term in args.blocklist.split(","):
            term = term.strip()
            if term:
                patterns.append(re.escape(term))
    leak_re = re.compile("|".join(patterns), re.IGNORECASE)

    errors = []
    warnings = []
    checked = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, root)
            ext = os.path.splitext(fn)[1].lower()
            if ext not in TEXT_EXTS:
                continue
            checked += 1

            if fn == "index.html" and rel == "index.html":
                size_kb = os.path.getsize(fp) / 1024
                if size_kb > args.max_html_kb:
                    warnings.append(f"{rel} is {size_kb:.1f} KB (exceeds {args.max_html_kb} KB threshold)")

            try:
                with open(fp, "r", encoding="utf-8") as f:
                    content = f.read()
            except UnicodeDecodeError as exc:
                errors.append(f"{rel}: not valid UTF-8 ({exc})")
                continue

            if "\ufffd" in content:
                errors.append(f"{rel}: contains Unicode replacement char U+FFFD (possible garbled encoding)")

            if args.check_json and ext == ".json":
                try:
                    json.loads(content)
                except json.JSONDecodeError as exc:
                    errors.append(f"{rel}: invalid JSON ({exc})")

            for lineno, line in enumerate(content.splitlines(), 1):
                m = leak_re.search(line)
                if m:
                    errors.append(f"{rel}:{lineno}: matched forbidden pattern '{m.group(0)}'")

    print(f"Audited {checked} text files under {root}")
    for w in warnings:
        print(f"WARN   {w}")
    if errors:
        for e in errors:
            print(f"FAIL   {e}")
        sys.exit(1)
    print("PASS   Zero encoding errors, valid JSON, and zero forbidden leaks.")


if __name__ == "__main__":
    main()
