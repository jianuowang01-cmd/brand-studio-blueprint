#!/usr/bin/env python3
"""
release_audit.py — Generic, zero-dependency anti-bloat & hygiene gate for static workspaces.

Checks:
1. Bundle size delta vs. git HEAD for HTML/JS/offline files.
2. Inline <style> tag ratchet on index.html (never increase beyond git HEAD).
3. Duplicate large Base64 Data URIs across HTML/JS bundles.
4. _headers cache coverage for unhashed entrypoints (/config.js, /src/*).
5. Advisory asset hygiene (oversized images, duplicate image SHA-256 hashes).
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys
from collections import defaultdict


def git_head_bytes(root: str, rel: str):
    try:
        return subprocess.check_output(
            ["git", "-C", root, "show", f"HEAD:{rel}"],
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return None


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Generic static workspace anti-bloat release audit.")
    parser.add_argument("--root", default=".", help="Repository root directory")
    parser.add_argument("--dist", default="dist", help="Published static directory relative to --root (use '.' for root)")
    parser.add_argument("--max-growth", type=float, default=0.15, help="Max allowed fractional growth vs git HEAD (default 0.15)")
    parser.add_argument("--allow-growth", action="store_true", help="Do not fail on bundle growth")
    parser.add_argument("--max-asset-mb", type=float, default=2.0, help="Warn on individual images larger than this MB")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    dist_dir = root if args.dist in (".", "") else os.path.join(root, args.dist)
    rel_prefix = "" if args.dist in (".", "") else args.dist.rstrip("/") + "/"

    failures = []
    warnings = []

    print("=== 1. Bundle Size Delta (vs git HEAD) ===")
    candidates = ["index.html", "app.js", "i18n.js", "offline-shell.txt", "offline.txt"]
    existing_bundles = []
    for name in candidates:
        p = os.path.join(dist_dir, name)
        if os.path.isfile(p):
            rel = rel_prefix + name
            existing_bundles.append((rel, p))
            curr = os.path.getsize(p)
            prev_bytes = git_head_bytes(root, rel)
            if prev_bytes is None:
                print(f"  {rel:28s}: {curr:9,} B (new)")
            else:
                prev = len(prev_bytes)
                delta = curr - prev
                ratio = delta / prev if prev else 0.0
                print(f"  {rel:28s}: {prev:9,} -> {curr:9,} B ({delta:+9,} B, {ratio*100:+5.1f}%)")
                if ratio > args.max_growth and not args.allow_growth:
                    failures.append(f"{rel} grew by {ratio*100:.1f}% (limit {args.max_growth*100:.0f}%).")

    print("\n=== 2. CSS Layer Ratchet & Duplicate Base64 Check ===")
    index_path = os.path.join(dist_dir, "index.html")
    if os.path.isfile(index_path):
        html = open(index_path, encoding="utf-8", errors="ignore").read()
        styles = len(re.findall(r"<style\b[^>]*>[\s\S]*?</style>", html, re.I))
        head_html = git_head_bytes(root, rel_prefix + "index.html")
        head_styles = len(re.findall(r"<style\b[^>]*>[\s\S]*?</style>", head_html.decode("utf-8", errors="ignore"), re.I)) if head_html else styles
        print(f"  index.html <style> blocks: {styles} (ratchet limit <= {head_styles})")
        if styles > head_styles:
            failures.append(f"index.html <style> count increased ({styles} > {head_styles}). Edit existing CSS rules instead of appending.")

    for rel, p in existing_bundles:
        txt = open(p, encoding="utf-8", errors="ignore").read()
        b64s = re.findall(r"data:image/[a-z+]+;base64,[A-Za-z0-9+/=]{1000,}", txt)
        seen = defaultdict(int)
        for item in b64s:
            seen[hashlib.sha256(item.encode()).hexdigest()[:12]] += 1
        dups = {h: c for h, c in seen.items() if c > 1}
        if dups:
            failures.append(f"Duplicate large Base64 image(s) in {rel}: {dups}")
        if b64s:
            print(f"  {rel:28s} large Base64 images: {len(b64s)} (duplicates: {len(dups)})")

    print("\n=== 3. Cache Headers Check (_headers) ===")
    headers_path = os.path.join(dist_dir, "_headers")
    if os.path.isfile(headers_path):
        headers = open(headers_path, encoding="utf-8", errors="ignore").read()
        if os.path.isfile(os.path.join(dist_dir, "config.js")) and "/config.js" not in headers:
            failures.append("_headers missing Cache-Control rule for /config.js (risk of stale config cache).")
        if os.path.isdir(os.path.join(dist_dir, "src")) and "/src/*" not in headers:
            failures.append("_headers missing Cache-Control rule for /src/* (risk of stale unhashed ESM cache).")
        print("  _headers checked.")
    else:
        warnings.append("No _headers file found in published directory.")

    print("\n=== 4. Asset Hygiene (Advisory) ===")
    assets_dir = os.path.join(dist_dir, "assets")
    if os.path.isdir(assets_dir):
        by_hash = defaultdict(list)
        max_bytes = int(args.max_asset_mb * 1024 * 1024)
        for dp, _, fn in os.walk(assets_dir):
            for f in fn:
                if os.path.splitext(f)[1].lower() in (".png", ".jpg", ".jpeg", ".webp"):
                    fp = os.path.join(dp, f)
                    rel = os.path.relpath(fp, root)
                    sz = os.path.getsize(fp)
                    if sz > max_bytes:
                        warnings.append(f"Oversized image (>{args.max_asset_mb:.1f} MB): {rel} ({sz/1024/1024:.2f} MB)")
                    by_hash[sha256_file(fp)].append(rel)
        for h, items in by_hash.items():
            if len(items) > 1:
                warnings.append(f"Duplicate image files (sha256 {h[:10]}): {', '.join(items)}")

    for w in warnings:
        print(f"  [WARN] {w}")
    if not warnings:
        print("  None")

    print("\n=== Result ===")
    if failures:
        for f in failures:
            print(f"  [FAIL] {f}")
        print(f"AUDIT FAILED ({len(failures)} error(s), {len(warnings)} warning(s)).")
        return 1

    print(f"AUDIT PASSED (0 errors, {len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
