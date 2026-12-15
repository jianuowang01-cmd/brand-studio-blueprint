#!/usr/bin/env python3
"""
merge_dataset.py — Generic safe incremental merger for multi-platform static JSON archives.

Features:
1. Auto-detects UTF-8-SIG, UTF-8, and GB18030 encodings for incoming CSV/TSV/JSON files.
2. Maps common column aliases into a compact canonical schema (p, t, d, u, k, c, img).
3. Normalizes platform URLs (including Instagram /<username>/reel/<ID>/ -> /reel/<ID>/ and YouTube 11-char IDs)
   and deduplicates strictly by unique page ID:
   - Same content published on a DIFFERENT date / page URL => ADDED as a new record.
   - Exact same unique page ID => MERGED in-place, preserving existing img/t/d and all untouched platforms.
4. Supports --dry-run preview, automatic pre-write backup to system temp dir, and atomic write via os.replace().
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from datetime import datetime
from urllib.parse import parse_qs, urlparse

ENCODINGS = ("utf-8-sig", "utf-8", "gb18030")
VALID_PLATFORMS = {"blog", "yt", "ig", "tt", "fb"}
DEFAULT_KIND = {
    "blog": "article",
    "yt": "video",
    "ig": "reel",
    "tt": "video",
    "fb": "post",
}


def decode_bytes(raw: bytes):
    for enc in ENCODINGS:
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode input file with utf-8-sig, utf-8, or gb18030.")


def normalize_post_link(raw_url: str, blog_domain: str = ""):
    """
    Validate and canonicalize supported platform links.
    Returns (platform, canonical_url, unique_key) or None.
    """
    if not isinstance(raw_url, str):
        return None
    raw = raw_url.strip()
    if not raw or len(raw) > 2048:
        return None
    parsed = urlparse(raw)
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port:
        return None

    host = re.sub(r"^(?:www|m)\.", "", (parsed.hostname or "").lower())
    path = parsed.path.rstrip("/")
    qs = parse_qs(parsed.query)

    def arg(k):
        vals = qs.get(k)
        return vals[0] if vals else ""

    if host in ("youtube.com", "youtu.be"):
        vid = None
        if host == "youtu.be":
            vid = path.lstrip("/").split("/")[0]
        elif path == "/watch":
            vid = arg("v")
        else:
            m = re.match(r"^/(?:shorts|live|embed)/([\w-]+)$", path)
            if m:
                vid = m.group(1)
        if vid and re.match(r"^[\w-]{11}$", vid):
            return ("yt", f"https://www.youtube.com/watch?v={vid}", f"yt:{vid}")

    if host == "instagram.com":
        m = re.match(r"^(?:/[\w.]+)?/(p|reel|reels|tv)/([\w-]+)$", path)
        if m:
            seg = "reel" if m.group(1) == "reels" else m.group(1)
            shortcode = m.group(2)
            return ("ig", f"https://www.instagram.com/{seg}/{shortcode}/", f"ig:{shortcode}")

    if host == "tiktok.com":
        m = re.match(r"^/@([\w.]+)/video/(\d+)$", path)
        if m:
            return ("tt", f"https://www.tiktok.com{path}", f"tt:{m.group(2)}")

    if host == "facebook.com" and path:
        if path == "/watch" and re.match(r"^\d+$", arg("v")):
            vid = arg("v")
            return ("fb", f"https://www.facebook.com/watch/?v={vid}", f"fb:watch:{vid}")
        href = f"https://www.facebook.com{path}"
        return ("fb", href, f"fb:{href.rstrip('/').lower()}")

    if blog_domain and host == blog_domain.lower().lstrip("www.") and path:
        href = f"https://{host}{path}"
        return ("blog", href, f"blog:{path.lower()}")

    return None


def record_unique_key(rec: dict, blog_domain: str = ""):
    parsed = normalize_post_link(rec.get("u", ""), blog_domain=blog_domain)
    if parsed:
        return parsed[2]
    p = str(rec.get("p", "")).strip().lower()
    u = str(rec.get("u", "")).strip().rstrip("/").lower()
    return f"{p}:{u}"


def normalize_date(raw: str) -> str:
    s = str(raw or "").strip()
    if not s:
        return ""
    m = re.match(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", s)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m_ym = re.match(r"^(\d{4})[-/.](\d{1,2})$", s)
    if m_ym:
        return f"{m_ym.group(1)}-{int(m_ym.group(2)):02d}"
    return ""


def load_incoming(path: str):
    with open(path, "rb") as f:
        raw = f.read()
    text, enc = decode_bytes(raw)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        rows = json.loads(text)
        if not isinstance(rows, list):
            raise ValueError("Incoming JSON must be an array of objects.")
        return rows, enc
    delimiter = "\t" if ext == ".tsv" else ","
    return list(csv.DictReader(io.StringIO(text), delimiter=delimiter)), enc


def map_incoming_row(raw: dict, blog_domain: str = ""):
    if not isinstance(raw, dict):
        return None, "non-object row"
    norm = {
        str(k).strip().lower(): (str(v).strip() if v is not None else "")
        for k, v in raw.items()
        if k is not None
    }

    def pick(*keys):
        for k in keys:
            val = norm.get(k, "")
            if val:
                return val
        return ""

    raw_url = pick("u", "url", "permalink", "link", "post link", "video url", "原帖链接", "链接", "永久链接")
    parsed = normalize_post_link(raw_url, blog_domain=blog_domain)
    if not parsed:
        return None, f"unsupported or invalid URL: {raw_url!r}"

    p, canonical_url, unique_key = parsed
    caption = pick("c", "caption", "description", "post description", "message", "text", "文案", "描述", "帖子描述")
    title = pick("t", "title", "标题") or (caption.splitlines()[0][:100].strip() if caption else "")
    if not title:
        return None, f"missing title/caption for {canonical_url}"

    date_str = normalize_date(pick("d", "date", "publish time", "publishedat", "publish_date", "发布时间", "日期"))
    kind = pick("k", "kind", "type", "类型") or DEFAULT_KIND[p]
    img = pick("img", "cover", "thumbnail", "封面")

    record = {"p": p, "t": title[:1024], "d": date_str, "u": canonical_url, "k": kind}
    if caption:
        record["c"] = caption[:120000]
    if img:
        record["img"] = img

    return (record, unique_key), None


def atomic_write_bytes(target_path: str, payload: bytes):
    abs_target = os.path.abspath(target_path)
    parent = os.path.dirname(abs_target)
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, abs_target)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def main():
    parser = argparse.ArgumentParser(description="Safely merge single-platform records into a multi-platform JSON archive.")
    parser.add_argument("--base", required=True, help="Existing multi-platform JSON dataset path")
    parser.add_argument("--input", required=True, help="Incoming .csv, .tsv, or .json path")
    parser.add_argument("--output", help="Optional output path (defaults to updating --base atomically)")
    parser.add_argument("--platform", choices=sorted(VALID_PLATFORMS), help="Optional guard: only accept records for this platform")
    parser.add_argument("--blog-domain", default="", help="Optional official blog hostname (e.g. example.com)")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing any file")
    args = parser.parse_args()

    target = args.output or args.base
    with open(args.base, "r", encoding="utf-8") as f:
        base_records = json.load(f)
    if not isinstance(base_records, list) or not base_records:
        raise ValueError(f"Base dataset '{args.base}' must be a non-empty JSON array.")

    incoming_rows, used_enc = load_incoming(args.input)
    before_counts = Counter(r.get("p") for r in base_records)

    merged = [dict(r) for r in base_records]
    index_by_key = {}
    for idx, rec in enumerate(merged):
        k = record_unique_key(rec, blog_domain=args.blog_domain)
        if k not in index_by_key:
            index_by_key[k] = idx

    added = updated = skipped_dup = skipped_invalid = 0
    invalid_samples = []

    for row_num, raw in enumerate(incoming_rows, 1):
        res, err = map_incoming_row(raw, blog_domain=args.blog_domain)
        if err:
            skipped_invalid += 1
            if len(invalid_samples) < 5:
                invalid_samples.append(f"row {row_num}: {err}")
            continue

        rec, ukey = res
        if args.platform and rec["p"] != args.platform:
            skipped_invalid += 1
            continue

        if ukey in index_by_key:
            old_idx = index_by_key[ukey]
            old = merged[old_idx]
            new_rec = dict(old)
            changed = False
            if rec.get("c") and len(rec["c"]) > len(old.get("c", "")):
                new_rec["c"] = rec["c"]
                changed = True
            if rec.get("d") and not old.get("d"):
                new_rec["d"] = rec["d"]
                changed = True
            if rec.get("img") and not old.get("img"):
                new_rec["img"] = rec["img"]
                changed = True
            if changed:
                merged[old_idx] = new_rec
                updated += 1
            else:
                skipped_dup += 1
        else:
            index_by_key[ukey] = len(merged)
            merged.append(rec)
            added += 1

    after_counts = Counter(r.get("p") for r in merged)

    if len(merged) < len(base_records):
        raise RuntimeError(f"Safety abort: merged row count ({len(merged)}) < base ({len(base_records)})")
    for p, cnt in before_counts.items():
        if after_counts.get(p, 0) < cnt:
            raise RuntimeError(f"Safety abort: platform '{p}' shrank from {cnt} to {after_counts.get(p, 0)}")

    print(f"MODE      {'DRY-RUN (no file written)' if args.dry_run else 'WRITE'}")
    print(f"ENCODING  {used_enc} | incoming_rows={len(incoming_rows)}")
    print(f"RESULT    added={added} updated={updated} skipped_dup={skipped_dup} skipped_invalid={skipped_invalid}")
    print(f"TOTAL     {len(base_records)} -> {len(merged)}")
    print(f"BEFORE    {dict(sorted(before_counts.items()))}")
    print(f"AFTER     {dict(sorted(after_counts.items()))}")
    for sample in invalid_samples:
        print(f"INVALID   {sample}")

    if args.dry_run:
        return

    if os.path.exists(target):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(tempfile.gettempdir(), "dataset_merge_backups")
        os.makedirs(backup_dir, exist_ok=True)
        backup_path = os.path.join(backup_dir, f"{os.path.basename(target)}.{stamp}.bak")
        shutil.copy2(target, backup_path)
        print(f"BACKUP    {backup_path}")

    payload = (json.dumps(merged, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    atomic_write_bytes(target, payload)
    short_hash = hashlib.sha256(payload).hexdigest()[:16]
    print(f"WRITTEN   {target} ({len(payload)} bytes)")
    print(f"HASH      ?v={short_hash}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
