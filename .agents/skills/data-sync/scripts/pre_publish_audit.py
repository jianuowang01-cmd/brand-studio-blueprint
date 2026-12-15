#!/usr/bin/env python3
"""
pre_publish_audit.py — Pre-publish validator & data safety gate for static multi-agent workspaces.

Checks:
1. UTF-8 decoding & zero Unicode replacement characters (\ufffd) across text files
2. Valid JSON syntax for all *.json files
3. Optional multi-platform dataset integrity guards (--dataset data/content.json):
   - Non-empty JSON array & required schema keys (p, t, d, u, k)
   - Zero duplicate unique page IDs (normalized URL / IG shortcode / YT 11-char ID)
   - Baseline shrink guard against git HEAD (blocks accidental platform wipe or row drop unless --allow-shrink)
4. Zero leaked host paths (/Users/, C:\\Users\\) or custom blocklisted terms
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from urllib.parse import parse_qs, urlparse

TEXT_EXTS = {".html", ".htm", ".js", ".mjs", ".css", ".json", ".md", ".txt", ".yml", ".yaml", ".py"}
SKIP_DIRS = {".git", "node_modules", ".wrangler"}
VALID_PLATFORMS = {"blog", "yt", "ig", "tt", "fb"}
REQUIRED_KEYS = ("p", "t", "d", "u", "k")


def unique_page_key(rec: dict) -> str:
    raw = str(rec.get("u", "")).strip()
    p = str(rec.get("p", "")).strip().lower()
    if raw.startswith("https://"):
        parsed = urlparse(raw)
        host = re.sub(r"^(?:www|m)\.", "", (parsed.hostname or "").lower())
        path = parsed.path.rstrip("/")
        qs = parse_qs(parsed.query)
        if host == "instagram.com":
            m = re.match(r"^(?:/[\w.]+)?/(p|reel|reels|tv)/([\w-]+)$", path)
            if m:
                return f"ig:{m.group(2)}"
        if host in ("youtube.com", "youtu.be"):
            vid = path.lstrip("/").split("/")[0] if host == "youtu.be" else (qs.get("v", [None])[0] if path == "/watch" else None)
            if not vid:
                m = re.match(r"^/(?:shorts|live|embed)/([\w-]+)$", path)
                vid = m.group(1) if m else None
            if vid and re.match(r"^[\w-]{11}$", vid):
                return f"yt:{vid}"
    return f"{p}:{raw.rstrip('/').lower()}"


def load_git_head_json(root: str, rel_path: str):
    if not os.path.isdir(os.path.join(root, ".git")):
        return None
    try:
        res = subprocess.run(
            ["git", "-C", root, "show", f"HEAD:{rel_path}"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return json.loads(res.stdout)
    except Exception:
        return None
    return None


def audit_dataset(root: str, rel_path: str, allow_shrink: bool, errors: list):
    full_path = os.path.join(root, rel_path)
    if not os.path.isfile(full_path):
        errors.append(f"{rel_path}: dataset file not found")
        return

    try:
        with open(full_path, "r", encoding="utf-8") as f:
            rows = json.load(f)
    except Exception as exc:
        errors.append(f"{rel_path}: failed to parse ({exc})")
        return

    if not isinstance(rows, list) or not rows:
        errors.append(f"{rel_path}: must be a non-empty JSON array")
        return

    seen = {}
    dup_count = 0
    bad_schema = 0
    for idx, row in enumerate(rows):
        if not isinstance(row, dict):
            bad_schema += 1
            continue
        missing = [k for k in REQUIRED_KEYS if k not in row or not isinstance(row[k], str)]
        if missing or row.get("p") not in VALID_PLATFORMS or not row.get("t", "").strip() or not row.get("u", "").strip():
            bad_schema += 1
            if bad_schema <= 5:
                errors.append(f"{rel_path}[{idx}]: invalid/missing required fields (need p/t/d/u/k)")
            continue
        ukey = unique_page_key(row)
        if ukey in seen:
            dup_count += 1
            if dup_count <= 5:
                errors.append(f"{rel_path}[{idx}]: duplicate unique page key '{ukey}' (first seen at index {seen[ukey]})")
        else:
            seen[ukey] = idx

    if bad_schema > 5:
        errors.append(f"{rel_path}: {bad_schema} total records failed schema validation")
    if dup_count > 5:
        errors.append(f"{rel_path}: {dup_count} total duplicate unique page keys found")

    cur_counts = Counter(r.get("p") for r in rows if isinstance(r, dict))
    head_rows = load_git_head_json(root, rel_path)
    if isinstance(head_rows, list) and head_rows and not allow_shrink:
        head_counts = Counter(r.get("p") for r in head_rows if isinstance(r, dict))
        if len(rows) < len(head_rows):
            errors.append(
                f"{rel_path}: total row count shrank from HEAD {len(head_rows)} to {len(rows)} "
                "(pass --allow-shrink only if deletions are intentional)"
            )
        for plat, old_n in sorted(head_counts.items()):
            new_n = cur_counts.get(plat, 0)
            if new_n < old_n:
                errors.append(
                    f"{rel_path}: platform '{plat}' shrank from HEAD {old_n} to {new_n} "
                    "(possible accidental overwrite)"
                )
    elif not head_rows and not allow_shrink and len(cur_counts) < 2:
        errors.append(
            f"{rel_path}: only {len(cur_counts)} platform(s) present ({dict(cur_counts)}); "
            "possible single-platform overwrite (pass --allow-shrink to override)"
        )


def main():
    parser = argparse.ArgumentParser(description="Validate encoding, JSON syntax, dataset safety, and leak hygiene before push.")
    parser.add_argument("--root", default=".", help="Workspace root directory")
    parser.add_argument("--check-json", action="store_true", help="Strictly parse all .json files")
    parser.add_argument("--dataset", action="append", default=[], help="Relative path(s) to multi-platform JSON archive(s) to guard (e.g. data/content.json)")
    parser.add_argument("--allow-shrink", action="store_true", help="Allow row/platform count decreases vs git HEAD")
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

    for rel_ds in args.dataset:
        audit_dataset(root, rel_ds, args.allow_shrink, errors)

    print(f"Audited {checked} text files under {root}")
    for w in warnings:
        print(f"WARN   {w}")
    if errors:
        for e in errors:
            print(f"FAIL   {e}")
        sys.exit(1)
    print("PASS   Zero encoding errors, valid JSON & dataset integrity, and zero forbidden leaks.")


if __name__ == "__main__":
    main()
